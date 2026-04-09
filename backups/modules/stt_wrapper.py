# modules/stt_wrapper.py
import whisper
import os
import warnings

# 屏蔽一些繁琐的警告
warnings.filterwarnings("ignore")

class STTManager:
    def __init__(self, model_size="base"):
        """
        初始化识别模型
        :param model_size: tiny, base, small, medium, large
        """
        print(f"--- 正在加载 Whisper {model_size} 模型 (首次加载可能稍慢) ---")
        # 如果你有 M1/M2 Mac，它会自动优化
        self.model = whisper.load_model(model_size)
        print("--- STT 模型加载完成 ---")

    def transcribe(self, audio_path):
        """
        识别音频文件中的文字
        """
        if not os.path.exists(audio_path):
            return "错误：未找到录音文件"
        
        try:
            # 执行识别，指定语言为中文
            result = self.model.transcribe(audio_path, language="zh")
            return result["text"].strip()
        except Exception as e:
            return f"识别失败: {str(e)}"
