import os
import sys
import time

# 路径导入
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

from modules.hardware import capture_image, capture_voice

def test_hardware_sequential():
    print("=== [硬件模块: 自动编号与防黑屏测试] ===")

    # 1. 连续拍两张照
    print("\n[任务 1: 连续拍照]")
    for i in range(2):
        print(f"正在拍摄第 {i+1} 张...")
        success, path = capture_image()
        if success:
            print(f"✅ 已保存: {path}")
        else:
            print(f"❌ 失败: {path}")
        time.sleep(1)

    # 2. 录一段音
    print("\n[任务 2: 录音测试]")
    success, path = capture_voice(sec=3)
    if success:
        print(f"✅ 录音已保存: {path}")

    print("\n" + "="*40)
    print("请去 data/pictures 和 data/voices 检查文件。")
    print("你应该能看到最新的 .jpg 文件已经不再是纯黑了。")
    print("="*40)

if __name__ == "__main__":
    test_hardware_sequential()
