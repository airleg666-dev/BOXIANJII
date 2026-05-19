import subprocess
import sys
import os

def build_exe():
    cmd = [
        r'.venv\Scripts\pyinstaller.exe',
        '--clean', '--noconfirm', '--windowed',
        '--name', 'cableProcessMachine',
        '--collect-all', 'PyQt5',
        '--add-data', 'ui;ui',
        '--add-data', 'resources;resources',
        '--add-data', 'msyh.ttf;.',
        '--add-data', 'config.json;.',
        '--add-data', 'par.csv;.',
        '--add-data', 'MvImport;MvImport',
        '--hidden-import', 'serial',
        '--hidden-import', 'serial.tools.list_ports',
        'cableProcessMachine.py'
    ]
    
    print("开始打包...")
    print("执行命令:", ' '.join(cmd))
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("打包成功！")
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"打包失败: {e}")
        print("错误输出:", e.stderr)
        return False

if __name__ == '__main__':
    build_exe()
