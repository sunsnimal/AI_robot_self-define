import customtkinter as ctk

class SimplePage(ctk.CTkFrame):
    def __init__(self, master, title):
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(self, text=title, font=("Arial", 20)).pack(pady=50)
