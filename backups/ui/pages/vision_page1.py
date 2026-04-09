# ui/pages/vision_page.py 完整优化版
import customtkinter as ctk
import cv2
from PIL import Image
import os
import threading
from modules.AI import AIProvider

class VisionPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.app_root = self.master.master # 获取顶层控制器
        self.ai_engine = AIProvider()
        
        self.cap = None
        self.is_streaming = False
        self._setup_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 标题栏增加显示当前机器人
        self.title_label = ctk.CTkLabel(self, text="📷 视觉观察系统", font=("Arial", 24, "bold"))
        self.title_label.grid(row=0, column=0, pady=(20, 5))
        
        self.robot_status = ctk.CTkLabel(self, text=f"当前联动机器人: {self.app_root.active_robot_name}", text_color="#00bcd4")
        self.robot_status.grid(row=0, column=0, pady=(55, 10))

        self.video_label = ctk.CTkLabel(self, text="[ 摄像头未开启 ]", width=640, height=480, fg_color="black", corner_radius=10)
        self.video_label.grid(row=1, column=0, padx=20, pady=10)

        # 按钮区
        control_f = ctk.CTkFrame(self, fg_color="transparent")
        control_f.grid(row=2, column=0, pady=20)
        self.btn_toggle = ctk.CTkButton(control_f, text="开启监控", width=140, command=self.toggle_stream)
        self.btn_toggle.grid(row=0, column=0, padx=10)
        self.btn_analyze = ctk.CTkButton(control_f, text="🧠 伴侣识图", width=140, command=self.capture_and_analyze)
        self.btn_analyze.grid(row=0, column=1, padx=10)

        self.result_box = ctk.CTkTextbox(self, height=150, width=700, font=("Arial", 14))
        self.result_box.grid(row=3, column=0, padx=20, pady=10)

    def toggle_stream(self):
        if not self.is_streaming:
            self.cap = cv2.VideoCapture(1)
            if self.cap.isOpened():
                self.is_streaming = True
                self.btn_toggle.configure(text="关闭监控", fg_color="#d32f2f")
                # 刷新一次机器人名称显示
                self.robot_status.configure(text=f"当前联动机器人: {self.app_root.active_robot_name}")
                self.update_frame()
            else:
                self.result_box.insert("end", "\n❌ 无法连接摄像头")
        else:
            self.is_streaming = False
            self.btn_toggle.configure(text="开启监控", fg_color=["#3B8ED0", "#1F538D"])
            self.after(100, self.release_resources)

    def release_resources(self):
        if self.cap:
            self.cap.release()
            self.cap = None
        # 只有在真正点击“关闭”时才显示这个文字
        if not self.is_streaming:
            self.video_label.configure(image=None, text="[ 摄像头已安全关闭 ]")

    def update_frame(self):
        if self.is_streaming and self.cap:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.resize(frame, (640, 480))
                cv2_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(cv2_img)
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(640, 480))
                self.video_label.configure(image=ctk_img, text="")
            self.after(30, self.update_frame)

    def capture_and_analyze(self):
        if not self.is_streaming:
            self.result_box.insert("end", "\n⚠️ 请先开启监控")
            return
        # 界面实时反馈
        self.result_box.insert("end", f"\n📸 [{self.app_root.active_robot_name}] 正在观察画面...")
        threading.Thread(target=self.analyze_task, daemon=True).start()

    def analyze_task(self):
        try:
            ret, frame = self.cap.read()
            if ret:
                path = os.path.join("data", "pictures", "vision_capture.jpg")
                cv2.imwrite(path, frame)
                
                # 获取全局机器人的人格设定
                active_robot = self.app_root.active_robot_name
                persona = self.app_root.robot_prompts.get(active_robot, "你是一个AI伴侣")
                
                # 构造符合该机器人性格的提示词
                custom_prompt = f"假设{persona}。请告诉我你看到了什么？以第一人称口吻回答，控制在100字内。"
                
                res = self.ai_engine.analyze_image(path, user_prompt=custom_prompt)
                self.master.after(0, lambda: self.show_res(res))
        except Exception as e:
            self.master.after(0, lambda: self.result_box.insert("end", f"\n❌ 错误: {e}"))

    def show_res(self, text):
        self.result_box.insert("end", f"\n🤖 [{self.app_root.active_robot_name}] 说: \n{text}\n")
        self.result_box.see("end")
