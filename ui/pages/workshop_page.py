# ui/pages/workshop_page.py
import customtkinter as ctk
import threading
import time

class WorkshopPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.app_root = self.winfo_toplevel()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self._setup_ui()

    def _setup_ui(self):
        ctk.CTkLabel(self, text="🛠️ 机器人工坊", font=("Arial", 28, "bold")).grid(row=0, column=0, pady=20)

        form_frame = ctk.CTkFrame(self, fg_color="transparent")
        form_frame.grid(row=1, column=0, padx=40, pady=10, sticky="ew")
        form_frame.grid_columnconfigure(1, weight=1)

        # 1. 伴侣名称
        ctk.CTkLabel(form_frame, text="伴侣名称:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.name_entry = ctk.CTkEntry(form_frame, placeholder_text="例如：测试羊", height=35)
        self.name_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # 2. 音频文件
        ctk.CTkLabel(form_frame, text="音频文件:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        self.audio_entry = ctk.CTkEntry(form_frame, placeholder_text="只需输入文件名，如 test.mp3", height=35)
        self.audio_entry.insert(0, "test.mp3") 
        self.audio_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        # 3. Speaker ID 输入框
        ctk.CTkLabel(form_frame, text="分配声音ID:").grid(row=2, column=0, padx=10, pady=10, sticky="e")
        self.spk_id_entry = ctk.CTkEntry(form_frame, placeholder_text="火山控制台未使用的ID，如 S_zRptJWdX1", height=35)
        self.spk_id_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        # 4. 按钮
        self.btn_train = ctk.CTkButton(form_frame, text="🚀 提交音频并创建伴侣", height=40, 
                                       command=self.start_creation)
        self.btn_train.grid(row=3, column=0, columnspan=2, pady=20, padx=10, sticky="ew")

        # 日志区
        self.log_box = ctk.CTkTextbox(self, corner_radius=10, border_width=1)
        self.log_box.grid(row=4, column=0, padx=40, pady=(0, 30), sticky="nsew")

    def log(self, text):
        self.log_box.insert("end", f"[{time.strftime('%H:%M:%S')}] {text}\n")
        self.log_box.see("end")

    def start_creation(self):
        name = self.name_entry.get().strip()
        audio = self.audio_entry.get().strip()
        spk_id = self.spk_id_entry.get().strip()
        
        if not name or not audio or not spk_id:
            self.log("⚠️ 请填写名称、音频文件和声音ID")
            return
            
        self.btn_train.configure(state="disabled")
        threading.Thread(target=self.run_logic, args=(name, audio, spk_id), daemon=True).start()

    def run_logic(self, robot_name, audio_filename, spk_id):
        """核心业务逻辑 (已跳过冗长的状态查询)"""
        self.log(f"=== 开始为 [{robot_name}] 提交声音 (绑定ID: {spk_id}) ===")
        
        # 1. 直接提交训练请求
        code, res = self.app_root.voice_mgr.train_voice(audio_filename, spk_id)
        
        if code != 200:
            self.log(f"❌ 提交失败 (HTTP {code}):\n{res}")
            self.btn_train.configure(state="normal")
            return

        self.log("✅ 训练请求已成功发送至火山引擎后端！")
        self.log("🎉 正在将您的新伴侣注册到本地数据库...")

        # 2. 只要提交成功，就直接存入数据库
        self.save_to_db(robot_name, spk_id)
        self.btn_train.configure(state="normal")

    def save_to_db(self, name, spk_id):
        try:
            with self.app_root.db.get_conn() as conn:
                conn.execute(
                    "INSERT INTO Robots (user_id, robot_name, personality_prompt, voice_id) VALUES (?, ?, ?, ?)",
                    (self.app_root.current_user_id, name, f"你是一个名为{name}的新伙伴。", spk_id)
                )
                conn.commit()
            self.log(f"🎊 注册完毕！[{name}] 已成功添加至“我的机器人”。")
            self.log("💡 (提示：声音模型通常会在后台 1~2 分钟内准备就绪)")
        except Exception as e:
            self.log(f"❌ 存入数据库失败: {e}")
