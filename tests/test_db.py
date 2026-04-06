import os
import sys
import sqlite3

# 处理导入路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.append(project_root)

from modules.database import DBManager

def test_db_storage():
    # 定义测试数据库路径
    test_db_file = os.path.join(project_root, "data", "db", "test_temp.db")
    
    # 清理旧文件
    if os.path.exists(test_db_file):
        os.remove(test_db_file)

    print(f"--- [测试: 数据库存储位置] ---")
    db = DBManager(test_db_file)

    # 1. 验证文件物理位置是否正确
    if os.path.exists(test_db_file):
        print(f"✅ 成功：数据库文件已在目标目录生成: {test_db_file}")
    else:
        print(f"❌ 失败：数据库文件未生成。")

    # 2. 验证基本读写
    db.register_user("tester", "test_pass")
    user = db.login_user("tester", "test_pass")
    if user and user[1] == "tester":
        print("✅ 成功：数据库读写正常。")
    
    print("\n测试完成。")

if __name__ == "__main__":
    test_db_storage()
