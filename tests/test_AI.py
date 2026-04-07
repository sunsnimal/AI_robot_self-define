# tests/test_AI.py
import os
import sys
from dotenv import load_dotenv

# 让 Python 找到 modules 文件夹
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.AI import analyze_image

load_dotenv()

# 随便拿一张你 data/pictures 里的图试试
res = analyze_image("4.jpg", "这个人看上去什么心情")
print(res)
