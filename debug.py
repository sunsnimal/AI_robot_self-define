# debug.py
import os
import sys
import time

# 确保能导入 modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from modules.voice_manager import VoiceCloneManager

def run_diagnostics():
    cloner = VoiceCloneManager()

    # 1. 打印 Token 长度，排除没读到 .env 的低级错误
    appid = cloner.appid
    token = cloner.token
    print(f"🔍 [环境检查] APPID 长度: {len(str(appid)) if appid else 0}")
    print(f"🔍 [环境检查] TOKEN 长度: {len(str(token)) if token else 0}")
    
    if not appid or not token:
        print("❌ 错误：没读到 Token！")
        return

    test_file = "test.mp3"

    print("\n=========================================")
    # 2. 测试第一组：使用之前成功的 ID
    spk_id_1 = "S_zPSsJWdX1"
    print(f"🚀 [测试 1] 使用原本成功的 ID: {spk_id_1}")
    code1, res1 = cloner.train_voice(test_file, spk_id_1)
    print(f"📥 结果 (HTTP {code1}): {res1}")

    print("\n=========================================")
    # 3. 测试第二组：使用带下划线的时间戳 ID (前端模拟逻辑)
    spk_id_2 = f"SPK_{int(time.time())}"
    print(f"🚀 [测试 2] 使用前端时间戳 ID: {spk_id_2}")
    code2, res2 = cloner.train_voice(test_file, spk_id_2)
    print(f"📥 结果 (HTTP {code2}): {res2}")
    
    print("\n=========================================")
    # 4. 测试第三组：模仿成功 ID 的格式 (S_ 开头)
    spk_id_3 = f"S_voice{str(int(time.time()))[-4:]}" # 比如 S_voice1234
    print(f"🚀 [测试 3] 使用 S_ 开头的短 ID: {spk_id_3}")
    code3, res3 = cloner.train_voice(test_file, spk_id_3)
    print(f"📥 结果 (HTTP {code3}): {res3}")

if __name__ == "__main__":
    run_diagnostics()
