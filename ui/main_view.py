# ui/main_view.py
import customtkinter as ctk
from ui.pages.chat_page import ChatPage
from ui.pages.simple_pages import SimplePage
from ui.pages.vision_page import VisionPage  # 新增
from ui.pages.my_robots_page import MyRobotsPage
from ui.pages.workshop_page import WorkshopPage
from ui.pages.settings_page import SettingsPage
from ui.pages.gallery_page import GalleryPage
from ui.pages.knowledge_page import KnowledgePage

class MainView(ctk.CTkFrame):
    def __init__(self, master, user_data):
        super().__init__(master, fg_color="transparent")
        self.current_robot_name = "猫娘助手"
        self.user_data = user_data
        
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 侧边栏
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self._setup_sidebar()

        # 核心页面容器（包含你要求的所有功能模块）
        self.pages = {
            "chat": ChatPage(self),
            "vision": VisionPage(self),                # 新增：视觉观察
            "robots": MyRobotsPage(self),
            "workshop": WorkshopPage(self),
            "gallery": GalleryPage(self),
            "knowledge": KnowledgePage(self),
            "settings": SettingsPage(self)
        }
        self.switch_page("chat")

    def _setup_sidebar(self):
        # 顶部 Logo
        ctk.CTkLabel(self.sidebar, text="AI COMPANION", font=("Arial", 20, "bold")).pack(pady=20)
        
        # 按照你要求的模块顺序排列
        btns = [
            ("💬 AI 对话", "chat"),
            ("📷 视觉观察", "vision"),
            ("🤖 我的机器人", "robots"),
            ("🛠️ 机器人工坊", "workshop"),
            ("🎞️ 记忆长廊", "gallery"),
            ("📚 知识投喂", "knowledge"),
            ("⚙️ 个人设置", "settings")
        ]
        
        for text, name in btns:
            ctk.CTkButton(self.sidebar, text=text, corner_radius=0, height=45, 
                         fg_color="transparent", anchor="w",
                         command=lambda n=name: self.switch_page(n)).pack(fill="x")
        
        # 底部状态指示灯 (小细节)
        self.status_label = ctk.CTkLabel(self.sidebar, text="● 系统在线", text_color="green", font=("Arial", 12))
        self.status_label.pack(side="bottom", pady=20)

    def switch_page(self, name):
        for p in self.pages.values(): p.grid_forget()
        self.pages[name].grid(row=0, column=1, sticky="nsew")
        if name == "robots" and hasattr(self.pages[name], "refresh_robot_list"):
            self.pages[name].refresh_robot_list()

    def switch_page(self, name):
        for p in self.pages.values(): p.grid_forget()
        self.pages[name].grid(row=0, column=1, sticky="nsew")
        
        # 3. 动态刷新需要实时数据的页面
        if name == "robots" and hasattr(self.pages[name], "refresh_robot_list"):
            self.pages[name].refresh_robot_list()
        # 新增：切换到知识页时，刷新目标伴侣下拉框
        if name == "knowledge" and hasattr(self.pages[name], "refresh_robot_list"):
            self.pages[name].refresh_robot_list()
