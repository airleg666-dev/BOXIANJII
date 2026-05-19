import subprocess
import sys
import os

def build_exe():
    # 使用当前项目 venv 中的 PyInstaller
    pyinstaller_path = r'.\venv\Scripts\pyinstaller.exe'
    
    cmd = [
        pyinstaller_path,
        '--clean', '--noconfirm', '--windowed', '--onefile',
        '--name', 'cableProcessMachine',
        '--collect-all', 'PyQt5',
        '--collect-all', 'pyserial',
        '--collect-all', 'numpy',
        '--collect-all', 'cv2',
        '--add-data', 'ui;ui',
        '--add-data', 'resources;resources',
        '--add-data', 'config.json;.',
        '--add-data', 'par.csv;.',
        '--add-data', 'par_fixed.csv;.',
        '--add-data', 'MvImport;MvImport',
        '--add-data', 'database;database',
        '--hidden-import', 'serial',
        '--hidden-import', 'serial.tools.list_ports',
        '--hidden-import', 'crcmod',
        '--hidden-import', 'cv2',
        '--icon=icon.ico' if os.path.exists('icon.ico') else None,
        'cableProcessMachine.py'
    ]
    
    # 过滤掉 None 值
    cmd = [x for x in cmd if x is not None]
    
    print("=" * 60)
    print("开始打包 cableProcessMachine.exe")
    print("=" * 60)
    print("当前目录:", os.getcwd())
    print("PyInstaller 路径:", pyinstaller_path)
    print("\n执行命令:")
    print(' '.join(cmd))
    print("=" * 60)
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        print("\n✅ 打包成功！")
        print("\n📦 打包结果位于:", os.path.join(os.getcwd(), 'dist', 'cableProcessMachine.exe'))
        print("=" * 60)
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n❌ 打包失败：{e}")
        print("\n标准输出:", e.stdout)
        print("\n错误输出:", e.stderr)
        return False

if __name__ == '__main__':
    success = build_exe()
    sys.exit(0 if success else 1)
