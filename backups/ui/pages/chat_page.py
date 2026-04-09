import customtkinter as ctk
import threading
import os
import pygame  # 用于音频播放
from modules.AI import AIProvider
from modules.tts_wrapper import TTSManager

class ChatPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # 1. 初始化后端引擎
        self.ai_engine = AIProvider()
        self.tts_engine = TTSManager(
            os.getenv("MY_APPID"), 
            os.getenv("MY_ACCESS_TOKEN")
        )
        
        # 初始化 pygame 音频混音器
        pygame.mixer.init()
        
        self._setup_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- 顶部工具栏 ---
        top_bar = ctk.CTkFrame(self, height=50)
        top_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        # 机器人选择
        ctk.CTkLabel(top_bar, text="伴侣:").pack(side="left", padx=10)
        self.selector = ctk.CTkOptionMenu(top_bar, values=["猫娘助手", "冷静导师", "赛博伴侣"])
        self.selector.pack(side="left", padx=10)

        # 【新增功能】：语音播放开关
        self.voice_var = ctk.BooleanVar(value=True) # 默认开启
        self.voice_switch = ctk.CTkSwitch(top_bar, text="语音播放", variable=self.voice_var,
                                         onvalue=True, offvalue=False)
        self.voice_switch.pack(side="right", padx=20)

        # --- 对话展示框 ---
        self.chat_box = ctk.CTkTextbox(self, font=("Arial", 14), corner_radius=10)
        self.chat_box.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        # --- 输入区域 ---
        input_f = ctk.CTkFrame(self, fg_color="transparent")
        input_f.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        input_f.grid_columnconfigure(0, weight=1)
        
        self.entry = ctk.CTkEntry(input_f, placeholder_text="给伴侣发消息...", height=40)
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.send())
        
        self.send_btn = ctk.CTkButton(input_f, text="发送", width=100, command=self.send)
        self.send_btn.grid(row=0, column=1)

    def send(self):
        user_msg = self.entry.get()
        if not user_msg.strip(): return

        self.chat_box.insert("end", f"你: {user_msg}\n")
        self.entry.delete(0, "end")
        self.chat_box.insert("end", "机器人: 正在思考中...\n")
        self.chat_box.see("end")

        # 启动处理线程
        threading.Thread(target=self.ai_thread_task, args=(user_msg,), daemon=True).start()

    def ai_thread_task(self, text):
        """后台任务逻辑"""
        try:
            # 1. 获取人格设定并请求 AI
            current_persona = self.selector.get()
            prompt_map = {
                "猫娘助手": "你是一个可爱的猫娘，说话活泼且带有'喵'的后缀。",
                "冷静导师": "你是一个理性的导师，说话简练深刻。",
                "赛博伴侣": "你是一个来自未来的AI，说话冷幽默且有科技感。"
            }
            ai_reply = self.ai_engine.chat(text, system_prompt=prompt_map.get(current_persona))

            # 2. 判断是否需要生成语音（如果开关关闭，可以跳过 TTS 节省 Token 和时间）
            audio_path = None
            if self.voice_var.get():
                audio_path = self.tts_engine.generate_audio(ai_reply)

            # 3. 更新 UI 并播放音频
            self.master.after(0, lambda: self.display_and_play(ai_reply, audio_path))

        except Exception as e:
            self.master.after(0, lambda: self.chat_box.insert("end", f"系统错误: {e}\n"))

    def display_and_play(self, reply, audio_path):
        """主线程：刷新显示并播放声音"""
        # 替换“思考中”状态
        self.chat_box.delete("end-2l", "end-1l") 
        self.chat_box.insert("end", f"机器人: {reply}\n\n")
        self.chat_box.see("end")

        # 【核心逻辑】：如果开关打开且音频存在，则播放
        if self.voice_var.get() and audio_path:
            self.play_audio_file(audio_path)

    def play_audio_file(self, file_path):
        """音频播放函数"""
        try:
            # pygame 播放逻辑
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop() # 如果正在说话，停止上一段
            
            pygame.mixer.music.load(str(file_path))
            pygame.mixer.music.play()
            print(f"▶️ 正在播放语音: {file_path}")
        except Exception as e:
            print(f"播放失败: {e}")
