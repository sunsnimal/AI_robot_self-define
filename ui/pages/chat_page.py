import customtkinter as ctk

class ChatPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 需求1：切换机器人
        top_bar = ctk.CTkFrame(self, height=50)
        top_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        self.selector = ctk.CTkOptionMenu(top_bar, values=["猫娘助手", "冷静导师", "赛博伴侣"])
        self.selector.pack(side="left", padx=10, pady=10)

        self.chat_box = ctk.CTkTextbox(self)
        self.chat_box.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        # 输入
        input_f = ctk.CTkFrame(self, fg_color="transparent")
        input_f.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        input_f.grid_columnconfigure(0, weight=1)
        self.entry = ctk.CTkEntry(input_f, placeholder_text="输入消息...", height=40)
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        ctk.CTkButton(input_f, text="发送", width=100, command=self.send).grid(row=0, column=1)

    def send(self):
        msg = self.entry.get()
        if msg:
            self.chat_box.insert("end", f"你: {msg}\n")
            self.entry.delete(0, "end")
