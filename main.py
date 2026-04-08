import customtkinter as ctk
from ui.app_controller import AICompanionApp

if __name__ == "__main__":
    # 设置全局主题
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    # 启动应用
    app = AICompanionApp()
    app.mainloop()
