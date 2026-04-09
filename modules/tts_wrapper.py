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
        self.module_dir = Path(__file__).resolve().parent
        self.call_dir = self.module_dir / "Call"
        self.script_path = self.call_dir / "examples" / "volcengine" / "bidirection.py"

    def generate_audio(self, text, voice_type="S_zPSsJWdX1", output_dir=None):
        """
        合成语音并返回合并后的文件路径
        """
        env = os.environ.copy()
        env["PYTHONPATH"] = str(self.call_dir)
        for var in ['http_proxy', 'https_proxy', 'all_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY']:
            env.pop(var, None)

        cmd = [
            sys.executable, str(self.script_path),
            "--appid", self.appid,
            "--access_token", self.token,
            "--voice_type", voice_type,
            "--text", text
        ]

        try:
            # 运行合成脚本
            subprocess.run(cmd, env=env, cwd=str(self.call_dir), check=True, capture_output=True, text=True)
            
            # --- 核心改进：合并多个分段音频 ---
            combined_data = bytearray()
            part_index = 0
            
            # 循环查找 session_0, session_1... 直到找不到了为止
            while True:
                part_file = self.call_dir / f"{voice_type}_session_{part_index}.mp3"
                if part_file.exists():
                    with open(part_file, "rb") as f:
                        combined_data.extend(f.read()) # 将二进制数据拼接起来
                    os.remove(part_file) # 读取完后立即删除分段文件，保持目录整洁
                    part_index += 1
                else:
                    break
            
            if len(combined_data) == 0:
                raise FileNotFoundError("未能生成任何音频数据")

            # 确定保存路径
            import time
            final_name = f"{voice_type}_{int(time.time())}.mp3"
            
            if output_dir:
                target_folder = Path(output_dir)
                target_folder.mkdir(parents=True, exist_ok=True)
                final_path = target_folder / final_name
            else:
                final_path = self.call_dir / final_name

            # 写入合并后的完整文件
            with open(final_path, "wb") as f:
                f.write(combined_data)
                
            return final_path

        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"TTS 子进程调用失败: {e.stderr}")
