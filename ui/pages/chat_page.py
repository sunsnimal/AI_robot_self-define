import customtkinter as ctk
import threading
import os
import pygame
import time
import pyaudio
import wave
from datetime import datetime

# 导入后端模块
from modules.AI import AIProvider
from modules.tts_wrapper import TTSManager
from modules.stt_wrapper import STTManager

class ChatPage(ctk.CTkFrame):
    def __init__(self, master):
        # 这里的 master 是 MainView, MainView 的 master 是 AppController
        super().__init__(master, fg_color="transparent")
        
        # 1. 初始化后端与数据库连接
        self.app_root = self.master.master  # 获取顶层 App 实例，用于全局变量和数据库
        self.db = self.app_root.db          # 获取数据库管理器实例
        self.user_data = self.app_root.current_user 

        self.ai_engine = AIProvider()
        self.tts_engine = TTSManager(
            os.getenv("MY_APPID"), 
            os.getenv("MY_ACCESS_TOKEN")
        )
        self.stt_engine = None # 懒加载识别引擎
        
        # 2. 状态控制变量
        self.is_recording = False
        self.last_msg_pos = "0.0" # 记录“思考中”文字的位置
        
        # 3. 初始化音频播放器
        pygame.mixer.init()
        
        self._setup_ui()

    def _setup_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- 顶部工具栏 ---
        top_bar = ctk.CTkFrame(self, height=50)
        top_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)
        
        ctk.CTkLabel(top_bar, text="正在对话:").pack(side="left", padx=10)
        
        # 下拉菜单：切换机器人并同步全局状态
        self.robot_selector = ctk.CTkOptionMenu(
            top_bar, 
            values=list(self.app_root.robot_prompts.keys()),
            command=self.sync_robot_to_global
        )
        self.robot_selector.set(self.app_root.active_robot_name)
        self.robot_selector.pack(side="left", padx=10)

        # 语音播放开关
        self.voice_var = ctk.BooleanVar(value=True)
        self.voice_switch = ctk.CTkSwitch(top_bar, text="语音输出", variable=self.voice_var)
        self.voice_switch.pack(side="right", padx=20)

        # --- 中间对话展示框 ---
        self.chat_box = ctk.CTkTextbox(self, font=("Arial", 14), corner_radius=10)
        self.chat_box.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.chat_box.insert("0.0", f"系统: 已连接到机器人 [{self.app_root.active_robot_name}]\n\n")

        # --- 底部输入区域 ---
        input_f = ctk.CTkFrame(self, fg_color="transparent")
        input_f.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        input_f.grid_columnconfigure(1, weight=1)
        
        # 麦克风/停止按钮 (需求：10秒上限且可手动停止)
        self.mic_btn = ctk.CTkButton(self.input_f if hasattr(self, 'input_f') else input_f, 
                                    text="🎤", width=45, height=45, 
                                    command=self.toggle_recording)
        self.mic_btn.grid(row=0, column=0, padx=(0, 10))
        
        self.entry = ctk.CTkEntry(input_f, placeholder_text="在这里输入消息...", height=45)
        self.entry.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.send())
        
        self.send_btn = ctk.CTkButton(input_f, text="发送", width=100, height=45, command=self.send)
        self.send_btn.grid(row=0, column=2)

    # ================= 状态同步逻辑 =================

    def sync_robot_to_global(self, selection):
        """将当前页面选中的机器人同步到主框架全局变量"""
        self.app_root.active_robot_name = selection
        self.chat_box.insert("end", f"\n[系统]: 全格人格已同步为 {selection}\n")
        self.chat_box.see("end")

    # ================= 数据库存储逻辑 =================

    def save_chat_to_db(self, role, content):
        """按照规整格式将对话存入数据库 ChatHistory 表"""
        try:
            robot_name = self.app_root.active_robot_name
            user_id = self.user_data[0]
            
            with self.db.get_conn() as conn:
                # 查找机器人 ID 并插入聊天记录
                conn.execute('''
                    INSERT INTO ChatHistory (user_id, robot_id, role, content, timestamp)
                    VALUES (?, (SELECT robot_id FROM Robots WHERE robot_name = ?), ?, ?, ?)
                ''', (user_id, robot_name, role, content, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                conn.commit()
        except Exception as e:
            print(f"数据库存储失败: {e}")

    # ================= 交互式录音与识别 =================

    def toggle_recording(self):
        """控制录音的开始与手动停止"""
        if not self.is_recording:
            self.is_recording = True
            self.mic_btn.configure(text="⏹️", fg_color="#d32f2f", hover_color="#b71c1c")
            self.chat_box.insert("end", "系统: 录音中... (限10s，再次点击停止)\n")
            self.chat_box.see("end")
            threading.Thread(target=self.recording_task, daemon=True).start()
        else:
            self.is_recording = False # 设为 False 即可让线程自动跳出循环并停止录音

    def recording_task(self):
        """执行录制并在结束时触发识别"""
        p = pyaudio.PyAudio()
        stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=1024)
        
        frames = []
        start_time = time.time()
        
        # 持续录制，直到 1. 手动设为 False 2. 时间超过 10s
        while self.is_recording and (time.time() - start_time) < 10:
            data = stream.read(1024, exception_on_overflow=False)
            frames.append(data)
        
        # 结束录音并释放硬件
        self.is_recording = False
        stream.stop_stream()
        stream.close()
        p.terminate()
        
        # 恢复 UI
        self.master.after(0, lambda: self.mic_btn.configure(text="🎤", fg_color=["#3B8ED0", "#1F538D"]))

        # 临时保存文件
        temp_path = os.path.join("data", "voices", "temp_voice_input.wav")
        os.makedirs(os.path.dirname(temp_path), exist_ok=True)
        with wave.open(temp_path, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(p.get_sample_size(pyaudio.paInt16))
            wf.setframerate(16000)
            wf.writeframes(b''.join(frames))
        
        # 触发识别
        self.process_stt(temp_path)

    def process_stt(self, path):
        if self.stt_engine is None:
            self.stt_engine = STTManager()
        
        self.master.after(0, lambda: self.chat_box.insert("end", "系统: 识别文字中...\n"))
        text = self.stt_engine.transcribe(path)
        
        if text and len(text) > 1:
            # 填入文字并自动发送
            self.master.after(0, lambda: self._auto_send_recognized_text(text))
        else:
            self.master.after(0, lambda: self.chat_box.insert("end", "系统: 没听清，请尝试再次说话。\n"))

    def _auto_send_recognized_text(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text)
        self.send()

    # ================= AI 核心处理流程 =================

    def send(self):
        user_msg = self.entry.get()
        if not user_msg.strip(): return

        # 1. 界面展示并存入数据库
        self.chat_box.insert("end", f"你: {user_msg}\n")
        self.save_chat_to_db("user", user_msg)
        
        self.entry.delete(0, "end")
        self.chat_box.insert("end", "机器人: 正在思考中...\n")
        self.last_msg_pos = self.chat_box.index("end-2c")
        self.chat_box.see("end")

        # 2. 开启线程调用后端
        threading.Thread(target=self.ai_thread_task, args=(user_msg,), daemon=True).start()

    def ai_thread_task(self, text):
        try:
            # A. 获取当前全局设定的机器人及其 Prompt
            active_robot = self.app_root.active_robot_name
            system_prompt = self.app_root.robot_prompts.get(active_robot, "你是一个AI伴侣")

            # B. 请求 AI 回复
            ai_reply = self.ai_engine.chat(text, system_prompt=system_prompt)

            # C. 将回复存入数据库
            self.save_chat_to_db("robot", ai_reply)

            # D. 生成语音（如果开关开启）
            audio_path = None
            if self.voice_var.get():
                audio_path = self.tts_engine.generate_audio(ai_reply)

            # E. 回到主线程展示和播放
            self.master.after(0, lambda: self.display_and_play(ai_reply, audio_path))
            
        except Exception as e:
            self.master.after(0, lambda: self.chat_box.insert("end", f"系统错误: {e}\n"))

    def display_and_play(self, reply, audio_path):
        """主线程：渲染最终回复并播放语音"""
        # 删除“思考中”标记
        self.chat_box.delete(f"{self.last_msg_pos} linestart", "end")
        self.chat_box.insert("end", f"机器人: {reply}\n\n")
        self.chat_box.see("end")

        # 实时语音外放
        if self.voice_var.get() and audio_path:
            self.play_audio_file(audio_path)

    def play_audio_file(self, file_path):
        try:
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.stop()
            pygame.mixer.music.load(str(file_path))
            pygame.mixer.music.play()
        except Exception as e:
            print(f"播放音频失败: {e}")
