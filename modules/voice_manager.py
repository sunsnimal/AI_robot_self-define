# modules/voice_manager.py
import base64
import os
import requests  # 修复了你原本代码里的 request 拼写错误
from dotenv import load_dotenv

class VoiceCloneManager:
    def __init__(self, appid=None, token=None):
        """初始化声音克隆管理器"""
        # 1. 动态获取目录路径
        self.current_dir = os.path.dirname(os.path.abspath(__file__))
        self.project_root = os.path.dirname(self.current_dir)
        self.training_voice_dir = os.path.join(self.project_root, "data", "training_voice")
        
        # 确保数据目录存在
        os.makedirs(self.training_voice_dir, exist_ok=True)
        
        # 2. 尝试加载 .env 环境变量
        env_path = os.path.join(self.project_root, ".env")
        if os.path.exists(env_path):
            load_dotenv(env_path)

        # 3. 鉴权信息配置
        self.appid = appid or os.getenv("MY_APPID")
        self.token = token or os.getenv("MY_ACCESS_TOKEN")
        self.host = "https://openspeech.bytedance.com"
        
        if not self.appid or not self.token:
            print("⚠️ 警告: 未找到 MY_APPID 或 MY_ACCESS_TOKEN，声音克隆功能将受限。")

    def _encode_audio_file(self, file_path):
        """内部方法：读取音频并转为 Base64"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"找不到音频文件: {file_path}")
            
        with open(file_path, 'rb') as audio_file:
            audio_data = audio_file.read()
            encoded_data = str(base64.b64encode(audio_data), "utf-8")
            # 获取后缀名如 'wav'
            audio_format = os.path.splitext(file_path)[1][1:].lower() 
            return encoded_data, audio_format

    def train_voice(self, audio_filename, spk_id):
        """
        提交声音训练请求
        :param audio_filename: 存放在 data/training_voice/ 目录下的文件名 (如 'test.mp3')
        :param spk_id: 为这个声音指定的唯一 Speaker ID
        :return: (status_code, json_response)
        """
        if not self.appid or not self.token:
            return 401, {"message": "未配置火山引擎 API 鉴权信息。"}
            
        url = f"{self.host}/api/v1/mega_tts/audio/upload"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer;{self.token}",
            "Resource-Id": "volc.megatts.voiceclone",
        }
        
        audio_path = os.path.join(self.training_voice_dir, audio_filename)
        
        try:
            encoded_data, audio_format = self._encode_audio_file(audio_path)
        except Exception as e:
            # 捕获文件找不到等错误，安全返回给 UI
            return 404, {"message": str(e)}
            
        audios = [{"audio_bytes": encoded_data, "audio_format": audio_format}]
        
        data = {
            "appid": self.appid, 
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
            return 500, {"message": f"网络请求失败: {str(e)}"}

    def check_status(self, spk_id):
        """
        查询训练状态
        :param spk_id: 声音对应的 Speaker ID
        :return: 包含状态信息的字典
        """
        if not self.appid or not self.token:
            return {"error": "未配置火山引擎 API 鉴权信息。"}
            
        url = f"{self.host}/api/v1/mega_tts/status"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer;{self.token}",
            "Resource-Id": "volc.megatts.voiceclone",
        }
        body = {"appid": self.appid, "speaker_id": spk_id}
        
        try:
            response = requests.post(url, headers=headers, json=body, timeout=10)
            return response.json()
        except Exception as e:
            return {"error": f"查询状态失败: {str(e)}"}

# --- 模块自测逻辑 ---
if __name__ == "__main__":
    cloner = VoiceCloneManager()
    
    # 模拟测试 (请确保目录下有 test.mp3)
    TEST_AUDIO = "test.mp3" 
    TEST_SPK_ID = "S_zPSsJWdX1"

    print("=== 开始测试声音训练 ===")
    code, res = cloner.train_voice(TEST_AUDIO, TEST_SPK_ID)
    print(f"训练提交结果 (HTTP {code}):\n{res}")
    
    print("\n=== 查询训练状态 ===")
    status = cloner.check_status(TEST_SPK_ID)
    print(f"当前状态:\n{status}")
