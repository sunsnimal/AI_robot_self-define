import base64
import os
import requests
import json
import sys

# 1. 动态获取项目根目录路径
# 获取当前文件 (modules/voice_clone.py) 的绝对路径
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
# 向上跳一级得到项目根目录 (AI_Companion_Project)
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
# 定位到数据存储目录
TRAINING_VOICE_DIR = os.path.join(PROJECT_ROOT, "data", "training_voice")

HOST = "https://openspeech.bytedance.com"

def train(appid, token, audio_filename, spk_id):
    """
    提交训练请求
    :param audio_filename: 存放在 data/training_voice/ 目录下的文件名 (如 'sample.wav')
    """
    url = HOST + "/api/v1/mega_tts/audio/upload"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer;{token}",
        "Resource-Id": "volc.megatts.voiceclone",
    }
    
    # 构造完整的文件路径
    audio_path = os.path.join(TRAINING_VOICE_DIR, audio_filename)
    
    encoded_data, audio_format = encode_audio_file(audio_path)
    audios = [{"audio_bytes": encoded_data, "audio_format": audio_format}]
    
    data = {
        "appid": appid, 
        "speaker_id": spk_id, 
        "audios": audios, 
        "source": 2,
        "language": 0, 
        "model_type": 1
    }
    
    try:
        response = requests.post(url, json=data, headers=headers, timeout=30)
        return response.status_code, response.json()
    except Exception as e:
        return 500, {"message": str(e)}

def get_status(appid, token, spk_id):
    """查询训练状态"""
    url = HOST + "/api/v1/mega_tts/status"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer;{token}",
        "Resource-Id": "volc.megatts.voiceclone",
    }
    body = {"appid": appid, "speaker_id": spk_id}
    try:
        response = requests.post(url, headers=headers, json=body, timeout=10)
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def encode_audio_file(file_path):
    if not os.path.exists(file_path):
        print(f"❌ 错误: 找不到音频文件 {file_path}")
        # 确保目录存在，方便用户检查
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        sys.exit(1)
    with open(file_path, 'rb') as audio_file:
        audio_data = audio_file.read()
        encoded_data = str(base64.b64encode(audio_data), "utf-8")
        audio_format = os.path.splitext(file_path)[1][1:] # 获取后缀名如 'wav'
        return encoded_data, audio_format

if __name__ == "__main__":
    # --- 模块自测逻辑 ---
    from dotenv import load_dotenv
    load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

    APPID = os.getenv("MY_APPID")
    TOKEN = os.getenv("MY_ACCESS_TOKEN")
    
    # 测试时，请确保 data/training_voice/ 目录下有一个 test.wav
    TEST_AUDIO = "test.mp3" 
    TEST_SPK_ID = "S_zPSsJWdX1"

    print(f"项目根目录: {PROJECT_ROOT}")
    print(f"训练音频目录: {TRAINING_VOICE_DIR}")

    if not APPID or not TOKEN:
        print("❌ 错误: 请在 .env 中设置 MY_APPID 和 MY_ACCESS_TOKEN")
    else:
        # 执行训练
        code, res = train(APPID, TOKEN, TEST_AUDIO, TEST_SPK_ID)
        print(f"训练提交结果 ({code}):", res)
        
        # 查询状态
        status = get_status(APPID, TOKEN, TEST_SPK_ID)
        print("当前状态:", status)
