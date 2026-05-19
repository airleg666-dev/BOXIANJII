# 剥线机控制程序 - 可移植版本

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
