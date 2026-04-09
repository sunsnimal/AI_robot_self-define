import customtkinter as ctk
import threading
import os
import pygame
import time
from modules.AI import AIProvider
from modules.tts_wrapper import TTSManager
from modules.hardware import capture_voice   # 导入录音模块
from modules.stt_wrapper import STTManager   # 导入识别模块

class ChatPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        
        # 1. 初始化后端引擎
        self.ai_engine = AIProvider()
        self.tts_engine = TTSManager(
            os.getenv("MY_APPID"), 
            os.getenv("MY_ACCESS_TOKEN")
        )
        
        # 懒加载 STT 引擎（因为模型加载较慢，第一次使用时再初始化）
        self.stt_engine = None
        
        # 初始化音频播放器
        pygame.mixer.init()
        
        self._setup_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- 顶部工具栏 ---
        top_bar = ctk.CTkFrame(self, height=50)
        top_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        ctk.CTkLabel(top_bar, text="伴侣:").pack(side="left", padx=10)
        self.selector = ctk.CTkOptionMenu(top_bar, values=["猫娘助手", "冷静导师", "赛博伴侣"])
        self.selector.pack(side="left", padx=10)

        self.voice_var = ctk.BooleanVar(value=True)
        self.voice_switch = ctk.CTkSwitch(top_bar, text="语音播放", variable=self.voice_var,
                                         onvalue=True, offvalue=False)
        self.voice_switch.pack(side="right", padx=20)

        # --- 中间对话展示框 ---
        self.chat_box = ctk.CTkTextbox(self, font=("Arial", 14), corner_radius=10)
        self.chat_box.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        # --- 底部输入区域 ---
        self.input_f = ctk.CTkFrame(self, fg_color="transparent")
        self.input_f.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        self.input_f.grid_columnconfigure(1, weight=1) # 让输入框占据剩余空间
        
        # 麦克风按钮 (需求：语音输入)
        self.mic_btn = ctk.CTkButton(self.input_f, text="🎤", width=45, height=45, 
                                    fg_color="#3b3b3b", hover_color="#505050",
                                    command=self.start_voice_input)
        self.mic_btn.grid(row=0, column=0, padx=(0, 10))
        
        # 文字输入框
        self.entry = ctk.CTkEntry(self.input_f, placeholder_text="在这里输入消息，或点击左侧麦克风...", height=45)
        self.entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.send())
        
        # 发送按钮
        self.send_btn = ctk.CTkButton(self.input_f, text="发送", width=100, height=45, command=self.send)
        self.send_btn.grid(row=0, column=2)

    # ================= 语音输入处理逻辑 =================

    def start_voice_input(self):
        """点击麦克风触发"""
        # 1. 修改 UI 状态
        self.mic_btn.configure(text="🔴", state="disabled", fg_color="red")
        self.chat_box.insert("end", "系统: 正在倾听中（5秒），请开始说话...\n")
        self.chat_box.see("end")

        # 2. 启动后台线程录音识别
        threading.Thread(target=self.voice_input_task, daemon=True).start()

    def voice_input_task(self):
        """后台录音识别线程"""
        try:
            # 延迟初始化识别引擎
            if self.stt_engine is None:
                self.stt_engine = STTManager(model_size="base")

            # A. 调用 hardware 模块录音
            success, audio_path = capture_voice(sec=5)
            
            if success:
                # B. 调用 Whisper 识别
                self.master.after(0, lambda: self.chat_box.insert("end", "系统: 正在解析语音...\n"))
                recognized_text = self.stt_engine.transcribe(audio_path)
                
                # C. 回到主线程填充输入框并发送
                if recognized_text and len(recognized_text) > 1:
                    self.master.after(0, lambda: self.finish_voice_input(recognized_text))
                else:
                    self.master.after(0, lambda: self.chat_box.insert("end", "系统: 没听清，请尝试再次说话。\n"))
            else:
                self.master.after(0, lambda: self.chat_box.insert("end", f"录音失败: {audio_path}\n"))

        except Exception as e:
            self.master.after(0, lambda: self.chat_box.insert("end", f"语音模块错误: {e}\n"))
        finally:
            # 恢复按钮状态
            self.master.after(0, lambda: self.mic_btn.configure(text="🎤", state="normal", fg_color="#3b3b3b"))

    def finish_voice_input(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text)
        self.send() # 识别完成后自动触发发送逻辑

    # ================= 消息发送与 AI 处理逻辑 =================

    def send(self):
        user_msg = self.entry.get()
        if not user_msg.strip(): return

        self.chat_box.insert("end", f"你: {user_msg}\n")
        self.entry.delete(0, "end")
        self.chat_box.insert("end", "机器人: 正在思考中...\n")
        self.chat_box.see("end")

        # 启动 AI 处理线程
        threading.Thread(target=self.ai_thread_task, args=(user_msg,), daemon=True).start()

    def ai_thread_task(self, text):
        """后台任务：AI 思考 + TTS 合成"""
        try:
            # 1. 获取回复
            current_persona = self.selector.get()
            prompt_map = {
                "猫娘助手": "你是一个活泼的猫娘，句尾喜欢加'喵'。",
                "冷静导师": "你是一个理性的导师，说话简练深刻。",
                "赛博伴侣": "你是一个来自未来的AI，说话冷幽默且有科技感。"
            }
            ai_reply = self.ai_engine.chat(text, system_prompt=prompt_map.get(current_persona))

            # 2. 合成语音 (如果开启了开关)
            audio_path = None
            if self.voice_var.get():
                # 注意：此时调用的 TTSManager 已包含“合并多段音频”的优化逻辑
                audio_path = self.tts_engine.generate_audio(ai_reply)

            # 3. 渲染界面
            self.master.after(0, lambda: self.display_and_play(ai_reply, audio_path))

        except Exception as e:
            self.master.after(0, lambda: self.chat_box.insert("end", f"系统错误: {e}\n"))

    def display_and_play(self, reply, audio_path):
        """主线程：展示文本并执行播放"""
        self.chat_box.delete("end-2l", "end-1l") 
        self.chat_box.insert("end", f"机器人: {reply}\n\n")
        self.chat_box.see("end")

        if self.voice_var.get() and audio_path:
            self.play_audio_file(audio_path)

    def play_audio_file(self, file_path):
        """音频播放函数"""
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            pygame.mixer.music.load(str(file_path))
            pygame.mixer.music.play()
            print(f"▶️ 正在播放语音: {file_path}")
        except Exception as e:
            print(f"播放失败: {e}")
