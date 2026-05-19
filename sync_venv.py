import subprocess
import shutil
import os
import sys

def sync_venv():
    source_venv = r'c:\users\lenovo\desktop\剥线机 临时\1\venv'
    target_venv = r'C:\Users\lenovo\Desktop\BXJLS\1\venv'

    print(f"源虚拟环境: {source_venv}")
    print(f"目标虚拟环境: {target_venv}")
    print("开始同步...")

    # 关键目录同步
    dirs_to_sync = [
        'Lib/site-packages',
        'Scripts',
        'include'
    ]

    for dir_path in dirs_to_sync:
        src_dir = os.path.join(source_venv, dir_path)
        tgt_dir = os.path.join(target_venv, dir_path)

        if os.path.exists(src_dir):
            print(f"同步 {dir_path}...")
            if os.path.exists(tgt_dir):
                shutil.rmtree(tgt_dir)
            shutil.copytree(src_dir, tgt_dir)

    # 复制关键文件
    files_to_copy = [
        'pyvenv.cfg',
        'Lib/orig-prefix.txt'
    ]

    for file_path in files_to_sync:
        src_file = os.path.join(source_venv, file_path)
        tgt_file = os.path.join(target_venv, file_path)

        if os.path.exists(src_file):
            print(f"复制 {file_path}...")
            shutil.copy2(src_file, tgt_file)

    print("同步完成！")

    # 验证
    print("\n验证安装的包...")
    subprocess.run([
        os.path.join(target_venv, 'Scripts', 'python.exe'),
        '-m', 'pip', 'list'
    ])

if __name__ == '__main__':
    sync_venv()
