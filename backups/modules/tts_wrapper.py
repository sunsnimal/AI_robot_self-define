# modules/tts_wrapper.py
import os
import subprocess
import sys
import shutil
from pathlib import Path

class TTSManager:
    def __init__(self, appid, token):
        self.appid = appid
        self.token = token
        
        # 定位到 modules/Call 目录 (根据你的目录结构)
        # __file__ 是当前文件 (tts_wrapper.py) 的路径
        self.module_dir = Path(__file__).resolve().parent
        self.call_dir = self.module_dir / "Call"
        self.script_path = self.call_dir / "examples" / "volcengine" / "bidirection.py"

    def generate_audio(self, text, voice_type="S_zPSsJWdX1", output_dir=None):
        """
        合成语音并返回生成的文件路径
        :param text: 合成文本
        :param voice_type: 音色型号
        :param output_dir: 音频存储的目标目录
        :return: 最终音频文件的完整路径
        """
        # 1. 准备环境变量 (设置 PYTHONPATH 并屏蔽代理)
        env = os.environ.copy()
        env["PYTHONPATH"] = str(self.call_dir)
        for var in ['http_proxy', 'https_proxy', 'all_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY']:
            env.pop(var, None)

        # 2. 构造子进程命令
        cmd = [
            sys.executable, str(self.script_path),
            "--appid", self.appid,
            "--access_token", self.token,
            "--voice_type", voice_type,
            "--text", text
        ]

        # 3. 执行合成 (在 Call 目录下运行，确保生成的文件在 Call 根目录)
        try:
            subprocess.run(cmd, env=env, cwd=str(self.call_dir), check=True, capture_output=True, text=True)
            
            # 原始生成的文件名 (bidirection.py 的默认命名逻辑)
            source_file = self.call_dir / f"{voice_type}_session_0.mp3"
            
            if not source_file.exists():
                raise FileNotFoundError(f"未能找到生成的原始音频文件: {source_file}")

            # 4. 如果指定了输出目录，则移动文件
            if output_dir:
                target_folder = Path(output_dir)
                target_folder.mkdir(parents=True, exist_ok=True)
                
                # 生成一个新的唯一文件名
                import time
                final_name = f"{voice_type}_{int(time.time())}.mp3"
                final_path = target_folder / final_name
                
                shutil.move(str(source_file), str(final_path))
                return final_path
            
            return source_file

        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"TTS 子进程调用失败: {e.stderr}")
