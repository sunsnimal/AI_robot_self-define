import os
import subprocess
import sys
from pathlib import Path

def test_tts_call():
    # 1. 自动定位路径
    # 假设你在项目根目录 (AI_Companion_Project) 运行此测试
    current_file = Path(__file__).resolve()
    project_root = current_file.parent.parent
    
    # 目标目录和脚本路径 (根据你最新的 tree 结构，目录名为 Call)
    call_dir = project_root / "modules" / "Call"
    script_path = call_dir / "examples" / "volcengine" / "bidirection.py"
    
    # 2. 准备环境变量
    env = os.environ.copy()
    
    # 【核心修复1】：设置 PYTHONPATH 让子进程能找到 protocols 文件夹
    # 因为 protocols 就在 Call 目录下
    env["PYTHONPATH"] = str(call_dir)
    
    # 【核心修复2】：屏蔽 Mac 代理变量，防止 WebSocket 报 SOCKS 错误
    proxy_vars = [
        'http_proxy', 'https_proxy', 'all_proxy', 
        'HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY'
    ]
    for var in proxy_vars:
        env.pop(var, None)

    # 3. 配置参数
    appid = "3882880679"
    token = "RVJ4P1-r-SLUfbo3FoTolXxPtO7KB7pg"
    voice_type = "S_zPSsJWdX1"
    text = "我爱你有种左灯右行的冲突，却又像风琢磨不住"
    
    # 4. 构造命令
    cmd = [
        sys.executable, # 使用当前虚拟环境的 python 解释器
        str(script_path),
        "--appid", appid,
        "--access_token", token,
        "--voice_type", voice_type,
        "--text", text
    ]

    print(f"--- 正在启动 TTS 子进程 ---")
    print(f"脚本路径: {script_path}")
    
    # 5. 执行子进程
    # 注意：cwd 设置为 call_dir，这样生成的 mp3 会落在 Call 目录下
    try:
        result = subprocess.run(
            cmd, 
            env=env, 
            cwd=str(call_dir), 
            capture_output=True, 
            text=True,
            check=True
        )
        print("子进程输出:\n", result.stdout)
        
        # 6. 验证结果
        expected_audio = call_dir / f"{voice_type}_session_0.mp3"
        if expected_audio.exists():
            print(f"✅ 测试成功！音频已生成: {expected_audio}")
            print(f"文件大小: {expected_audio.stat().st_size} 字节")
        else:
            print(f"❌ 错误：脚本运行完成，但未在目标位置找到音频文件。")

    except subprocess.CalledProcessError as e:
        print(f"❌ 子进程运行失败！错误代码: {e.returncode}")
        print(f"错误详情:\n{e.stderr}")

if __name__ == "__main__":
    test_tts_call()
