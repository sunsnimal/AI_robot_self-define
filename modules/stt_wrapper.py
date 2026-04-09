# modules/stt_wrapper.py
import whisper
import os
import torch
import warnings

warnings.filterwarnings("ignore")

class STTManager:
    def __init__(self, model_size="small"):  # 升级到 small 识别率更高
        # 检查是否有 GPU 加速 (针对 Mac M1/M2 使用 mps)
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        print(f"--- 正在加载 Whisper {model_size} 模型 (运行设备: {self.device}) ---")
        
        # 加载模型
        self.model = whisper.load_model(model_size).to(self.device)
        print("--- STT 模型优化版已就绪 ---")

    def transcribe(self, audio_path):
        """
        高精度识别函数
        """
        if not os.path.exists(audio_path):
            return ""
        
        try:
            # 优化点：加入 initial_prompt 增加语境，强制中文，增加搜索深度
            # initial_prompt 包含了你可能说到的词汇，纠正同音字
            prompt = "这是一个数字生命伴侣对话。用户可能会说你好、喵、帮我、我想你了。语言风格轻松幽默。"
            
            result = self.model.transcribe(
                audio_path, 
                language="zh",          # 强制中文，防止识别成英文
                initial_prompt=prompt,  # 语境提示
                beam_size=5,            # 增加搜索宽度，结果更精确
                best_of=5,
                temperature=0,           # 降低随机性
                fp16=False              # Mac 上建议设为 False 防止精度问题
            )
            
            text = result["text"].strip()
            
            # 简单的后处理：过滤掉一些 Whisper 幻听出的奇怪字符
            text = text.replace(" ", "")
            return text
            
        except Exception as e:
            print(f"STT 识别出错: {e}")
            return ""
