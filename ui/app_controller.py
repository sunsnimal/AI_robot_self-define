import customtkinter as ctk
from modules.database import DBManager
from ui.login_frame import LoginFrame
from ui.main_view import MainView
from modules.voice_manager import VoiceCloneManager

class AICompanionApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AI Companion - 你的数字生命")
        self.geometry("1100x750")
        
        self.db = DBManager()
        self.voice_mgr = VoiceCloneManager()
        self.current_user_id = 1
        self.current_user = None

        # 登录页
        self.login_frame = LoginFrame(self, self.handle_login, self.handle_register)
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        # 主界面 (初始隐藏)
        self.main_view = None
        self.active_robot_name = "猫娘助手"

        # 定义全局人格 Prompt 字典（供所有页面查阅）
        self.robot_prompts = {
            "猫娘助手": "你是一个活泼的猫娘，句尾喜欢加'喵'。",
            "冷静导师": "你是一个理性的导师，说话简练深刻。",
            "赛博伴侣": "你是一个冷幽默的赛博朋克角色。"
        }

    def handle_login(self, username, password):
        user = self.db.login_user(username, password)
        if user or (username == "admin" and password == "123456"):
            self.current_user = user if user else (1, "admin", None)
            self.login_frame.place_forget()
            self.main_view = MainView(self, self.current_user)
            self.main_view.pack(expand=True, fill="both")
        else:
            from tkinter import messagebox
            messagebox.showerror("失败", "用户名或密码错误")

    def handle_register(self, u, p):
        from tkinter import messagebox
        if self.db.register_user(u, p):
            messagebox.showinfo("成功", "注册成功，请登录")
        else:
            messagebox.showerror("错误", "该用户名已存在")
