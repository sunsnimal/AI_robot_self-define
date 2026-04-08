# ui/pages/vision_page.py
import customtkinter as ctk

class VisionPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self._setup_ui()

    def _setup_ui(self):
        # 页面标题
        ctk.CTkLabel(self, text="📷 视觉观察系统", font=("Arial", 24, "bold"), text_color="#00bcd4").pack(pady=20)

        # 模拟摄像头显示区域 (以后这里会放 OpenCV 的画面)
        self.video_frame = ctk.CTkFrame(self, width=640, height=480, fg_color="black")
        self.video_frame.pack(pady=10)
        self.placeholder = ctk.CTkLabel(self.video_frame, text="[ 摄像头画面载入中... ]", text_color="gray")
        self.placeholder.place(relx=0.5, rely=0.5, anchor="center")

        # 交互按钮区
        btn_box = ctk.CTkFrame(self, fg_color="transparent")
        btn_box.pack(pady=20)

        ctk.CTkButton(btn_box, text="📸 立即拍照", width=150, height=40, command=self.take_photo).grid(row=0, column=0, padx=10)
        ctk.CTkButton(btn_box, text="🧠 识图分析", width=150, height=40, command=self.analyze_now).grid(row=0, column=1, padx=10)
        ctk.CTkButton(btn_box, text="🔄 开启主动追踪", width=150, height=40, fg_color="green").grid(row=0, column=2, padx=10)

        # 状态显示
        self.log_box = ctk.CTkTextbox(self, height=100, width=600)
        self.log_box.pack(pady=10)
        self.log_box.insert("0.0", "视觉系统已就绪...\n等待指令中...")

    def take_photo(self):
        self.log_box.insert("end", "\n正在调用 hardware.py 拍照...")
        # 调用 modules/hardware.py 的逻辑

    def analyze_now(self):
        self.log_box.insert("end", "\n发送图片到 AI 识图模块...")
        # 调用 modules/AI.py 的逻辑
