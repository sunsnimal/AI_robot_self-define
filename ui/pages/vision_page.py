import customtkinter as ctk
import cv2
from PIL import Image
import os
import threading
import time
from modules.AI import AIProvider

class VisionPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # 1. 链接全局控制器和后端
        self.app_root = self.master.master
        self.ai_engine = AIProvider()
        
        # 2. 状态与资源管理
        self.cap = None
        self.is_streaming = False
        self.camera_index = 1  # 锁定 Mac 摄像头索引 1
        self._after_id = None  # 用于记录和取消定时任务
        self.current_ctk_img = None # 【核心修复】：保存当前图片的引用，防止垃圾回收导致黑屏

        self._setup_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- 1. 顶部标题与选择区 ---
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, pady=(20, 10), sticky="ew")

        self.title_label = ctk.CTkLabel(self.header_frame, text="📷 视觉观察系统", 
                                        font=("Arial", 24, "bold"))
        self.title_label.pack(pady=(0, 5))

        selector_frame = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        selector_frame.pack()
        
        ctk.CTkLabel(selector_frame, text="联动伴侣:").pack(side="left", padx=5)
        self.robot_selector = ctk.CTkOptionMenu(
            selector_frame, 
            values=list(self.app_root.robot_prompts.keys()),
            command=self.sync_robot_to_global
        )
        self.robot_selector.set(self.app_root.active_robot_name)
        self.robot_selector.pack(side="left", padx=5)

        # --- 2. 视频显示区 ---
        self.video_label = ctk.CTkLabel(self, text="[ 点击开启监控启动摄像头 ]", width=640, height=480, 
                                       fg_color="black", corner_radius=15)
        self.video_label.grid(row=1, column=0, padx=20, pady=10)

        # --- 3. 按钮控制区 ---
        btn_f = ctk.CTkFrame(self, fg_color="transparent")
        btn_f.grid(row=2, column=0, pady=10)

        self.btn_toggle = ctk.CTkButton(btn_f, text="开启监控", width=140, height=40, command=self.toggle_stream)
        self.btn_toggle.grid(row=0, column=0, padx=10)

        self.btn_analyze = ctk.CTkButton(btn_f, text="🧠 伴侣识图", width=140, height=40, 
                                        fg_color="#2E7D32", hover_color="#1B5E20", 
                                        command=self.capture_and_analyze)
        self.btn_analyze.grid(row=0, column=1, padx=10)

        # --- 4. AI 日志展示区 ---
        self.result_box = ctk.CTkTextbox(self, height=150, width=720, font=("Arial", 14), corner_radius=10)
        self.result_box.grid(row=3, column=0, padx=20, pady=10)
        self.result_box.insert("0.0", "AI 视觉日志: 等待指令...")

    def sync_robot_to_global(self, selection):
        self.app_root.active_robot_name = selection
        self.result_box.insert("end", f"\n系统: 已切换全局伴侣为 [{selection}]")
        self.result_box.see("end")

    # ================= 核心修复逻辑 =================

    def toggle_stream(self):
        """处理开关逻辑"""
        if not self.is_streaming:
            # 开启逻辑
            self.cap = cv2.VideoCapture(self.camera_index)
            
            # 如果索引1失败，尝试索引0（兼容不同型号Mac）
            if not self.cap.isOpened():
                self.cap = cv2.VideoCapture(0)

            if self.cap.isOpened():
                self.is_streaming = True
                self.btn_toggle.configure(text="关闭监控", fg_color="#d32f2f")
                self.video_label.configure(text="🎥 正在初始化摄像头流...")
                self.result_box.insert("end", "\n🟢 监控启动中...")
                
                # 预热摄像头，跳过前几帧黑帧
                for _ in range(5): self.cap.read()
                
                self.update_frame()
            else:
                self.result_box.insert("end", f"\n❌ 无法连接摄像头 (Index {self.camera_index})")
        else:
            # 关闭逻辑
            self.is_streaming = False
            
            # 1. 立即停止界面刷新定时器
            if self._after_id:
                self.after_cancel(self._after_id)
                self._after_id = None
            
            # 2. 按钮状态回退
            self.btn_toggle.configure(text="开启监控", fg_color=["#3B8ED0", "#1F538D"])
            
            # 3. 延迟释放硬件资源，防止主线程死锁
            self.after(100, self.safe_release)

    def safe_release(self):
        """彻底释放资源并重置 UI"""
        if self.cap:
            self.cap.release()
            self.cap = None
        
        # 清空图片引用和 UI
        self.current_ctk_img = None
        self.video_label.configure(image=None, text="[ 摄像头已安全关闭 ]")
        self.result_box.insert("end", "\n🔴 监控已停止")
        self.result_box.see("end")

    def update_frame(self):
        """主线程渲染，确保图片覆盖文字"""
        if not self.is_streaming or self.cap is None:
            return

        ret, frame = self.cap.read()
        if ret:
            # 图像预处理
            frame = cv2.resize(frame, (640, 480))
            frame = cv2.flip(frame, 1) # 镜像翻转，符合使用习惯
            cv2_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(cv2_img)
            
            # 【关键修复】：将图片对象保存到 self 属性中，防止垃圾回收
            self.current_ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(640, 480))
            
            # 更新 Label 显示
            self.video_label.configure(image=self.current_ctk_img, text="") 
        
        # 记录 after ID 方便取消
        self._after_id = self.after(30, self.update_frame)

    # ================= 分析逻辑 =================

    def capture_and_analyze(self):
        if not self.is_streaming or self.cap is None:
            self.result_box.insert("end", "\n⚠️ 请先开启监控再识图。")
            return
        threading.Thread(target=self.analyze_task, daemon=True).start()

    def analyze_task(self):
        try:
            # 重新读取当前帧确保最新
            ret, frame = self.cap.read()
            if ret:
                # 确保路径存在
                save_dir = os.path.join("data", "pictures")
                if not os.path.exists(save_dir):
                    os.makedirs(save_dir)
                
                img_path = os.path.join(save_dir, "last_vision.jpg")
                cv2.imwrite(img_path, frame)
                
                self.master.after(0, lambda: self.result_box.insert("end", f"\n📸 [{self.app_root.active_robot_name}] 正在解析画面..."))
                
                active_robot = self.app_root.active_robot_name
                persona = self.app_root.robot_prompts.get(active_robot, "你是一个AI伴侣")
                prompt = f"假设{persona}。告诉我你看到了什么？用第一人称口吻，50字左右。"
                
                res = self.ai_engine.analyze_image(img_path, user_prompt=prompt)
                self.master.after(0, lambda: self.show_ai_result(res))
        except Exception as e:
            self.master.after(0, lambda: self.result_box.insert("end", f"\n❌ 识图出错: {e}"))

    def show_ai_result(self, text):
        active_robot = self.app_root.active_robot_name
    # 原有显示逻辑
        self.result_box.insert("end", f"\n🤖 [{active_robot}] 说:\n{text}\n")
        self.result_box.see("end")

    # 新增：持久化存储到数据库历史
    # 假设当前登录用户 ID 存放在 app_root.user_id
        self.ai_engine.record_interaction(self.app_root.user_id, active_robot, "robot", text)
