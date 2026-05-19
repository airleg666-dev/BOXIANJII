import os
import shutil
import sys

# 创建临时英文路径
temp_dir = r"C:\temp_cable_project"
if not os.path.exists(temp_dir):
    os.makedirs(temp_dir)

# 复制项目到临时目录
source_dir = r"c:\Users\lenovo\Desktop\剥线机 临时\1"
print(f"正在复制项目到: {temp_dir}")

# 复制所有文件和文件夹
for item in os.listdir(source_dir):
    s = os.path.join(source_dir, item)
    d = os.path.join(temp_dir, item)
    if os.path.isdir(s):
        if not os.path.exists(d):
            shutil.copytree(s, d)
    else:
        shutil.copy2(s, d)

print("项目复制完成!")
print(f"临时路径: {temp_dir}")

# 切换到临时目录并执行打包
os.chdir(temp_dir)

print("\n开始打包...")
import subprocess
subprocess.run([
    r".venv\Scripts\pyinstaller.exe",
    "--clean", "--noconfirm", "--windowed",
    "--name", "cableProcessMachine",
    "--collect-all", "PyQt5",
    "--add-data", "ui;ui",
    "--add-data", "resources;resources",
    "--add-data", "config.json;.",
    "--add-data", "par.csv;.",
    "--add-data", "MvImport;MvImport",
    "--add-data", "database;database",
    "--hidden-import", "serial",
    "--hidden-import", "serial.tools.list_ports",
    "cableProcessMachine.py"
], check=True)

print("\n打包完成!")
print(f"可执行文件位置: {temp_dir}\\dist\\cableProcessMachine.exe")

# 复制回原目录
dist_source = os.path.join(temp_dir, "dist")
dist_target = os.path.join(source_dir, "dist")
if os.path.exists(dist_target):
    shutil.rmtree(dist_target)
shutil.copytree(dist_source, dist_target)

print(f"\n已将打包结果复制回原目录: {dist_target}")

# 清理临时目录
shutil.rmtree(temp_dir)
print("\n临时目录已清理!")