# 电缆处理机控制软件 — 修改指南

> 基于 2026-05-19 代码审查生成，按优先级排列，每项含具体位置和修改方案。

---

## P0-1: auto_process 移至后台线程

**文件:** `cableProcessMachine.py`
**原因:** 当前 `auto_process()` 在主线程（GUI线程）中同步执行，加工期间界面冻结，紧急停止按钮不可用。

### 修改步骤

**1. 在 `MainWindowV2.__init__` 末尾添加线程锁和状态标志：**

找到 `__init__` 方法末尾（约 387 行附近），在 `self.connect_all()` 之后添加：

```python
self._auto_process_lock = threading.Lock()
self._auto_process_running = False
```

**2. 修改 `auto_process` 方法签名，拆分为入口+执行体：**

将现有的 `auto_process` 重命名为 `_auto_process_worker`，新建入口方法：

```python
def auto_process(self):
    if self._auto_process_running:
        return
    self._auto_process_running = True
    self.pushButton_auto_process.setEnabled(False)
    self.pushButton_auto_process.setText("加工中...")
    t = threading.Thread(target=self._auto_process_worker, daemon=True)
    t.start()

def _auto_process_worker(self):
    try:
        # === 以下是原 auto_process 的方法体（从 wire_type = ... 开始） ===
        wire_type = self.comboBox_wire_type.currentText()
        # ... 保持原有逻辑不变 ...
    finally:
        self._auto_process_running = False
        self.pushButton_auto_process.setEnabled(True)
        self.pushButton_auto_process.setText("自动加工")
```

**3. 添加紧急停止按钮逻辑（可选增强）：**

给 STOP 相关按钮绑定 `_emergency_stop` 方法，设置一个 `threading.Event` 标志，在加工循环关键点检查该标志。

**4. 恢复 `acq_angle_timer`：**

在 `_auto_process_worker` 开始处 `.stop()`，`finally` 中 `.start()`。

---

## P0-2: 串口异常防御性检查

**文件:** `motorBase.py`
**原因:** `SerialPortManager.get_instance` 失败时存入 `None`，后续 `send_command` 调用 `self.serial_port.write()` 会直接崩溃。

### 修改步骤

**1. `SerialPortManager.get_instance`（第 19-31 行）— 打开失败不存 None，改为抛异常或重试：**

```python
@classmethod
def get_instance(cls, port_name, baudrate=19200):
    with cls._class_lock:
        if port_name not in cls._instances:
            try:
                timeout = 0.03 if baudrate <= 19200 else 0.01
                ser = serial.Serial(port_name, baudrate=baudrate, timeout=timeout)
                cls._instances[port_name] = ser
                cls._locks[port_name] = Lock()
            except Exception as e:
                logging.error(f"Failed to open serial port {port_name}: {e}")
                raise  # 直接抛出，让上层决定如何处理
        return cls._instances[port_name], cls._locks[port_name]
```

**2. `Modbus485.__init__`（第 51-59 行）— 去掉 None 存储逻辑：**

```python
def __init__(self, port='COM3', addr=0x01, baudrate=19200):
    self.port = port
    self.addr = addr
    self._crc_module = crcmod.predefined.mkPredefinedCrcFun('modbus')
    self._logger = logging.getLogger(f'485 Module {port}:{addr}')
    try:
        self.serial_port, self._lock = SerialPortManager.get_instance(port, baudrate)
    except Exception:
        self.serial_port = None
        self._lock = None
        self._logger.error(f'Serial Port {port} is not available')
```

**3. `send_command`（第 61-74 行）— 添加空值守卫：**

```python
def send_command(self, command: bytes, recv=True, special_addr=None) -> bytes:
    if self.serial_port is None or self._lock is None:
        self._logger.warning('Serial Port is not available')
        return bytes([])
    if not self.serial_port.is_open:
        self._logger.warning('Serial Port is not opened')
        return bytes([])
    # ... 原有逻辑不变 ...
```

---

## P1-1: 清理 cableProcessMachine.py 注释代码

**文件:** `cableProcessMachine.py`
**原因:** 约 800 行被注释的旧代码增加维护负担，Git 历史已保留。

### 删除清单

| 行号范围 | 内容 | 行数 |
|----------|------|------|
| 400-464 | 旧版 `load_wire_types_from_csv` | ~65 |
| 1271-1279 | `fastenModule` 连接注释 | ~9 |
| 1291-1295 | `verticalCutModule` 多余注释 | ~5 |
| 1299-1300 | `connect_all` 旧注释 | ~2 |
| 1309-1314 | `set_motor` 旧传送注释 | ~6 |
| 1362-1411 | `FastenModule` 设置代码块 | ~50 |
| 1417-1426 | 纵切模块旧注释 | ~10 |
| 1446-1447 | 纵切停止旧注释 | ~2 |
| 1585-1641 | 旧版 `auto_process` | ~57 |
| 1738-1947 | `auto_process_core_7` + `core_24` 全部 | ~210 |
| 1980-1981 | `acq_info` 旧注释 | ~2 |

**同时清理：**
- 行 282: `# build cmd : pyinstaller.exe -w -F .\cableProcessMachine.py`
- 行 284: `# 5个伺服， 14个步进， 19个485接口`

---

## P1-2: 清理 cableProcessMachineModules.py 注释代码

**文件:** `cableProcessMachineModules.py`
**原因:** 约 200 行注释代码。

### 删除清单

| 行号范围 | 内容 | 行数 |
|----------|------|------|
| 126-258 | 旧版 `TransmitModule.move`（调试日志版） | ~133 |
| 369-483 | `FastenModule` 整类 | ~115 |
| 557-645 | 旧版 `VerticalCutModule` | ~89 |

**注意:** 删除 `FastenModule` 后，`cableProcessMachine.py` 中 `from cableProcessMachineModules import *` 不再导出该类，检查是否有其他文件引用。

---

## P1-3: 数据库连接单例化

**文件:** `motorBase.py`
**原因:** 每个 Motor 实例（共 19 个）各自打开一个独立的 SQLite 连接，从未关闭。

### 修改方案

在 `motorBase.py` 顶部（`class SerialPortManager` 之前）添加：

```python
import sqlite3
from threading import Lock

class DatabaseManager:
    _connection = None
    _lock = Lock()

    @classmethod
    def get_connection(cls, db_path='./database/CableUnwrapMachine.db'):
        if cls._connection is None:
            with cls._lock:
                if cls._connection is None:
                    if not os.path.exists('./database'):
                        os.makedirs('./database', exist_ok=True)
                    cls._connection = sqlite3.connect(db_path, check_same_thread=False)
        return cls._connection

    @classmethod
    def close(cls):
        if cls._connection:
            cls._connection.close()
            cls._connection = None
```

然后修改 `Motor.__init__`（第 87-92 行）：

```python
# 替换:
# self._database_connection = sqlite3.connect('./database/CableUnwrapMachine.db')
# self._database_cursor = self._database_connection.cursor()
# 为:
self._database_connection = DatabaseManager.get_connection()
self._database_cursor = self._database_connection.cursor()
```

---

## P2-1: 魔法数字提取常量

**文件:** `cableProcessMachine.py`
**原因:** 现场调试后遗留的表达式形式魔法数字。

### 修改清单

在 `MainWindowV2` 类定义前添加常量块：

```python
# ========== 工艺常量 ==========
# 纵切进刀 rpm（实测最优值）
VE_FEED_RPM = 56           # 原: 6+100-50
# 传送速度（mm/s 等效）
TR_SPEED_PROCESS = 70      # 原: 10+20+40
TR_SPEED_RAPID = 500       # 原: 350+150, 150+150
# 环切延时（秒）
ROTATE_PROCESS_SLEEP = 6   # 原: 4+2
# 回原点偏移（mm）
RETURN_OFFSET = 200        # 原: 208-8
```

对 [auto_process 方法](cableProcessMachine.py#L1642) 中的对应行进行替换。

**同时修复 [rotate_process_x](cableProcessMachine.py#L1502) 中的重复代码：** `current_wire_type` 获取了两次（1504行和1510行），删除第二次。

---

## P2-2: CSV 编码迁移到 UTF-8

**文件:** `cableProcessMachine.py` + `par.csv`
**原因:** GBK 编码在非中文系统上不可读。

### 修改步骤

**1. 转换 CSV 文件编码：**

用记事本或 VS Code 打开 `par.csv`，另存为 UTF-8（或 UTF-8 BOM）。确保表头为：

```
线缆规格,左导轨位置,中导轨位置,右导轨位置,传送带位置,纵切部分下面导轨位置,环切托板位置,环切露线芯深度,环切漏铜皮深度,环切漏铠装深度,纵切露线芯深度,纵切漏铜皮深度,纵切漏铠装深度,环切电机进刀速度,环切下刀进刀 rpm,环切上刀进刀 rpm,环切上刀切削 rpm,环切下刀退刀 rpm
```

**2. 修改代码中的编码声明：**

- `load_wire_types_from_csv`（第 490 行）: `encoding='gbk'` → `encoding='utf-8'`
- `save_params_to_csv`（第 1153、1192 行）: `encoding='gbk'` → `encoding='utf-8'`

**3. 添加编码自动检测（稳健方案，可选）：**

```python
def _read_csv_with_fallback(filepath):
    for enc in ['utf-8', 'gbk', 'utf-8-sig']:
        try:
            with open(filepath, 'r', encoding=enc) as f:
                return list(csv.DictReader(f)), enc
        except (UnicodeDecodeError, UnicodeError):
            continue
    raise ValueError(f"Cannot decode {filepath}")
```

---

## P2-3: 修复数据库日志功能

**文件:** `motorBase.py`
**原因:** `log()` 方法第一行硬编码 `return`，所有操作日志被静默丢弃。

### 修改方案

```python
# 替换 Motor.log() (第 103-110 行) 为:
def log(self, operation: str, parameters: str, result: str, succeed: bool):
    if not self._log_enabled:  # 可通过配置控制
        return
    insert_sql = f'''
    INSERT INTO {self._table_name} (operation, parameters, result, succeed)
    VALUES (?, ?, ?, ?);
    '''
    self._database_cursor.execute(insert_sql, (operation, parameters, result, succeed))
    self._database_connection.commit()
```

并在 `Motor.__init__` 中添加：

```python
self._log_enabled = True  # 默认启用，可改为配置项
```

---

## P3-1: 删除无用文件

**文件:** `loggerBase.py`
**原因:** 只有一个空壳类，从未被任何代码 import 或使用。

直接删除 `c:\Users\lenovo\Desktop\BXJLS\1\loggerBase.py`。

---

## P3-2: 删除无用函数

**文件:** `cableProcessMachine.py`，第 302-309 行
**原因:** `get_variable_name()` 定义后从未调用。

删除以下代码块：

```python
def get_variable_name(var):
    frame = inspect.currentframe()
    try:
        for name, value in frame.f_back.f_locals.items():
            if value is var:
                return name
    finally:
        del frame
```

同时删除顶部 `import inspect`（第 274 行），因为删除后不再需要该模块。

---

## P3-3: import 语句规范化

**文件:** `cableProcessMachine.py`
**原因:** import 分布在文件各处，有重复导入。

### 修改方案

将所有 import 语句移至文件顶部（`fix_pyqt5_plugin()` 之后，类定义之前），按标准库 → 第三方库 → 本地模块顺序分组：

```python
import os
import sys
import time
import csv
import threading

import serial.tools.list_ports
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QDialog,
                              QFileDialog, QPushButton, QLabel, QVBoxLayout,
                              QHBoxLayout, QGridLayout, QDoubleSpinBox,
                              QMessageBox, QInputDialog, QTabWidget, QSpinBox)
from PyQt5.QtCore import QTimer, Qt

from ui.cableProcessMachineUIV2 import Ui_MainWindow
from cableProcessMachineModules import *
```

删除：
- 第 273 行: `import threading`
- 第 274 行: `import inspect`
- 第 275 行: `import sys`（重复）
- 第 467 行内部: `import csv`, `import os`, `import sys`（函数内重复导入）
- 第 1092 行内部: `import csv`, `import os`, `import sys`（函数内重复导入）
- 第 1211、1216 行内部: `from PyQt5.QtWidgets import QMessageBox`（已在顶部导入）

---

## 执行顺序建议

```
P0-1 → P0-2 → 验证运行 → P1-1 → P1-2 → P1-3 → 验证运行
→ P2-1 → P2-2 → P2-3 → 验证运行 → P3-1 → P3-2 → P3-3 → 最终验证
```

每完成一个 P 级别组后运行一次程序确认功能正常，再继续下一组。
