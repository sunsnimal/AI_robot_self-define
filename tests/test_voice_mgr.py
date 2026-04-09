# tests/test_voice_mgr.py
import os
import sys

# 将项目根目录加入路径，确保能导入 modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.voice_manager import VoiceCloneManager

def test_cloner():
    print("=== 🛠️ 声音克隆模块测试开始 ===")
    
    # 1. 实例化
    cloner = VoiceCloneManager()
    
    # 2. 检查配置
    if not cloner.appid or not cloner.token:
        print("❌ 错误: 未能在 .env 中找到 MY_APPID 或 MY_ACCESS_TOKEN")
        return
    else:
        print(f"✅ 配置已加载: APPID={cloner.appid}")

    # 3. 检查测试文件
    test_file = "test.mp3"  # 确保此文件在 data/training_voice/ 下
    audio_path = os.path.join(cloner.training_voice_dir, test_file)
    if not os.path.exists(audio_path):
        print(f"❌ 错误: 找不到测试音频 {audio_path}")
        print("   请放一个音频文件到该目录并重命名为 test.mp3")
        return
    else:
        print(f"✅ 找到测试文件: {test_file}")

    # 4. 测试提交训练
    spk_id = "test_speaker_001"
    print(f"\n📡 正在向服务器提交训练请求 (Speaker ID: {spk_id})...")
    
    code, result = cloner.train_voice(test_file, spk_id)
    
    if code == 200:
        print("✅ 请求提交成功 (HTTP 200)!")
        print("📝 服务器返回详情:", result)
        
        # 5. 测试状态查询
        print("\n📡 正在查询训练状态...")
        status = cloner.check_status(spk_id)
        print("📊 当前状态返回:", status)
    else:
        print(f"❌ 请求失败 (HTTP {code})")
        print(f"🔍 错误信息: {result}")

if __name__ == "__main__":
    test_cloner()
