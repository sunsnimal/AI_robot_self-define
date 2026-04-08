# tests/test_tts_module.py
import unittest
import os
import sys
from pathlib import Path

# 将项目根目录加入搜索路径，以便能导入 modules 文件夹
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

from modules.tts_wrapper import TTSManager

class TestTTSModule(unittest.TestCase):
    def setUp(self):
        # 实际使用时，建议从环境变量获取，这里为了演示直接填入你的 ID
        self.appid = "3882880679"
        self.token = "RVJ4P1-r-SLUfbo3FoTolXxPtO7KB7pg"
        self.manager = TTSManager(self.appid, self.token)
        
        # 定义测试用的音频存储目录
        self.test_output_dir = project_root / "data" / "voices"

    def test_full_process(self):
        """测试从调用模块到文件移动的完整流程"""
        test_text = "这是来自 modules.tts_wrapper 的模块化调用测试。"
        
        try:
            print("\n正在通过模块生成语音...")
            result_path = self.manager.generate_audio(
                text=test_text, 
                output_dir=self.test_output_dir
            )
            
            # 断言：文件必须存在
            self.assertTrue(result_path.exists())
            # 断言：文件必须在 data/voices 目录下
            self.assertEqual(result_path.parent, self.test_output_dir)
            
            print(f"✅ 模块调用测试成功！音频存放在: {result_path}")
            
        except Exception as e:
            self.fail(f"❌ 模块调用发生异常: {e}")

if __name__ == "__main__":
    unittest.main()
