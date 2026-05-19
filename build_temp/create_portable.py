import os
import shutil
import sys

def create_portable():
    """创建可移植的Python程序包"""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, "portable")

    print(f"开始创建可移植版本...")
    print(f"源目录: {base_dir}")
    print(f"输出目录: {output_dir}")

    # 创建输出目录
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)

    # 需要复制的文件和目录
    files_to_copy = [
        "cableProcessMachine.py",
        "cableProcessMachineModules.py",
        "motorBase.py",
        "loggerBase.py",
        "config.json",
        "par.csv",
        "msyh.ttf",
        "requirements.txt",
    ]

    dirs_to_copy = [
        "ui",
        "resources",
        "MvImport",
        "database",
    ]

    # 复制文件
    print("\n复制文件...")
    for file in files_to_copy:
        src = os.path.join(base_dir, file)
        dst = os.path.join(output_dir, file)
        if os.path.exists(src):
            print(f"  复制: {file}")
            shutil.copy2(src, dst)

    # 复制目录
    print("\n复制目录...")
    for dir_name in dirs_to_copy:
        src = os.path.join(base_dir, dir_name)
        dst = os.path.join(output_dir, dir_name)
        if os.path.exists(src):
            print(f"  复制目录: {dir_name}")
            shutil.copytree(src, dst)

    # 创建启动脚本
    print("\n创建启动脚本...")

    # Windows批处理文件
    bat_content = """@echo off
echo 启动剥线机控制程序...
cd /d "%~dp0"
python cableProcessMachine.py
pause
"""
    with open(os.path.join(output_dir, "启动程序.bat"), "w", encoding="gbk") as f:
        f.write(bat_content)

    # 创建说明文档
    readme_content = """# 剥线机控制程序 - 可移植版本

## 使用说明

### 方法1：使用Python环境运行（推荐）

1. 确保已安装Python 3.10或更高版本
2. 在此目录下打开命令行/PowerShell
3. 安装依赖：`pip install -r requirements.txt`
4. 运行程序：`python cableProcessMachine.py`
   或双击 `启动程序.bat`

### 方法2：打包为EXE

如果需要独立的EXE文件，可以使用PyInstaller：

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name cableProcessMachine --add-data "ui;ui" --add-data "resources;resources" --add-data "msyh.ttf;." --add-data "config.json;." --add-data "par.csv;." --add-data "MvImport;MvImport" cableProcessMachine.py
```

注意：由于路径中包含中文字符，打包时可能会遇到问题。建议将整个文件夹复制到不含中文的路径下再进行打包。

## 文件说明

- `cableProcessMachine.py`: 主程序
- `ui/`: 用户界面文件
- `resources/`: 资源文件
- `config.json`: 配置文件
- `par.csv`: 参数文件
- `database/`: 数据库文件

## 注意事项

- 首次运行需要安装Python依赖
- 确保计算机已连接必要的串口设备
"""
    with open(os.path.join(output_dir, "README.txt"), "w", encoding="utf-8") as f:
        f.write(readme_content)

    print(f"\n可移植版本创建成功！")
    print(f"输出位置: {output_dir}")
    print(f"\n使用方法:")
    print(f"1. 将 {output_dir} 文件夹复制到目标计算机")
    print(f"2. 安装Python依赖: pip install -r requirements.txt")
    print(f"3. 运行: python cableProcessMachine.py")
    print(f"   或双击: 启动程序.bat")

if __name__ == "__main__":
    create_portable()
