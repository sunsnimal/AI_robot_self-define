# ui/pages/knowledge_page.py
import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import shutil
import time

class KnowledgePage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.app_root = self.winfo_toplevel()
        
        # 知识库存储目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(os.path.dirname(current_dir))
        self.knowledge_dir = os.path.join(self.project_root, "data", "knowledge")
        if not os.path.exists(self.knowledge_dir):
            os.makedirs(self.knowledge_dir)

        self.selected_file_path = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._setup_ui()

    def _setup_ui(self):
        # --- 1. 页面标题 ---
        header_f = ctk.CTkFrame(self, fg_color="transparent")
        header_f.grid(row=0, column=0, padx=30, pady=(30, 10), sticky="ew")
        ctk.CTkLabel(header_f, text="📚 知识投喂舱", font=("Arial", 28, "bold")).pack(side="left")
        ctk.CTkLabel(header_f, text="给你的伴侣注入独家记忆和专业知识", text_color="gray").pack(side="left", padx=15, pady=(10, 0))

        # --- 2. 投喂操作区 ---
        form_frame = ctk.CTkFrame(self, corner_radius=15)
        form_frame.grid(row=1, column=0, padx=30, pady=10, sticky="ew")
        form_frame.grid_columnconfigure(1, weight=1)

        # 目标伴侣选择
        ctk.CTkLabel(form_frame, text="目标伴侣:", font=("Arial", 14)).grid(row=0, column=0, padx=20, pady=15, sticky="e")
        self.robot_selector = ctk.CTkOptionMenu(form_frame, values=["加载中..."])
        self.robot_selector.grid(row=0, column=1, padx=10, pady=15, sticky="w")
        
        # 模式一：文件上传
        ctk.CTkLabel(form_frame, text="上传文档:", font=("Arial", 14)).grid(row=1, column=0, padx=20, pady=10, sticky="e")
        file_f = ctk.CTkFrame(form_frame, fg_color="transparent")
        file_f.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        self.btn_select_file = ctk.CTkButton(file_f, text="📂 选择本地文件", width=120, fg_color="#3B8ED0", command=self.choose_file)
        self.btn_select_file.pack(side="left")
        self.lbl_file_name = ctk.CTkLabel(file_f, text="未选择任何文件 (支持 .txt, .md)", text_color="gray")
        self.lbl_file_name.pack(side="left", padx=15)

        # 模式二：直接文字输入
        ctk.CTkLabel(form_frame, text="或直接输入\n专属记忆:", font=("Arial", 14)).grid(row=2, column=0, padx=20, pady=15, sticky="ne")
        self.text_input = ctk.CTkTextbox(form_frame, height=120, corner_radius=8)
        self.text_input.grid(row=2, column=1, padx=10, pady=15, sticky="ew")
        self.text_input.insert("0.0", "例如：我的名字叫林克，我喜欢吃苹果，我希望你以后用幽默的语气和我聊天...")

        # 提交按钮
        self.btn_submit = ctk.CTkButton(form_frame, text="⚡ 注入记忆", height=40, fg_color="#2E7D32", hover_color="#1B5E20", command=self.submit_knowledge)
        self.btn_submit.grid(row=3, column=0, columnspan=2, pady=20, padx=20, sticky="ew")

        # --- 3. 投喂日志区 ---
        self.log_box = ctk.CTkTextbox(self, corner_radius=10, border_width=1)
        self.log_box.grid(row=2, column=0, padx=30, pady=(10, 30), sticky="nsew")

    def refresh_robot_list(self):
        """每次进入页面时刷新下拉菜单中的机器人列表"""
        user_id = getattr(self.app_root, "current_user_id", 1)
        try:
            robots = self.app_root.db.get_user_robots(user_id)
            robot_names = [r['robot_name'] for r in robots]
            if robot_names:
                self.robot_selector.configure(values=robot_names)
                # 默认选中当前活跃的伴侣
                active_name = getattr(self.app_root, "active_robot_name", robot_names[0])
                if active_name in robot_names:
                    self.robot_selector.set(active_name)
                else:
                    self.robot_selector.set(robot_names[0])
            else:
                self.robot_selector.configure(values=["请先创建伴侣"])
        except Exception as e:
            self.log(f"刷新伴侣列表失败: {e}")

    def log(self, text):
        self.log_box.insert("end", f"[{time.strftime('%H:%M:%S')}] {text}\n")
        self.log_box.see("end")

    def choose_file(self):
        """打开文件对话框选择文档"""
        file_path = filedialog.askopenfilename(
            title="选择要投喂的知识文档",
            filetypes=[("Text/Markdown Files", "*.txt *.md"), ("All Files", "*.*")]
        )
        if file_path:
            self.selected_file_path = file_path
            filename = os.path.basename(file_path)
            self.lbl_file_name.configure(text=f"已选择: {filename}", text_color="#3B8ED0")
            self.log(f"已选中文件待处理: {filename}")

    def submit_knowledge(self):
        """处理知识投喂的核心逻辑"""
        target_robot = self.robot_selector.get()
        if target_robot == "请先创建伴侣" or not target_robot:
            messagebox.showwarning("警告", "请先在工坊创建一个伴侣！")
            return

        # 获取直接输入的文字
        direct_text = self.text_input.get("0.0", "end").strip()
        is_default_text = "例如：我的名字叫林克" in direct_text

        if not self.selected_file_path and (not direct_text or is_default_text):
            messagebox.showwarning("提示", "请选择要上传的文件，或者在输入框内写点什么吧！")
            return

        self.log(f"正在向 [{target_robot}] 的记忆神经元写入数据...")
        
        # 决定最终保存的知识文件路径
        save_filename = f"{target_robot}_knowledge_{int(time.time())}.txt"
        dest_path = os.path.join(self.knowledge_dir, save_filename)

        try:
            # 如果上传了文件，拷贝文件并追加文字；如果只有文字，直接写入新文件
            with open(dest_path, "w", encoding="utf-8") as out_f:
                if self.selected_file_path:
                    with open(self.selected_file_path, "r", encoding="utf-8") as in_f:
                        out_f.write(in_f.read() + "\n\n")
                
                if direct_text and not is_default_text:
                    out_f.write("--- 用户补充的专属记忆 ---\n")
                    out_f.write(direct_text)

            # 更新数据库中的 knowledge_path
            user_id = getattr(self.app_root, "current_user_id", 1)
            with self.app_root.db.get_conn() as conn:
                conn.execute(
                    "UPDATE Robots SET knowledge_path = ? WHERE robot_name = ? AND user_id = ?",
                    (dest_path, target_robot, user_id)
                )
                conn.commit()

            self.log(f"✅ 投喂成功！知识文件已保存至: {dest_path}")
            self.log(f"💡 [{target_robot}] 已经吸收了这些知识，将会在下次对话时应用。")
            
            # 清理状态
            self.selected_file_path = None
            self.lbl_file_name.configure(text="未选择任何文件 (支持 .txt, .md)", text_color="gray")
            self.text_input.delete("0.0", "end")

        except Exception as e:
            self.log(f"❌ 写入知识库失败: {e}")
