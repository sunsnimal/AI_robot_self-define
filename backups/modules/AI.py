# modules/AI.py
import warnings
import os
import base64
from volcenginesdkarkruntime import Ark

# 屏蔽 Pydantic 兼容性警告
warnings.filterwarnings("ignore", category=UserWarning)

class AIProvider:
    def __init__(self, api_key=None, model_name="doubao-seed-2-0-lite-260215"):
        """
        初始化 AI 供应类
        :param api_key: 如果不传，则从环境变量 ARK_API_KEY 读取
        :param model_name: 使用的模型接入点 ID
        """
        self.api_key = api_key or os.getenv('ARK_API_KEY')
        self.model_name = model_name
        
        if not self.api_key:
            raise ValueError("错误：未找到 API Key。请设置环境变量 ARK_API_KEY 或在初始化时传入。")
            
        # 初始化客户端 (全局只初始化一次)
        self.client = Ark(
            base_url='https://ark.cn-beijing.volces.com/api/v3',
            api_key=self.api_key,
        )

    def _encode_image(self, image_path):
        """内部工具：将本地图片转换为 Base64"""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"找不到图片文件: {image_path}")
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    def chat(self, user_input, system_prompt="你是一个贴心的数字伴侣"):
        """
        纯文本对话接口
        """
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
        """
        视觉识图接口
        :param image_path: 图片的完整绝对路径
        """
        try:
            base64_image = self._encode_image(image_path)
            
            response = self.client.responses.create(
                model=self.model_name,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_image",
                                "image_url": f"data:image/jpeg;base64,{base64_image}"
                            },
                            {
                                "type": "input_text",
                                "text": user_prompt
                            },
                        ],
                    }
                ]
            )

            # 提取回答文本
            for item in response.output:
                if item.type == 'message':
                    return item.content[0].text
            return "AI 没有生成任何有效回复"

        except Exception as e:
            return f"视觉识图异常: {str(e)}"

# --- 独立测试部分 ---
if __name__ == "__main__":
    # 假设你已经 source 了环境变量
    try:
        ai = AIProvider()
        
        print("--- 测试 1: 纯文本对话 ---")
        print(ai.chat("你好呀，今天心情怎么样？"))
        
        # 测试识图 (请确保路径下有图)
        # print("--- 测试 2: 视觉识图 ---")
        # print(ai.analyze_image("data/pictures/1.jpg", "看看这图里有什么"))
        
    except Exception as e:
        print(e)
