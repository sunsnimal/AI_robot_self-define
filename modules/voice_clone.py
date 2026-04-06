import base64
import os
import requests
import json  # 修复了原代码漏掉的 import
import sys

host = "https://openspeech.bytedance.com"

def train(appid, token, audio_path, spk_id):
    url = host + "/api/v1/mega_tts/audio/upload"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer;{token}", # 保持原样使用分号
        "Resource-Id": "volc.megatts.voiceclone",
    }
    encoded_data, audio_format = encode_audio_file(audio_path)
    audios = [{"audio_bytes": encoded_data, "audio_format": audio_format}]
    
    # 构造请求体
    data = {
        "appid": appid, 
        "speaker_id": spk_id, 
        "audios": audios, 
        "source": 2,
        "language": 0, 
        "model_type": 1
    }
    
    response = requests.post(url, json=data, headers=headers)
    print(f"--- 训练请求状态: {response.status_code} ---")
    if response.status_code != 200:
        print("错误信息:", response.text)
        return
    print("返回结果:", response.json())

def get_status(appid, token, spk_id):
    url = host + "/api/v1/mega_tts/status"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer;{token}",
        "Resource-Id": "volc.megatts.voiceclone",
    }
    body = {"appid": appid, "speaker_id": spk_id}
    response = requests.post(url, headers=headers, json=body)
    print("--- 状态查询结果 ---")
    print(response.json())

def encode_audio_file(file_path):
    if not os.path.exists(file_path):
        print(f"错误: 找不到音频文件 {file_path}")
        sys.exit(1)
    with open(file_path, 'rb') as audio_file:
        audio_data = audio_file.read()
        encoded_data = str(base64.b64encode(audio_data), "utf-8")
        audio_format = os.path.splitext(file_path)[1][1:]
        return encoded_data, audio_format

if __name__ == "__main__":
    # 从环境变量获取参数
    APPID = os.environ.get("MY_APPID")
    TOKEN = os.environ.get("MY_ACCESS_TOKEN")
    SPK_ID = os.environ.get("VOLC_SPEAKER_ID")
    AUDIO_PATH = os.environ.get("VOLC_AUDIO_PATH")

    # 检查环境变量是否完整
    if not all([APPID, TOKEN, SPK_ID, AUDIO_PATH]):
        print("❌ 错误: 请先设置环境变量 VOLC_APPID, VOLC_TOKEN, VOLC_SPEAKER_ID 和 VOLC_AUDIO_PATH")
        print("设置方法示例: export VOLC_APPID='你的appid'")
        sys.exit(1)

    # 执行流程
    train(appid=APPID, token=TOKEN, audio_path=AUDIO_PATH, spk_id=SPK_ID)
    get_status(appid=APPID, token=TOKEN, spk_id=SPK_ID)
