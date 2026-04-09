# ui/pages/settings_page.py
import customtkinter as ctk
import os
import subprocess
import tkinter.messagebox as messagebox

class SettingsPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.app_root = self.winfo_toplevel()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._setup_ui()
        self._load_user_data()

    def _setup_ui(self):
        # 使用滚动容器包裹，适配小窗口
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.scroll_frame, text="⚙️ 个人设置中心", font=("Arial", 28, "bold")).grid(row=0, column=0, pady=(0, 30), sticky="w")

        # ================== 1. 账号与资产信息 ==================
        account_frame = ctk.CTkFrame(self.scroll_frame, corner_radius=10)
        account_frame.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        account_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(account_frame, text="👤 账号信息", font=("Arial", 18, "bold")).grid(row=0, column=0, padx=20, pady=(15, 10), sticky="w")
        
        self.lbl_username = ctk.CTkLabel(account_frame, text="当前用户: 读取中...", font=("Arial", 14))
        self.lbl_username.grid(row=1, column=0, padx=40, pady=5, sticky="w")
        
        self.lbl_tokens = ctk.CTkLabel(account_frame, text="算力余量 (Tokens): 读取中...", font=("Arial", 14))
        self.lbl_tokens.grid(row=2, column=0, padx=40, pady=(5, 15), sticky="w")

        # ================== 2. 外观与主题设置 ==================
        theme_frame = ctk.CTkFrame(self.scroll_frame, corner_radius=10)
        theme_frame.grid(row=2, column=0, sticky="ew", pady=(0, 20))
        theme_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(theme_frame, text="🎨 外观设置", font=("Arial", 18, "bold")).grid(row=0, column=0, columnspan=2, padx=20, pady=(15, 10), sticky="w")

        ctk.CTkLabel(theme_frame, text="界面模式:").grid(row=1, column=0, padx=40, pady=10, sticky="w")
        self.theme_menu = ctk.CTkOptionMenu(theme_frame, values=["Dark", "Light", "System"], 
                                            command=self.change_appearance_mode)
        self.theme_menu.set("Dark")  # 默认暗黑
        self.theme_menu.grid(row=1, column=1, padx=20, pady=10, sticky="w")

        # ================== 3. 数据与缓存管理 ==================
        data_frame = ctk.CTkFrame(self.scroll_frame, corner_radius=10)
        data_frame.grid(row=3, column=0, sticky="ew", pady=(0, 20))

        ctk.CTkLabel(data_frame, text="💾 数据管理", font=("Arial", 18, "bold")).grid(row=0, column=0, padx=20, pady=(15, 10), sticky="w")

        # 按钮：打开数据文件夹
        btn_open_dir = ctk.CTkButton(data_frame, text="📁 打开本地数据目录", fg_color="#3B8ED0", 
                                     command=self.open_data_directory)
        btn_open_dir.grid(row=1, column=0, padx=40, pady=10, sticky="w")
        ctk.CTkLabel(data_frame, text="说明: 查看底层数据库、图片和录音文件存放位置", text_color="gray").grid(row=1, column=1, sticky="w")

        # 按钮：清空对话记录
        btn_clear_history = ctk.CTkButton(data_frame, text="🗑️ 清空所有对话记忆", fg_color="#D32F2F", hover_color="#B71C1C",
                                          command=self.clear_all_chat_history)
        btn_clear_history.grid(row=2, column=0, padx=40, pady=(10, 20), sticky="w")
        ctk.CTkLabel(data_frame, text="说明: 永久删除当前所有伴侣的聊天历史，无法恢复", text_color="gray").grid(row=2, column=1, sticky="w")

    def _load_user_data(self):
        """从数据库读取当前登录用户的 Token 信息"""
        user_id = getattr(self.app_root, "current_user_id", 1)
        try:
            with self.app_root.db.get_conn() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT username, token_balance FROM Users WHERE user_id = ?", (user_id,))
                row = cursor.fetchone()
                if row:
                    self.lbl_username.configure(text=f"当前用户: {row[0]}")
                    self.lbl_tokens.configure(text=f"算力余量 (Tokens): {row[1]}")
                else:
                    self.lbl_username.configure(text=f"当前用户: 默认访客 (ID: {user_id})")
        except Exception as e:
            print(f"读取用户信息失败: {e}")

    def change_appearance_mode(self, new_appearance_mode: str):
        """切换深色/浅色模式"""
        ctk.set_appearance_mode(new_appearance_mode)

    def open_data_directory(self):
        """打开电脑上存放 data 的文件夹 (兼容 Mac)"""
        # 获取项目的 data 目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_dir = os.path.join(os.path.dirname(os.path.dirname(current_dir)), "data")
        
        # 确保目录存在
        os.makedirs(data_dir, exist_ok=True)
        
        # 针对 Mac 系统的打开命令
        try:
            subprocess.call(["open", data_dir])
        except Exception as e:
            messagebox.showerror("错误", f"无法打开文件夹: {e}")

    def clear_all_chat_history(self):
        """危险操作：清空当前用户所有的聊天记录"""
        # 弹窗二次确认
        confirm = messagebox.askyesno("⚠️ 警告", "确定要清空您与所有伴侣的对话记忆吗？\n此操作不可逆！")
        if confirm:
            user_id = getattr(self.app_root, "current_user_id", 1)
            try:
                with self.app_root.db.get_conn() as conn:
                    conn.execute("DELETE FROM ChatHistory WHERE user_id = ?", (user_id,))
                    conn.commit()
                messagebox.showinfo("成功", "已清空所有对话记忆！")
            except Exception as e:
                messagebox.showerror("错误", f"清空失败: {e}")
