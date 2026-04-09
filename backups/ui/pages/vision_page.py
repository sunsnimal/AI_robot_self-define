import customtkinter as ctk
import cv2
from PIL import Image
import os
import time
import threading
from modules.AI import AIProvider

class VisionPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.ai_engine = AIProvider()
        
        self.cap = None
        self.is_streaming = False
        
        self._setup_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(self, text="📷 视觉观察系统", font=("Arial", 24, "bold"), text_color="#00bcd4").grid(row=0, column=0, pady=20)

        # 视频预览框
        self.video_label = ctk.CTkLabel(self, text="[ 摄像头已就绪 ]", width=640, height=480, fg_color="black", corner_radius=10)
        self.video_label.grid(row=1, column=0, padx=20, pady=10)

        # 操作栏
        self.control_f = ctk.CTkFrame(self, fg_color="transparent")
        self.control_f.grid(row=2, column=0, pady=20)

        self.btn_toggle = ctk.CTkButton(self.control_f, text="开启监控", width=140, height=40, command=self.toggle_stream)
        self.btn_toggle.grid(row=0, column=0, padx=10)

        self.btn_analyze = ctk.CTkButton(self.control_f, text="🧠 伴侣识图", width=140, height=40, command=self.capture_and_analyze)
        self.btn_analyze.grid(row=0, column=1, padx=10)

        self.result_box = ctk.CTkTextbox(self, height=120, width=700, font=("Arial", 14), corner_radius=10)
        self.result_box.grid(row=3, column=0, padx=20, pady=10)

    # ================= 视频流核心优化 =================

    def toggle_stream(self):
        """严格的开启/关闭控制"""
        if not self.is_streaming:
            # 1. 尝试开启摄像头 (Mac 上尝试 0 或 1)
            self.cap = cv2.VideoCapture(1)
            if not self.cap.isOpened():
                self.cap = cv2.VideoCapture(1)
            
            if self.cap.isOpened():
                self.is_streaming = True
                self.btn_toggle.configure(text="关闭监控", fg_color="#d32f2f")
                self.result_box.insert("end", "\n🟢 监控已开启")
                # 2. 启动递归刷新逻辑
                self.update_frame()
            else:
                self.result_box.insert("end", "\n❌ 无法连接摄像头")
        else:
            # 停止监控
            self.is_streaming = False
            self.btn_toggle.configure(text="开启监控", fg_color=["#3B8ED0", "#1F538D"])
            # 给一点点时间让最后一帧处理完
            self.after(100, self.release_resources)

    def release_resources(self):
        """彻底释放资源"""
        if self.cap:
            self.cap.release()
            self.cap = None
        self.video_label.configure(image=None, text="[ 摄像头已安全关闭 ]")
        self.result_box.insert("end", "\n🔴 监控已安全停止")

    def update_frame(self):
        """使用 self.after 递归更新，解决闪烁问题"""
        if self.is_streaming and self.cap:
            ret, frame = self.cap.read()
            if ret:
                # 在 OpenCV 层面直接缩放，比 PIL 快得多
                frame = cv2.resize(frame, (640, 480))
                # 转换颜色
                cv2_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(cv2_img)
                
                # 关键：复用或快速生成 CTkImage
                ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(640, 480))
                
                self.video_label.configure(image=ctk_img, text="")
            
            # 递归调用：约 30 毫秒后处理下一帧 (约 33 FPS)
            # 这会自动与 GUI 刷新频率对齐，消除闪烁
            self.after(30, self.update_frame)

    # ================= 识图任务 =================

    def capture_and_analyze(self):
        if not self.is_streaming or not self.cap:
            self.result_box.insert("end", "\n⚠️ 请先开启监控")
            return
        
        # 拍照依然用线程，不影响预览
        threading.Thread(target=self.analyze_task, daemon=True).start()

    def analyze_task(self):
        try:
            ret, frame = self.cap.read()
            if ret:
                path = os.path.join("data", "pictures", "vision_capture.jpg")
                cv2.imwrite(path, frame)
                
                self.master.after(0, lambda: self.result_box.insert("end", "\n📸 捕捉成功，AI 分析中..."))
                
                res = self.ai_engine.analyze_image(path)
                self.master.after(0, lambda: self.show_res(res))
        except Exception as e:
            self.master.after(0, lambda: self.result_box.insert("end", f"\n❌ 错误: {e}"))

    def show_res(self, text):
        self.result_box.insert("end", f"\n🤖 AI 观察: {text}\n")
        self.result_box.see("end")
