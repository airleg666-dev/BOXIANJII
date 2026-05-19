import os
import shutil
import subprocess
import sys

def main():
    # 源目录和目标目录
    source_dir = r"c:\Users\lenovo\Desktop\BXJ LS\1"
    temp_dir = r"C:\cable_project"
    
    print(f"步骤1: 正在将项目复制到 {temp_dir}...")
    
    # 清理并创建临时目录
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)
    
    # 复制项目文件
    for item in os.listdir(source_dir):
        s = os.path.join(source_dir, item)
        d = os.path.join(temp_dir, item)
        if os.path.isdir(s):
            if item not in [".idea", "notebooks", "tests", "__pycache__"]:
                shutil.copytree(s, d)
        else:
            if not item.endswith((".rar", ".log", ".ps1")):
                shutil.copy2(s, d)
    
    print("✓ 项目复制完成！")
    print(f"✓ 临时目录: {temp_dir}")
    
    # 切换到临时目录
    os.chdir(temp_dir)
    
    print("\n步骤2: 开始打包...")
    print("请稍候，这可能需要几分钟...")
    
    # 直接执行打包命令，不捕获输出
    pyinstaller_path = os.path.join(temp_dir, ".venv", "Scripts", "pyinstaller.exe")
    
    cmd = f'"{pyinstaller_path}" --clean --noconfirm --windowed --name cableProcessMachine --collect-all PyQt5 --add-data "ui;ui" --add-data "resources;resources" --add-data "config.json;." --add-data "par.csv;." --add-data "MvImport;MvImport" --add-data "database;database" --hidden-import serial --hidden-import serial.tools.list_ports cableProcessMachine.py'
    
    # 使用os.system执行
    result = os.system(cmd)
    
    if result == 0:
        print("\n✓ 打包成功！")
        
        # 复制打包结果回原目录
        dist_source = os.path.join(temp_dir, "dist")
        dist_target = os.path.join(source_dir, "dist")
        
        print(f"\n步骤3: 正在将打包结果复制回原目录...")
        
        if os.path.exists(dist_target):
            shutil.rmtree(dist_target)
        shutil.copytree(dist_source, dist_target)
        
        print(f"✓ 打包结果已复制到: {dist_target}")
        
        print("\n========================================")
        print("✓ 所有步骤完成！")
        print(f"✓ 可执行文件位置: {dist_target}\\cableProcessMachine.exe")
        print("========================================")
    else:
        print(f"\n✗ 打包失败！错误码: {result}")
        print(f"请检查 {temp_dir} 目录下的日志")

if __name__ == "__main__":
    main()
