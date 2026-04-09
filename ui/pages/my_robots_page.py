# ui/pages/my_robots_page.py
import customtkinter as ctk
from modules.database import DBManager

class MyRobotsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.db = DBManager()
        self.main_view = self.master # 这里的 master 是 MainView
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._setup_ui()

    def _setup_ui(self):
        # 顶部标题
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=30, pady=(30, 10), sticky="ew")
        ctk.CTkLabel(header, text="🤖 我的伴侣阵营", font=("Arial", 28, "bold")).pack(side="left")
        
        # 滚动容器
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.scroll_frame.grid_columnconfigure((0, 1, 2), weight=1)
        
        self.refresh_robot_list()

    def refresh_robot_list(self):
        """刷新卡片"""
        for child in self.scroll_frame.winfo_children():
            child.destroy()

        # 获取 user_id=1 的机器人
        robots = self.db.get_user_robots(1)
        for i, robot in enumerate(robots):
            self.create_card(robot, i)

    def create_card(self, robot, index):
        row, col = index // 3, index % 3
        name = robot['robot_name']
        
        # 判断当前是否活跃（与 MainView 的状态对比）
        is_active = (name == self.main_view.current_robot_name)

        card = ctk.CTkFrame(self.scroll_frame, corner_radius=15, border_width=2,
                            border_color="#3B8ED0" if is_active else "#333333")
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")

        ctk.CTkLabel(card, text="🤖", font=("Arial", 50)).pack(pady=15)
        ctk.CTkLabel(card, text=name, font=("Arial", 18, "bold")).pack()
        
        # 描述文字截断显示
        persona = robot['personality_prompt'][:40] + "..."
        ctk.CTkLabel(card, text=persona, font=("Arial", 12), text_color="gray", wraplength=150).pack(pady=5)

        # 按钮逻辑
        btn_text = "活跃中" if is_active else "选择此伴侣"
        btn = ctk.CTkButton(card, text=btn_text, height=32,
                            fg_color="#2E7D32" if not is_active else "#555555",
                            state="normal" if not is_active else "disabled",
                            command=lambda n=name: self.select_robot(n))
        btn.pack(pady=(10, 15), padx=20, fill="x")

    def select_robot(self, name):
        """切换活跃机器人"""
        self.main_view.current_robot_name = name
        # 同步给全局 AppRoot
        if hasattr(self.main_view.master, 'active_robot_name'):
            self.main_view.master.active_robot_name = name
        
        self.refresh_robot_list()
        print(f"已切换当前伴侣为: {name}")
