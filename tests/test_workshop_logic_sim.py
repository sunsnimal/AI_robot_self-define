# tests/test_workshop_logic_sim.py
import os
import sys
import time

# 1. 确保能找到 modules 文件夹
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.voice_manager import VoiceCloneManager

# 2. 模拟 UI 中的 AppRoot (AICompanionApp)
class MockAppRoot:
    def __init__(self):
        # 模拟 app_controller.py 里的初始化
        self.voice_mgr = VoiceCloneManager()
        self.current_user_id = 1
        print("✅ [模拟App] 后端模块初始化完成")

# 3. 模拟 WorkshopPage 里的 run_logic 函数逻辑
def simulate_workshop_logic(app_root, robot_name, audio_filename):
    print(f"\n🚀 [模拟页面] 开始执行创建逻辑: {robot_name}")
    
    # 生成 SPK_ID (完全参考 workshop_page.py)
    spk_id = f"SPK_{int(time.time())}"
    
    # --- 模拟 workshop_page.py 中的第 1 步调用 ---
    print(f"📡 [调用 voice_manager] 正在提交训练请求...")
    code, res = app_root.voice_mgr.train_voice(audio_filename, spk_id)
    print(f"📥 返回结果 (HTTP {code}): {res}")

    if code != 200:
        print("❌ 提交失败，测试终止。")
        return

    # --- 模拟 workshop_page.py 中的第 2 步：轮询状态 ---
    print("\n📡 [调用 voice_manager] 开始轮询状态...")
    max_retries = 5 # 测试时我们只查5次，防止死循环
    count = 0
    
    while count < max_retries:
        count += 1
        print(f"第 {count} 次查询状态...")
        
        # 完全参考 workshop_page.py 的调用方式
        status = app_root.voice_mgr.check_status(spk_id)
        print(f"📊 状态返回: {status}")

        data = status.get("data", {})
        state = data.get("status")

        if state == 1:
            print("🎉 [模拟页面] 训练成功！")
            print(f"💾 [模拟逻辑] 准备将 {robot_name} 和 {spk_id} 存入数据库...")
            break
        else:
            print("⏳ 还在练制中，5秒后重试...")
            time.sleep(5)

    print("\n✅ 模拟测试结束。")

if __name__ == "__main__":
    # 执行测试
    mock_app = MockAppRoot()
    
    # 传入你在 data/training_voice/ 下存在的测试文件名
    simulate_workshop_logic(mock_app, "测试羊", "test.mp3")
