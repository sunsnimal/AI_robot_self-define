import cv2
import pyaudio
import wave
import os
import time
import re # 导入正则，用于提取文件名中的数字

# 获取项目根目录
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)

class HardwareManager:
    def __init__(self):
        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000

    def _get_next_path(self, folder_name, prefix, extension):
        """
        核心改进：自动获取下一个可用的编号路径
        例如：data/pictures/ 下已经有 1.jpg, 2.jpg，则返回 data/pictures/3.jpg
        """
        target_dir = os.path.join(PROJECT_ROOT, "data", folder_name)
        os.makedirs(target_dir, exist_ok=True)

        max_num = 0
        # 遍历文件夹寻找最大数字
        for filename in os.listdir(target_dir):
            # 匹配 以数字开头并以指定后缀结尾的文件
            match = re.search(rf"^(\d+)\{extension}$", filename)
            if match:
                num = int(match.group(1))
                if num > max_num:
                    max_num = num
        
        next_id = max_num + 1
        new_filename = f"{next_id}{extension}"
        return os.path.join(target_dir, new_filename)

    def take_photo(self):
        """
        改进版拍照：解决黑屏问题并自动编号
        """
        save_path = self._get_next_path("pictures", "", ".jpg")
        cap = cv2.VideoCapture(1)
        
        if not cap.isOpened():
            return False, "无法打开摄像头"

        # --- 解决黑屏的关键：多帧缓冲 ---
        # 循环读取 20 帧左右，让摄像头完成自动曝光调整
        for _ in range(20):
            cap.read()
            time.sleep(0.05) # 稍微给点间隙

        ret, frame = cap.read()
        
        if ret:
            cv2.imwrite(save_path, frame)
            cap.release()
            return True, save_path
        else:
            cap.release()
            return False, "无法捕获图像"

    def record_audio(self, duration=5, is_training=False):
        """
        改进版录音：自动编号
        """
        folder = "training_voice" if is_training else "voices"
        save_path = self._get_next_path(folder, "", ".wav")

        p = pyaudio.PyAudio()
        try:
            stream = p.open(format=self.FORMAT,
                            channels=self.CHANNELS,
                            rate=self.RATE,
                            input=True,
                            frames_per_buffer=self.CHUNK)

            print(f"🎤 录音开始 ({duration}秒)...")
            frames = []

            for i in range(0, int(self.RATE / self.CHUNK * duration)):
                data = stream.read(self.CHUNK)
                frames.append(data)

            print("✅ 录音完成")
            stream.stop_stream()
            stream.close()
            p.terminate()

            with wave.open(save_path, 'wb') as wf:
                wf.setnchannels(self.CHANNELS)
                wf.setsampwidth(p.get_sample_size(self.FORMAT))
                wf.setframerate(self.RATE)
                wf.writeframes(b''.join(frames))

            return True, save_path
        except Exception as e:
            return False, str(e)

# 统一外部调用接口
def capture_image():
    return HardwareManager().take_photo()

def capture_voice(sec=5, train=False):
    return HardwareManager().record_audio(sec, train)
