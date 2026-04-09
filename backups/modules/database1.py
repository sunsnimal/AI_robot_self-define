import sqlite3
import hashlib
import os
from datetime import datetime

class DBManager:
    def __init__(self, db_path=None):
        """
        初始化数据库管理器
        :param db_path: 数据库文件的路径。如果为 None，则默认为项目根目录/data/db/ai_companion.db
        """
        if db_path is None:
            # 自动定位到 modules 文件夹的上一层（即项目根目录）
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            db_path = os.path.join(project_root, "data", "db", "ai_companion.db")
        
        # --- 核心修正点：确保 data/db 文件夹存在 ---
        db_dir = os.path.dirname(db_path)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
            print(f"📁 已创建数据库目录: {db_dir}")

        self.db_path = db_path
        self.init_db()

    def get_conn(self):
        # 启用外键约束
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def init_db(self):
        """初始化 5 张核心表"""
        with self.get_conn() as conn:
            # 1. 用户表
            conn.execute('''CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                token_balance INTEGER DEFAULT 1000,
                active_robot_id INTEGER,
                FOREIGN KEY (active_robot_id) REFERENCES Robots(robot_id)
            )''')

            # 2. 管理员表
            conn.execute('''CREATE TABLE IF NOT EXISTS Admins (
                admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_name TEXT,
                admin_account TEXT UNIQUE NOT NULL,
                admin_password_hash TEXT NOT NULL,
                role_level INTEGER DEFAULT 0,
                op_logs TEXT
            )''')

            # 3. 机器人配置表
            conn.execute('''CREATE TABLE IF NOT EXISTS Robots (
                robot_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                robot_name TEXT NOT NULL,
                personality_prompt TEXT,
                voice_id TEXT,
                knowledge_path TEXT,
                FOREIGN KEY (user_id) REFERENCES Users(user_id)
            )''')

            # 4. 对话记忆表
            conn.execute('''CREATE TABLE IF NOT EXISTS ChatHistory (
                chat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                robot_id INTEGER,
                role TEXT CHECK(role IN ('user', 'robot')),
                content TEXT,
                emotion_tag TEXT,
                token_usage INTEGER,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES Users(user_id),
                FOREIGN KEY (robot_id) REFERENCES Robots(robot_id)
            )''')

            # 5. 流媒体资源表
            conn.execute('''CREATE TABLE IF NOT EXISTS MediaAssets (
                asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_type TEXT CHECK(file_type IN ('image', 'audio', 'video')),
                file_path TEXT NOT NULL,
                chat_id INTEGER,
                FOREIGN KEY (chat_id) REFERENCES ChatHistory(chat_id) ON DELETE CASCADE
            )''')
            conn.commit()

    # --- 身份验证相关方法 ---
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def register_user(self, username, password):
        try:
            with self.get_conn() as conn:
                conn.execute("INSERT INTO Users (username, password_hash) VALUES (?, ?)",
                             (username, self.hash_password(password)))
                return True
        except sqlite3.IntegrityError:
            return False

    def login_user(self, username, password):
        with self.get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_id, username, active_robot_id FROM Users WHERE username = ? AND password_hash = ?",
                           (username, self.hash_password(password)))
            return cursor.fetchone() 

if __name__ == "__main__":
    db = DBManager()
    print(f"✅ 数据库初始化成功！位置: {db.db_path}")

    def get_user_robots(self, user_id):
        """获取属于特定用户的所有机器人"""
        with self.get_conn() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Robots WHERE user_id = ?", (user_id,))
            return [dict(row) for row in cursor.fetchall()]

    # --- 获取聊天记录 ---
    def get_chat_history(self, robot_id, limit=20):
        """获取某个机器人的历史对话"""
        with self.get_conn() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM ChatHistory
                WHERE robot_id = ?
                ORDER BY timestamp DESC LIMIT ?
            """, (robot_id, limit))
            # 返回时按时间正序排，方便 UI 显示
            return sorted([dict(row) for row in cursor.fetchall()], key=lambda x: x['timestamp'])

    # --- 保存对话记录 ---
    def add_chat_log(self, user_id, robot_id, role, content, token_usage=0):
        """保存对话到数据库"""
        try:
            with self.get_conn() as conn:
                conn.execute("""
                    INSERT INTO ChatHistory (user_id, robot_id, role, content, token_usage)
                    VALUES (?, ?, ?, ?, ?)
                """, (user_id, robot_id, role, content, token_usage))
                conn.commit()
                return True
        except Exception as e:
            print(f"❌ 记录对话失败: {e}")
            return False

    # --- 辅助方法：通过名字获取 ID ---
    def get_robot_by_name(self, user_id, robot_name):
        with self.get_conn() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM Robots WHERE user_id = ? AND robot_name = ?", (user_id, robot_name))
            return dict(cursor.fetchone()) if cursor.rowcount != 0 else None
