import customtkinter as ctk
import threading
import os
import pygame
import time
import pyaudio
import wave
from datetime import datetime

# 导入你的后端模块
from modules.AI import AIProvider
from modules.tts_wrapper import TTSManager
from modules.stt_wrapper import STTManager

class ChatPage(ctk.CTkFrame):
    def __init__(self, master):
        # 注意：master 是 MainView，MainView 的 master 是 AppController (包含 db 实例)
        super().__init__(master, fg_color="transparent")
        
        # 1. 初始化后端与数据库连接
        self.app_root = self.master.master # 获取顶层 App 实例
        self.db = self.app_root.db         # 获取数据库管理器
        self.user_data = self.app_root.current_user # (id, name, robot_id)

        self.ai_engine = AIProvider()
        self.tts_engine = TTSManager(os.getenv("MY_APPID"), os.getenv("MY_ACCESS_TOKEN"))
        self.stt_engine = None 
        
        # 录音状态控制
        self.is_recording = False
        
        pygame.mixer.init()
        self._setup_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- 顶部：机器人选择与语音开关 ---
        top_bar = ctk.CTkFrame(self, height=50)
        top_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        ctk.CTkLabel(top_bar, text="正在对话:").pack(side="left", padx=10)
        self.robot_selector = ctk.CTkOptionMenu(top_bar, values=["猫娘助手", "冷静导师", "赛博伴侣"])
        self.robot_selector.pack(side="left", padx=10)

        self.voice_var = ctk.BooleanVar(value=True)
        self.voice_switch = ctk.CTkSwitch(top_bar, text="语音输出", variable=self.voice_var)
        self.voice_switch.pack(side="right", padx=20)

        # --- 中间：对话展示区 ---
        self.chat_box = ctk.CTkTextbox(self, font=("Arial", 14), corner_radius=10)
        self.chat_box.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        # --- 底部：输入区域 ---
        self.input_f = ctk.CTkFrame(self, fg_color="transparent")
        self.input_f.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        self.input_f.grid_columnconfigure(1, weight=1)
        
        # 麦克风/停止按钮
        self.mic_btn = ctk.CTkButton(self.input_f, text="🎤", width=45, height=45, 
                                    command=self.toggle_recording)
        self.mic_btn.grid(row=0, column=0, padx=(0, 10))
        
        self.entry = ctk.CTkEntry(self.input_f, placeholder_text="在这里输入消息...", height=45)
        self.entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.send())
        
        self.send_btn = ctk.CTkButton(self.input_f, text="发送", width=100, height=45, command=self.send)
        self.send_btn.grid(row=0, column=2)

    # ================= 数据库存储逻辑 =================

    def save_chat_to_db(self, role, content):
        """将对话记录保存到数据库"""
        try:
            # 获取当前选中的机器人ID或名字
            robot_name = self.robot_selector.get()
            user_id = self.user_data[0]
            
            with self.db.get_conn() as conn:
                conn.execute('''
                    INSERT INTO ChatHistory (user_id, robot_id, role, content, timestamp)
                    VALUES (?, (SELECT robot_id FROM Robots WHERE robot_name = ?), ?, ?, ?)
                ''', (user_id, robot_name, role, content, datetime.now()))
                conn.commit()
            print(f"💾 已存入数据库: [{role}] {content[:15]}...")
        except Exception as e:
            print(f"数据库写入失败: {e}")

    # ================= 交互式录音逻辑 =================

    def toggle_recording(self):
        """点击麦克风按钮：开始录音或手动停止"""
        if not self.is_recording:
            # 开启录音
            self.is_recording = True
            self.mic_btn.configure(text="⏹️", fg_color="#d32f2f", hover_color="#b71c1c")
            self.chat_box.insert("end", "系统: 录音中... (最长10秒，再次点击可停止)\n")
            self.chat_box.see("end")
            threading.Thread(target=self.recording_task, daemon=True).start()
        else:
            # 手动停止
            self.is_recording = False
            self.mic_btn.configure(text="🎤", fg_color="#3b3b3b", hover_color="#505050")

    def recording_task(self):
        """核心录音循环任务"""
        p = pyaudio.PyAudio()
        stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=1024)
        
        frames = []
        max_duration = 10  # 最大10秒
        start_time = time.time()
        
        # 循环录制，直到标志位被设为 False 或 达到10秒
        while self.is_recording and (time.time() - start_time) < max_duration:
            data = stream.read(1024, exception_on_overflow=False)
            frames.append(data)
        
        # 录音结束处理
        self.is_recording = False
        stream.stop_stream()
        stream.close()
        p.terminate()
        
        # 恢复按钮 UI
        self.master.after(0, lambda: self.mic_btn.configure(text="🎤", fg_color="#3b3b3b"))

        # 保存临时文件并识别
        temp_path = os.path.join("data", "voices", "temp_input.wav")
        with wave.open(temp_path, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
            wf.setframerate(16000)
            wf.writeframes(b''.join(frames))
        
        self.process_stt(temp_path)

    def process_stt(self, path):
        """执行文字识别"""
        if self.stt_engine is None:
            self.stt_engine = STTManager()
        
        self.master.after(0, lambda: self.chat_box.insert("end", "系统: 识别中...\n"))
        text = self.stt_engine.transcribe(path)
        
        if text and len(text) > 1:
            self.master.after(0, lambda: self._auto_send_stt(text))
        else:
            self.master.after(0, lambda: self.chat_box.insert("end", "系统: 听不清，请再说一次。\n"))

    def _auto_send_stt(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text)
        self.send()

    # ================= 消息发送逻辑 =================

    def send(self):
        user_msg = self.entry.get()
        if not user_msg.strip(): return

        # 展示并存入数据库
        self.chat_box.insert("end", f"你: {user_msg}\n")
        self.save_chat_to_db("user", user_msg)
        
        self.entry.delete(0, "end")
        self.chat_box.insert("end", "机器人: 正在思考中...\n")
        self.chat_box.see("end")

        threading.Thread(target=self.ai_thread_task, args=(user_msg,), daemon=True).start()

    def ai_thread_task(self, text):
        """处理 AI 与 TTS"""
        try:
            current_persona = self.robot_selector.get()
            prompt_map = {
                "猫娘助手": "你是一个可爱的猫娘，句尾喜欢加'喵'。",
                "冷静导师": "你是一个理性的导师，说话简练深刻。",
                "赛博伴侣": "你是一个冷幽默的赛博朋克角色。"
            }
            ai_reply = self.ai_engine.chat(text, system_prompt=prompt_map.get(current_persona))

            # 存储 AI 的回复
            self.save_chat_to_db("robot", ai_reply)

            audio_path = None
            if self.voice_var.get():
                audio_path = self.tts_engine.generate_audio(ai_reply)

            self.master.after(0, lambda: self.display_and_play(ai_reply, audio_path))
        except Exception as e:
            self.master.after(0, lambda: self.chat_box.insert("end", f"系统错误: {e}\n"))

    def display_and_play(self, reply, audio_path):
        self.chat_box.delete("end-2l", "end-1l") 
        self.chat_box.insert("end", f"机器人: {reply}\n\n")
        self.chat_box.see("end")

        if self.voice_var.get() and audio_path:
            self.play_audio_file(audio_path)

    def play_audio_file(self, file_path):
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            pygame.mixer.music.load(str(file_path))
            pygame.mixer.music.play()
        except Exception as e:
            print(f"播放失败: {e}")
