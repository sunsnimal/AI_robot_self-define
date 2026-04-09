# ui/pages/gallery_page.py
import customtkinter as ctk
from PIL import Image
import os
import sqlite3

class GalleryPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.app_root = self.winfo_toplevel()
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # 定义资源路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(os.path.dirname(current_dir))
        self.pictures_dir = os.path.join(self.project_root, "data", "pictures")
        self.voices_dir = os.path.join(self.project_root, "data", "voices")

        self._setup_ui()

    def _setup_ui(self):
        # --- 1. 顶部栏 (标题与过滤) ---
        header_f = ctk.CTkFrame(self, fg_color="transparent")
        header_f.grid(row=0, column=0, padx=30, pady=(30, 10), sticky="ew")
        header_f.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(header_f, text="🎞️ 记忆长廊", font=("Arial", 28, "bold")).grid(row=0, column=0, sticky="w")
        
        # 过滤器区
        filter_f = ctk.CTkFrame(header_f, fg_color="transparent")
        filter_f.grid(row=0, column=1, sticky="e")
        
        ctk.CTkLabel(filter_f, text="筛选类型:").pack(side="left", padx=5)
        self.filter_menu = ctk.CTkOptionMenu(filter_f, values=["📸 视觉留影 (相册)", "📝 历史对话", "🎙️ 语音印记"],
                                             command=self.switch_view)
        self.filter_menu.pack(side="left", padx=5)

        # --- 2. 核心内容展示区 (带滚动的容器) ---
        self.content_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.content_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        # 默认加载图片相册视图
        self.load_pictures_view()

    def switch_view(self, choice):
        """根据下拉菜单的选择切换展示内容"""
        # 清空当前内容
        for child in self.content_frame.winfo_children():
            child.destroy()
            
        if "相册" in choice:
            self.load_pictures_view()
        elif "对话" in choice:
            self.load_chat_history_view()
        elif "语音" in choice:
            self.load_voice_view()

    # =================================================================
    # 视图 1：视觉留影 (从 data/pictures 加载)
    # =================================================================
    def load_pictures_view(self):
        """加载 AI 视觉系统拍摄的照片形成照片墙"""
        self.content_frame.grid_columnconfigure((0, 1, 2), weight=1) # 3列照片墙
        
        if not os.path.exists(self.pictures_dir):
            os.makedirs(self.pictures_dir)
            
        # 获取所有 jpg/png 文件并按修改时间倒序排列
        images = [f for f in os.listdir(self.pictures_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        images.sort(key=lambda x: os.path.getmtime(os.path.join(self.pictures_dir, x)), reverse=True)

        if not images:
            ctk.CTkLabel(self.content_frame, text="还没有拍摄过照片呢...\n去「视觉观察」页面让伴侣看看你吧！", 
                         text_color="gray", font=("Arial", 14)).grid(row=0, column=1, pady=50)
            return

        for index, img_name in enumerate(images):
            row = index // 3
            col = index % 3
            img_path = os.path.join(self.pictures_dir, img_name)
            
            card = ctk.CTkFrame(self.content_frame, corner_radius=10)
            card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
            try:
                # 缩放并显示图片
                pil_img = Image.open(img_path)
                ctk_img = ctk.CTkImage(pil_img, size=(200, 150))
                ctk.CTkLabel(card, image=ctk_img, text="").pack(pady=(10,0))
                
                # 显示文件名和基本信息
                ctk.CTkLabel(card, text=img_name, font=("Arial", 12, "bold")).pack(pady=5)
            except Exception as e:
                ctk.CTkLabel(card, text=f"图片损坏\n{img_name}").pack(pady=20)

    # =================================================================
    # 视图 2：历史对话 (从数据库 ChatHistory 表读取)
    # =================================================================
    def load_chat_history_view(self):
        """加载全局的对话历史流水"""
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure((1,2), weight=0) # 恢复单列布局
        
        user_id = getattr(self.app_root, "current_user_id", 1)
        
        try:
            with self.app_root.db.get_conn() as conn:
                conn.row_factory = sqlite3.Row
                # 联合查询，获取机器人名字和聊天内容
                cursor = conn.execute("""
                    SELECT c.role, c.content, c.timestamp, r.robot_name 
                    FROM ChatHistory c
                    LEFT JOIN Robots r ON c.robot_id = r.robot_id
                    WHERE c.user_id = ? 
                    ORDER BY c.timestamp DESC LIMIT 50
                """, (user_id,))
                records = cursor.fetchall()

            if not records:
                ctk.CTkLabel(self.content_frame, text="暂无对话记录", text_color="gray").grid(row=0, column=0, pady=50)
                return

            for i, rec in enumerate(records):
                role = rec["role"]
                time_str = rec["timestamp"]
                bot_name = rec["robot_name"] or "未知伴侣"
                
                # 不同角色不同颜色框
                is_user = (role == "user")
                bg_color = "#2b2b2b" if is_user else "#1c3c5a"
                align = "e" if is_user else "w"
                name_display = "你" if is_user else f"🤖 {bot_name}"

                msg_f = ctk.CTkFrame(self.content_frame, fg_color=bg_color, corner_radius=8)
                msg_f.grid(row=i, column=0, pady=5, padx=20, sticky=align)
                
                ctk.CTkLabel(msg_f, text=f"{name_display}  •  {time_str}", font=("Arial", 10), text_color="gray").pack(anchor="w", padx=10, pady=(5,0))
                ctk.CTkLabel(msg_f, text=rec["content"], font=("Arial", 14), justify="left", wraplength=600).pack(anchor="w", padx=10, pady=(2, 10))

        except Exception as e:
             ctk.CTkLabel(self.content_frame, text=f"加载记录失败: {e}").grid(row=0, column=0)

    # =================================================================
    # 视图 3：语音印记 (从 data/voices 或 training_voice 加载)
    # =================================================================
    def load_voice_view(self):
        """展示系统录制的音频文件列表"""
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        if not os.path.exists(self.voices_dir):
            os.makedirs(self.voices_dir)
            
        audios = [f for f in os.listdir(self.voices_dir) if f.lower().endswith(('.wav', '.mp3'))]
        
        if not audios:
            ctk.CTkLabel(self.content_frame, text="记忆库里还没有语音文件呢~", text_color="gray").grid(row=0, column=0, pady=50)
            return

        for i, audio in enumerate(audios):
            card = ctk.CTkFrame(self.content_frame, fg_color="#333333")
            card.grid(row=i, column=0, sticky="ew", padx=20, pady=5)
            card.grid_columnconfigure(1, weight=1)
            
            ctk.CTkLabel(card, text="🎵").grid(row=0, column=0, padx=15, pady=10)
            ctk.CTkLabel(card, text=audio, font=("Arial", 14)).grid(row=0, column=1, sticky="w")
            
            # 因为 CTk 无法直接播放音频，这里放一个提示按钮，未来可接系统播放器
            ctk.CTkButton(card, text="路径已记录", width=80, state="disabled").grid(row=0, column=2, padx=15)
