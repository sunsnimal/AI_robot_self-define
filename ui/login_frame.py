import customtkinter as ctk

class LoginFrame(ctk.CTkFrame):
    def __init__(self, master, on_login, on_register):
        super().__init__(master, corner_radius=15, width=400, height=500)
        self.on_login = on_login
        self.on_register = on_register
        self._setup_ui()

    def _setup_ui(self):
        ctk.CTkLabel(self, text="AI COMPANION", font=("Arial", 30, "bold")).pack(pady=(50, 20))
        self.u_entry = ctk.CTkEntry(self, placeholder_text="用户名", width=300, height=45)
        self.u_entry.pack(pady=10)
        self.p_entry = ctk.CTkEntry(self, placeholder_text="密码", show="*", width=300, height=45)
        self.p_entry.pack(pady=10)
        
        ctk.CTkButton(self, text="登录", width=300, height=45, 
                     command=lambda: self.on_login(self.u_entry.get(), self.p_entry.get())).pack(pady=30)
        ctk.CTkButton(self, text="注册", fg_color="transparent", 
                     command=lambda: self.on_register(self.u_entry.get(), self.p_entry.get())).pack()
