import os
import base64
import re
from volcenginesdkarkruntime import Ark

def encode_image(image_path):
    """将本地图片转换为 Base64 编码字符串"""
    if not os.path.exists(image_path):
        return None
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8').strip()

def get_ai_vision_analysis(image_path, user_prompt, system_prompt="你是一个亲切的朋友"):
    """
    核心 API：输入图片和性格设定，返回带情感标签和 Token 统计的结构化结果
    """
    # 1. 检查环境变量
    api_key = os.getenv('ARK_API_KEY')
    endpoint_id = os.getenv('VISION_ENDPOINT_ID') # 识图模型的接入点 ID
    
    if not api_key or not endpoint_id:
        return {"status": "error", "content": "环境变量缺失 (ARK_API_KEY 或 VISION_ENDPOINT_ID)", "token_usage": 0, "emotion": "Normal"}

    # 2. 图像编码
    base64_image = encode_image(image_path)
    if not base64_image:
        return {"status": "error", "content": "找不到图片文件", "token_usage": 0, "emotion": "Normal"}

    # 3. 构造增强型提示词 (强制要求 AI 返回情感标签)
    # 我们在 System Prompt 后面追加一段指令
    full_system_prompt = f"{system_prompt}\n请在回答的最后，务必用方括号标注你此刻的心情，例如 [Happy], [Thinking], [Surprised], [Sad], [Normal]。"

    try:
        client = Ark(base_url='https://ark.cn-beijing.volces.com/api/v3', api_key=api_key)
        
        response = client.responses.create(
            model=endpoint_id,
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_image", "image_url": f"data:image/jpeg;base64,{base64_image}"},
                        {"type": "input_text", "text": f"System Instruction: {full_system_prompt}\nUser Question: {user_prompt}"},
                    ],
                }
            ]
        )

        # 4. 解析结果和 Token
        ai_raw_text = ""
        for item in response.output:
            if item.type == 'message':
                ai_raw_text = item.content[0].text
                break
        
        token_count = response.usage.total_tokens if hasattr(response, 'usage') else 0

        # 5. 使用正则提取情感标签
        # 查找类似 [Happy] 的内容
        emotion_match = re.search(r"\[(Happy|Thinking|Surprised|Sad|Normal)\]", ai_raw_text)
        if emotion_match:
            emotion = emotion_match.group(1)
            # 提取后把标签从正文中删掉，让输出更干净
            clean_text = ai_raw_text.replace(emotion_match.group(0), "").strip()
        else:
            emotion = "Normal"
            clean_text = ai_raw_text

        return {
            "status": "success",
            "content": clean_text,
            "token_usage": token_count,
            "emotion": emotion
        }

    except Exception as e:
        return {
            "status": "error", 
            "content": f"调用 AI 出错: {str(e)}", 
            "token_usage": 0, 
            "emotion": "Normal"
        }

# --- 模块自测代码 ---
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv() # 测试前先加载 .env
    
    # 请确保 data/pictures/1.jpeg 存在，或者修改为现有路径
    test_img = "data/pictures/1.jpeg" 
    test_res = get_ai_vision_analysis(
        image_path=test_img,
        user_prompt="看看我手里拿的是什么？",
        system_prompt="你是一个资深吃货老友，说话非常热情和俏皮。"
    )
    print("--- 视觉模块自测结果 ---")
    print(test_res)
