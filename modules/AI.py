# modules/AI.py
import warnings
import os
import base64
from volcenginesdkarkruntime import Ark
from modules.database import DBManager # 引入数据库模块

warnings.filterwarnings("ignore", category=UserWarning)

class AIProvider:
    def __init__(self, api_key=None, model_name="doubao-seed-2-0-lite-260215"):
        self.api_key = api_key or os.getenv('ARK_API_KEY')
        self.model_name = model_name
        
        if not self.api_key:
            raise ValueError("错误：未找到 API Key。")
            
        self.client = Ark(
            base_url='https://ark.cn-beijing.volces.com/api/v3',
            api_key=self.api_key,
        )
        
        # 链接数据库
        self.db = DBManager()

    # --- 原有接口保持不变 ---
    def _encode_image(self, image_path):
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"找不到图片文件: {image_path}")
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def chat(self, user_input, system_prompt="你是一个贴心的数字伴侣"):
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input},
                ],
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"文本对话异常: {str(e)}"

    def analyze_image(self, image_path, user_prompt="你看到了什么？"):
        """接口保持不变，供 VisionPage 调用"""
        try:
            base64_image = self._encode_image(image_path)
            response = self.client.responses.create(
                model=self.model_name,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_image", "image_url": f"data:image/jpeg;base64,{base64_image}"},
                            {"type": "input_text", "text": user_prompt},
                        ],
                    }
                ]
            )
            for item in response.output:
                if item.type == 'message':
                    return item.content[0].text
            return "AI 没有生成任何有效回复"
        except Exception as e:
            return f"视觉识图异常: {str(e)}"

    # --- “我的机器人” 模块所需的新方法 ---

    def get_my_robots_data(self, user_id):
        """获取机器人工坊里的所有机器人及其配置"""
        return self.db.get_user_robots(user_id)

    def load_robot_history(self, robot_id):
        """加载历史对话记录"""
        return self.db.get_chat_history(robot_id)

    def record_interaction(self, user_id, robot_name, role, content):
        """将 VisionPage 或 ChatPage 的互动存入数据库"""
        robot = self.db.get_robot_by_name(user_id, robot_name)
        if robot:
            self.db.add_chat_log(user_id, robot['robot_id'], role, content)
