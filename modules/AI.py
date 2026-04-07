import warnings
# 1. 屏蔽 Pydantic 兼容性警告
warnings.filterwarnings("ignore", category=UserWarning)

import os
import base64
from volcenginesdkarkruntime import Ark

# 获取项目根目录
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

def encode_image(image_path):
    """将本地图片转换为 Base64 编码字符串"""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def analyze_image(image_filename, user_prompt=None):
    """
    核心调用函数：识图并返回 AI 描述
    :param image_filename: 图片文件名 (默认从 data/pictures 目录读取)
    :param user_prompt: 自定义提示词，如果不传则使用默认大吃货人设
    """
    # 2. 从环境变量读取秘钥
    api_key = os.getenv('ARK_API_KEY')
    if not api_key:
        return "错误：未找到环境变量 ARK_API_KEY"

    # 3. 构造默认提示词
    if user_prompt is None:
        user_prompt = "你看到了什么（假设你是一个大吃货，以对话的口吻，字数控制在50字以内）"

    # 4. 定位图片绝对路径 (基于新的工程结构：data/pictures)
    image_path = os.path.join(PROJECT_ROOT, "data", "pictures", image_filename)

    if not os.path.exists(image_path):
        return f"错误：找不到图片文件 {image_path}"

    try:
        # 5. 初始化 AI 客户端
        client = Ark(
            base_url='https://ark.cn-beijing.volces.com/api/v3',
            api_key=api_key,
        )

        base64_image = encode_image(image_path)

        # 6. 发起请求
        response = client.responses.create(
            model="doubao-seed-2-0-lite-260215",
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

        # 7. 提取回答文本 (逻辑健壮性优化)
        for item in response.output:
            if item.type == 'message':
                return item.content[0].text
        
        return "AI 没有生成任何有效回复"

    except Exception as e:
        return f"接口调用异常: {str(e)}"

# --- 下面是测试部分：只有直接运行此脚本时才会执行 ---
if __name__ == "__main__":
    import argparse
    from dotenv import load_dotenv
    
    # 加载 .env 秘钥
    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

    parser = argparse.ArgumentParser(description="AI 识图模块独立测试")
    parser.add_argument("--image", type=str, default="1.jpg", help="data/pictures 目录下的图片名")
    parser.add_argument("--text", type=str, help="自定义提示词")
    
    args = parser.parse_args()

    print(f"正在测试 AI 模块，图片: {args.image}...")
    result = analyze_image(args.image, args.text)
    print("-" * 30)
    print("AI 回复内容如下：")
    print(result)
    print("-" * 30)
