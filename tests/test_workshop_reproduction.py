# tests/test_workshop_reproduction.py
import os
import sys
import time

# 确保能导入 modules 文件夹
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.voice_manager import VoiceCloneManager

class MockAppRoot:
    def __init__(self):
        # 模拟主应用里的全局挂载
        self.voice_mgr = VoiceCloneManager()

def simulate_workshop_logic(app_root, robot_name, audio_filename, spk_id):
    """这段代码完全复刻了 ui/pages/workshop_page.py 中的 run_logic"""
    print(f"\n=== 🚀 [模拟工坊] 开始为 [{robot_name}] 训练声音 ===")
    print(f"📄 绑定声音 ID: {spk_id}")
    print(f"🎵 准备上传音频: {audio_filename}")
    
    # ---------------- 1. 模拟点击提交 ----------------
    print("\n📡 正在向火山服务器提交请求...")
    code, res = app_root.voice_mgr.train_voice(audio_filename, spk_id)
    
    if code != 200:
        print(f"❌ 提交失败 (HTTP {code})")
        print(f"🔍 错误详情:\n{res}")
        return

    print("✅ 训练请求提交成功！开始轮询状态...")

    # ---------------- 2. 模拟轮询状态 ----------------
    max_retries = 12 # 设定最大轮询次数（约1分钟）
    count = 0
    
    while count < max_retries:
        count += 1
        print(f"\n⏳ 第 {count} 次查询服务器状态...")
        time.sleep(5) # 休息5秒
        
        status = app_root.voice_mgr.check_status(spk_id)
        
        data = status.get("data", {})
        state = data.get("status")
        
        # 调试：打印服务器原话，方便我们观察状态变化
        msg = data.get("message", "无返回信息")
        print(f"   [API 返回]: status_code={state}, msg='{msg}'")

        if state == 1:
            print(f"🎉 训练成功！")
            print(f"💾 [模拟写入数据库]: INSERT INTO Robots... VALUES ('{robot_name}', '{spk_id}')")
            break
        elif state == 2:
            print("❌ 训练失败，服务器判定音频质量不合格或格式错误。")
            break
        else:
            print("   (仍在练制中...)")

    if count >= max_retries:
        print("\n⚠️ 模拟超时退出。服务器可能还在处理中，请稍后去火山控制台查看。")

if __name__ == "__main__":
    # 1. 实例化假的 App 控制器
    mock_app = MockAppRoot()
    
    # 2. 准备数据
    # 请确认你 data/training_voice/ 下有 test.mp3
    TEST_AUDIO = "test.mp3" 
    
    # ⚠️ 关键点：填入你截图中“未上传数据”的那个合法 ID
    # 请不要修改这个 ID，除非你在控制台又新建了空位
    TEST_LEGAL_ID = "S_7NUyJWdX1"  
    
    ROBOT_NAME = "复刻羊"

    # 3. 运行逻辑
    if not mock_app.voice_mgr.appid:
        print("❌ 致命错误：请检查你的 .env 文件配置")
    else:
        simulate_workshop_logic(mock_app, ROBOT_NAME, TEST_AUDIO, TEST_LEGAL_ID)
