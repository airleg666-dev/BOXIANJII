import os
import sys
import threading
import time
import csv


# ========== PyQt5 平台插件自动修复 ==========
def fix_pyqt5_plugin():
    """自动检测并设置 Qt 平台插件路径"""
    try:
        import PyQt5
        pyqt_base = os.path.dirname(PyQt5.__file__)

        # 尝试所有可能的插件路径
        possible_paths = [
            os.path.join(pyqt_base, 'Qt5', 'plugins', 'platforms'),
            os.path.join(pyqt_base, 'Qt', 'plugins', 'platforms'),
            os.path.join(pyqt_base, 'plugins', 'platforms'),
            # 虚拟环境常见路径
            os.path.join(sys.prefix, 'Lib', 'site-packages', 'PyQt5', 'Qt5', 'plugins', 'platforms'),
            os.path.join(sys.prefix, 'Lib', 'site-packages', 'PyQt5', 'Qt', 'plugins', 'platforms'),
        ]

        for path in possible_paths:
            if os.path.exists(path) and os.path.exists(os.path.join(path, 'qwindows.dll')):
                # 设置插件路径（指向platforms的父目录）
                plugin_path = os.path.dirname(path)
                os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = plugin_path
                print(f"✅ 已自动修复 Qt 插件路径: {plugin_path}")
                return True

        print("⚠️ 警告: 未找到 Qt 平台插件，尝试备用方案...")
        return False

    except Exception as e:
        print(f"❌ 修复失败: {e}")
        return False


# 立即执行修复
fix_pyqt5_plugin()




import serial.tools.list_ports
from PyQt5.QtGui import QFont
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QDialog, QFileDialog, 
                              QPushButton, QLabel, QVBoxLayout, QHBoxLayout, QGridLayout, 
                              QDoubleSpinBox, QMessageBox, QInputDialog, QTabWidget, QSpinBox)
from PyQt5.QtCore import QTimer, Qt

from ui.cableProcessMachineUIV2 import Ui_MainWindow
from cableProcessMachineModules import *
from motorDebugPanel import MotorDebugPanel

# ========== 自定义 DoubleSpinBox，支持点击分区处理 ==========
class CustomDoubleSpinBox(QDoubleSpinBox):
    """支持点击分区处理的 DoubleSpinBox"""
    def __init__(self, parent=None):
        super(CustomDoubleSpinBox, self).__init__(parent)
        self.click_callback = None
    
    def set_click_callback(self, callback):
        self.click_callback = callback
    
    def mousePressEvent(self, event):
        if self.click_callback:
            self.click_callback(event)
        else:
            super(CustomDoubleSpinBox, self).mousePressEvent(event)

# ========== 触摸屏小键盘对话框 ==========
class NumericKeypadDialog(QDialog):
    """触摸屏数字小键盘对话框"""
    def __init__(self, parent=None, initial_value=0.0, min_val=-1000, max_val=1000, step=0.1):
        super().__init__(parent)
        self.setWindowTitle("数字输入")
        self.setModal(False)  # 非模态，保持主窗口可见
        self.setMinimumSize(500, 600)
        self.setMaximumSize(600, 700)
        
        self.current_value = initial_value
        self.min_val = min_val
        self.max_val = max_val
        self.step = step
        
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 显示当前值
        self.value_label = QLabel(f"{self.current_value:.2f}")
        self.value_label.setFont(QFont("微软雅黑", 32, QFont.Bold))
        self.value_label.setAlignment(Qt.AlignCenter)
        self.value_label.setStyleSheet("""
            QLabel {
                background-color: #f5f5f5;
                border: 3px solid #2196F3;
                border-radius: 10px;
                padding: 20px;
                color: #333;
            }
        """)
        self.value_label.setMinimumHeight(80)
        layout.addWidget(self.value_label)
        
        # 数字按钮区域
        grid_layout = QGridLayout()
        grid_layout.setSpacing(15)
        
        # 按钮配置
        buttons = [
            ('7', 0, 0), ('8', 0, 1), ('9', 0, 2),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2),
            ('1', 2, 0), ('2', 2, 1), ('3', 2, 2),
            ('0', 3, 0), ('.', 3, 1), ('⌫', 3, 2),
        ]
        
        for text, row, col in buttons:
            btn = QPushButton(text)
            btn.setFont(QFont("微软雅黑", 24, QFont.Bold))
            btn.setMinimumHeight(70)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #ffffff;
                    border: 2px solid #ddd;
                    border-radius: 10px;
                    color: #333;
                }
                QPushButton:hover {
                    background-color: #e3f2fd;
                    border-color: #2196F3;
                }
                QPushButton:pressed {
                    background-color: #bbdefb;
                }
            """)
            btn.clicked.connect(lambda checked, t=text: self.on_button_click(t))
            grid_layout.addWidget(btn, row, col)
        
        layout.addLayout(grid_layout)
        
        # 增减按钮
        step_layout = QHBoxLayout()
        step_layout.setSpacing(15)
        
        btn_minus = QPushButton("-")
        btn_minus.setFont(QFont("微软雅黑", 20, QFont.Bold))
        btn_minus.setMinimumHeight(60)
        btn_minus.setStyleSheet("""
            QPushButton {
                background-color: #ffebee;
                border: 2px solid #f44336;
                border-radius: 10px;
                color: #d32f2f;
            }
            QPushButton:hover {
                background-color: #ffcdd2;
            }
            QPushButton:pressed {
                background-color: #ef9a9a;
            }
        """)
        btn_minus.clicked.connect(lambda: self.on_step_change(-self.step))
        step_layout.addWidget(btn_minus)
        
        btn_plus = QPushButton("+")
        btn_plus.setFont(QFont("微软雅黑", 20, QFont.Bold))
        btn_plus.setMinimumHeight(60)
        btn_plus.setStyleSheet("""
            QPushButton {
                background-color: #e8f5e9;
                border: 2px solid #4caf50;
                border-radius: 10px;
                color: #2e7d32;
            }
            QPushButton:hover {
                background-color: #c8e6c9;
            }
            QPushButton:pressed {
                background-color: #a5d6a7;
            }
        """)
        btn_plus.clicked.connect(lambda: self.on_step_change(self.step))
        step_layout.addWidget(btn_plus)
        
        layout.addLayout(step_layout)
        
        # 确认和取消按钮
        confirm_layout = QHBoxLayout()
        confirm_layout.setSpacing(20)
        
        btn_cancel = QPushButton("取消")
        btn_cancel.setFont(QFont("微软雅黑", 18, QFont.Bold))
        btn_cancel.setMinimumHeight(60)
        btn_cancel.setStyleSheet("""
            QPushButton {
                background-color: #f5f5f5;
                border: 2px solid #9e9e9e;
                border-radius: 10px;
                color: #616161;
            }
            QPushButton:hover {
                background-color: #eeeeee;
            }
            QPushButton:pressed {
                background-color: #e0e0e0;
            }
        """)
        btn_cancel.clicked.connect(self.reject)
        confirm_layout.addWidget(btn_cancel)
        
        btn_confirm = QPushButton("确定")
        btn_confirm.setFont(QFont("微软雅黑", 18, QFont.Bold))
        btn_confirm.setMinimumHeight(60)
        btn_confirm.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                border: 2px solid #1976d2;
                border-radius: 10px;
                color: white;
            }
            QPushButton:hover {
                background-color: #1e88e5;
            }
            QPushButton:pressed {
                background-color: #1976d2;
            }
        """)
        btn_confirm.clicked.connect(self.accept)
        confirm_layout.addWidget(btn_confirm)
        
        layout.addLayout(confirm_layout)
        
        self.setLayout(layout)
        
    def on_button_click(self, text):
        if text == '⌫':
            # 退格
            value_str = str(self.value_label.text())
            if len(value_str) > 1:
                value_str = value_str[:-1]
            else:
                value_str = "0"
            try:
                self.current_value = float(value_str)
            except:
                self.current_value = 0.0
        else:
            # 数字输入
            value_str = str(self.value_label.text())
            if value_str == "0" and text != '.':
                value_str = text
            else:
                value_str += text
            try:
                self.current_value = float(value_str)
            except:
                pass
        
        self.update_display()
    
    def on_step_change(self, delta):
        self.current_value += delta
        # 限制在范围内
        self.current_value = max(self.min_val, min(self.max_val, self.current_value))
        self.update_display()
    
    def update_display(self):
        self.value_label.setText(f"{self.current_value:.2f}")
    
    def get_value(self):
        return self.current_value


def list_com_ports():
    # 获取端口列表
    ports = serial.tools.list_ports.comports()
    available_ports = []

    # 遍历并打印每个端口的信息
    for port in ports:
        if 'CH340' in port.description:
            return [port.device]

        available_ports.append(port.device)
        print(f"设备: {port.device} - 名称: {port.name} - 描述: {port.description}")

    return available_ports


# ========== 工艺常量（现场调试确定） ==========
VE_FEED_RPM = 56           # 纵切进刀速度 rpm
TR_PROCESS_SPEED = 70      # 传送速度 (mm/s)
TR_RAPID_SPEED = 500       # 快速传送速度 (mm/s)
TR_MEDIUM_SPEED = 300      # 中速传送
TR_RETURN_SPEED = 400      # 回原点传送速度
ROTATE_SLEEP = 6           # 环切加工延时 (秒)
RETURN_OFFSET = 200        # 回原点偏移 (mm)


class MainWindowV2(QMainWindow, Ui_MainWindow):

    def __init__(self):
        super(MainWindowV2, self).__init__()
        self.setupUi(self)

# 用于存储所有线缆参数的字典：{ "7芯 2.5平方线缆": {参数字典}, ... }
        self.wire_params = {}

        self.load_wire_types_from_csv()                     # 读取CSV并填充下拉框 + 缓存参数
        self.comboBox_wire_type.currentTextChanged.connect(self.on_wire_type_changed)  # 选择切换时触发

        # 如果 CSV 成功加载了，至少选中第一项触发一次参数加载
        if self.comboBox_wire_type.count() > 0:
                    self.comboBox_wire_type.setCurrentIndex(0)
                    self.on_wire_type_changed(self.comboBox_wire_type.currentText())  # 手动调用一次
        
        # 创建参数编辑对话框
        self.create_param_editor()
        
        # 在主界面添加打开参数编辑器的按钮
        self.pushButton_open_param_editor = QPushButton("切削参数调整", self.centralwidget)
        self.pushButton_open_param_editor.setFont(QFont("微软雅黑", 14, QFont.Bold))
        self.pushButton_open_param_editor.setStyleSheet("""
            QPushButton { 
                padding: 12px 25px; 
                border-radius: 6px;
                border: 1px solid #ccc;
            } 
            QPushButton:hover { 
                background-color: #f0f0f0;
            }
        """)
        self.pushButton_open_param_editor.setMinimumSize(220, 50)
        # 自适应分辨率：根据屏幕宽度动态调整按钮位置
        screen_width = self.screen().geometry().width()
        # 按钮放在屏幕右侧，距离右边缘 50px
        x_pos = screen_width - 280  # 屏幕宽度 - 按钮宽度 - 50px 边距
        y_pos = 80
        self.pushButton_open_param_editor.setGeometry(x_pos, y_pos, 220, 50)
        self.pushButton_open_param_editor.clicked.connect(self.param_dialog.exec_)
        self.pushButton_open_param_editor.show()



        com_ports = list_com_ports()
        if len(com_ports) > 0:
            self.lineEdit_port_99.setText(str(com_ports[0]))

        self.transmitModule = TransmitModule()
        self.rotationalCutModule = RotationalCutModule()
        self.verticalCutModule = VerticalCutModule()

        self.acq_angle_timer = QTimer(self)
        self.acq_angle_timer.setInterval(3000)
        self.acq_angle_timer.timeout.connect(self.acq_info)
        self.acq_angle_timer.start()

        # 连接电机设备
        for name in self.__dict__:
            if 'link' in name and isinstance(self.__dict__[name], QPushButton):
                self.__dict__[name].clicked.connect(self.connect_motor)

        self.pushButton_connect_all.clicked.connect(self.connect_all)

        # 设置电机速度
        for name in self.__dict__:
            if 'set_' in name and isinstance(self.__dict__[name], QPushButton):
                self.__dict__[name].clicked.connect(self.set_motor)

        self.pushButton_process_u_1.clicked.connect(self.rotate_process)

        self.connect_all()

        self.pushButton_auto_process.clicked.connect(self.auto_process)

        # ========== 自动加工线程控制 ==========
        self._auto_process_running = False
        self._emergency_stop = threading.Event()

        # 将现有停止按钮连接到紧急停止
        self.pushButton_set_t_9.clicked.connect(self.emergency_stop_all)
        self.pushButton_set_v_10.clicked.connect(self.emergency_stop_all)
        self.pushButton_set_r_2.clicked.connect(self.emergency_stop_all)

        # ========== 用电机调试面板替换 tab_2（设备控制）==========
        # tab_2 中的子控件直接用 setGeometry 定位，不在 layout 里，需要逐个删除
        for child in list(self.tab_2.children()):
            if isinstance(child, QWidget):
                child.hide()
                child.setParent(None)
                child.deleteLater()

        debug_layout = QVBoxLayout(self.tab_2)
        debug_layout.setContentsMargins(2, 2, 2, 2)
        self.motor_debug_panel = MotorDebugPanel()
        debug_layout.addWidget(self.motor_debug_panel)
        self.tabWidget.setTabText(self.tabWidget.indexOf(self.tab_2), "设备调试")

        self.tabWidget.currentChanged.connect(self._on_tab_changed)

    def load_wire_types_from_csv(self):
        # 确定 par.csv 的路径
        if getattr(sys, 'frozen', False):
            # 打包后：优先使用 exe 所在目录
            exe_dir = os.path.dirname(sys.executable)  # exe 文件所在文件夹
            csv_path = os.path.join(exe_dir, "par.csv")
        else:
            # 开发运行时：使用脚本所在目录
            csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "par.csv")

        self.comboBox_wire_type.clear()
        self.wire_params.clear()

        if not os.path.exists(csv_path):
            print(f"错误：找不到 par.csv 文件！请将 par.csv 放在以下路径：\n{csv_path}")
            self.comboBox_wire_type.addItem("7芯 2.5平方线缆")  # 默认项
            return

        try:
            # 关键：Excel 保存的 CSV 通常是 gbk 编码
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)

                for row in reader:
                    spec = row["线缆规格"].strip()
                    if not spec:
                        continue

                    def to_float(val, default=0.0):
                        try:
                            return float(val)
                        except (ValueError, TypeError):
                            return default

                    self.wire_params[spec] = {
                        "lft_stepper_position": to_float(row["左导轨位置"]),
                        "mid_stepper_position": to_float(row["中导轨位置"]),
                        "rgt_stepper_position": to_float(row["右导轨位置"]),
                        "trs_stepper_position": to_float(row["传送带位置"]),
                        "dn_stepper_position": to_float(row["纵切部分下面导轨位置"]),

                        "ro_up_stepper_position": to_float(row["环切托板位置"]),

                        "ro_dn_stepper_position_wire": to_float(row["环切露线芯深度"]),
                        "ro_dn_stepper_position_cu": to_float(row["环切漏铜皮深度"]),
                        "ro_dn_stepper_position_fe": to_float(row["环切漏铠装深度"]),

                        "ve_distance_wire": to_float(row["纵切露线芯深度"]),
                        "ve_distance_cu": to_float(row["纵切漏铜皮深度"]),
                        "ve_distance_fe": to_float(row["纵切漏铠装深度"]),
                        
                        "rotate_servo_speed": to_float(row.get("环切电机进刀速度", 1500)),
                        "rotate_dn_feed_rpm": to_float(row.get("环切下刀进刀 rpm", 700)),
                        "rotate_up_feed_rpm": to_float(row.get("环切上刀进刀 rpm", 600)),
                        "rotate_rpm": to_float(row.get("环切上刀切削 rpm", 5)),
                        "rotate_dn_return_rpm": to_float(row.get("环切下刀退刀 rpm", 800)),
                    }

                    self.comboBox_wire_type.addItem(spec)

            print(f"成功从以下路径加载 {len(self.wire_params)} 种线缆参数：\n{csv_path}")

        except Exception as e:
            print(f"读取 par.csv 失败（路径：{csv_path}）：{e}")
            import traceback
            traceback.print_exc()
            self.comboBox_wire_type.addItem("7芯 2.5平方线缆")  # 出错也给个默认项

    def on_wire_type_changed(self, wire_type):
        if not wire_type or wire_type not in self.wire_params:
            return

        params = self.wire_params[wire_type]

        # 把参数保存为实例变量，auto_process() 直接用
        self.current_params = params

        print(f"已加载线缆参数：{wire_type}")
        for k, v in params.items():
            print(f"  {k}: {v}")
        
        # 更新参数编辑界面的值
        self.update_param_editor(wire_type, params)

    def eventFilter(self, obj, event):
        """事件过滤器，用于处理当前值输入框的点击事件"""
        # 当前值输入框是只读的，不需要处理
        return super().eventFilter(obj, event)
    
    def on_adjust_spinbox_clicked(self, adjust_spinbox, event):
        """处理调整值输入框的点击事件"""
        # 获取点击位置
        pos = event.pos()
        width = adjust_spinbox.width()
        
        # 点击右侧 1/3 区域时，进行加减操作
        if pos.x() > width * 2 // 3:
            # 根据点击的上下位置决定加还是减
            height = adjust_spinbox.height()
            if pos.y() < height // 2:
                # 上半部分：加
                new_value = adjust_spinbox.value() + adjust_spinbox.singleStep()
            else:
                # 下半部分：减
                new_value = adjust_spinbox.value() - adjust_spinbox.singleStep()
            
            # 限制在范围内
            min_val = adjust_spinbox.minimum()
            max_val = adjust_spinbox.maximum()
            new_value = max(min_val, min(max_val, new_value))
            adjust_spinbox.setValue(new_value)
        else:
            # 点击左侧 2/3 区域，弹出小键盘
            print(f"点击左侧，弹出小键盘，当前值：{adjust_spinbox.value()}")
            self.show_numeric_keypad_for_adjust(adjust_spinbox)
    
    def show_numeric_keypad_for_adjust(self, adjust_spinbox):
        """显示数字小键盘对话框（用于调整值）"""
        # 获取当前值和范围
        current_value = adjust_spinbox.value()
        min_val = adjust_spinbox.minimum()
        max_val = adjust_spinbox.maximum()
        step = adjust_spinbox.singleStep()
        
        # 查找对应的参数名称
        param_name = ""
        for key, spinboxes in self.param_inputs.items():
            if spinboxes['adjust'] == adjust_spinbox:
                # 从配置中查找中文名称
                for config in self.param_configs:
                    if config[1] == key:
                        param_name = config[0]
                        break
                break
        
        # 创建并显示小键盘对话框
        dialog = NumericKeypadDialog(self, current_value, min_val, max_val, step)
        dialog.setWindowTitle(f"调整 {param_name}")
        
        # 显示在屏幕中央
        screen_geometry = self.screen().geometry()
        x = (screen_geometry.width() - dialog.width()) // 2
        y = (screen_geometry.height() - dialog.height()) // 2
        dialog.move(x, y)
        
        if dialog.exec_() == QDialog.Accepted:
            new_value = dialog.get_value()
            adjust_spinbox.setValue(new_value)
        
        dialog.deleteLater()
        return True

    def create_param_editor(self):
        """创建切削参数编辑对话框（二级界面）"""
        # 创建对话框
        self.param_dialog = QDialog(self)
        self.param_dialog.setWindowTitle("切削参数微调")
        # 适配 1024x768 分辨率
        self.param_dialog.setMinimumSize(800, 600)
        self.param_dialog.setMaximumSize(1024, 700)
        
        # 创建主布局
        main_layout = QVBoxLayout(self.param_dialog)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # 标题
        title_label = QLabel("切削参数微调")
        title_label.setFont(QFont("微软雅黑", 16, QFont.Bold))
        title_label.setStyleSheet("padding: 5px;")
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # 副标题
        subtitle_label = QLabel("请选择线缆类型，调整参数后点击保存")
        subtitle_label.setFont(QFont("微软雅黑", 10))
        subtitle_label.setStyleSheet("color: gray;")
        subtitle_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(subtitle_label)
        
        # 创建 Tab 控件
        tab_widget = QTabWidget()
        
        # 存储所有参数输入框的字典：{key: {'current': spinbox, 'adjust': adjust_spinbox}}
        self.param_inputs = {}
        # 存储原始参数值用于重置
        self.original_params = {}
        
        # 保存参数配置供事件过滤器使用
        self.param_configs = [
            ("左导轨位置", "lft_stepper_position", 1, 0, -1000, 1000, 0.1),
            ("中导轨位置", "mid_stepper_position", 1, 1, -1000, 1000, 0.1),
            ("右导轨位置", "rgt_stepper_position", 1, 2, -1000, 1000, 0.1),
            ("传送带位置", "trs_stepper_position", 1, 3, -1000, 1000, 0.1),
            ("环切托板位置", "ro_up_stepper_position", 1, 4, -1000, 1000, 0.1),
            ("纵切下面导轨位置", "dn_stepper_position", 1, 5, -1000, 1000, 0.1),
            ("环切露线芯深度", "ro_dn_stepper_position_wire", 2, 0, -1000, 1000, 0.1),
            ("环切漏铜皮深度", "ro_dn_stepper_position_cu", 2, 1, -1000, 1000, 0.1),
            ("环切漏铠装深度", "ro_dn_stepper_position_fe", 2, 2, -1000, 1000, 0.1),
            ("纵切露线芯深度", "ve_distance_wire", 2, 3, -1000, 1000, 0.1),
            ("纵切漏铜皮深度", "ve_distance_cu", 2, 4, -1000, 1000, 0.1),
            ("纵切漏铠装深度", "ve_distance_fe", 2, 5, -1000, 1000, 0.1),
            ("环切电机进刀速度", "rotate_servo_speed", 3, 0, 0, 5000, 50),
            ("环切上刀切削 rpm", "rotate_rpm", 3, 1, 0, 2000, 10),
        ]
        
        # 创建第一个 Tab：导轨位置参数
        tab1 = QWidget()
        layout1 = QVBoxLayout(tab1)
        layout1.setSpacing(10)
        layout1.setContentsMargins(10, 10, 10, 10)
        
        title1 = QLabel("导轨位置参数")
        title1.setFont(QFont("微软雅黑", 14, QFont.Bold))
        title1.setStyleSheet("padding: 3px;")
        layout1.addWidget(title1)
        
        # 提示标签
        hint1 = QLabel("提示：在调整值中输入正数表示增加，负数表示减少")
        hint1.setFont(QFont("微软雅黑", 9))
        hint1.setStyleSheet("padding: 3px;")
        layout1.addWidget(hint1)
        
        grid_layout1 = QGridLayout()
        grid_layout1.setSpacing(8)
        
        # 导轨位置参数 (第 1 行)
        rail_configs = [config for config in self.param_configs if config[2] == 1]
        for i, config in enumerate(rail_configs):
            label_text, key, row, col, min_val, max_val, step = config
            
            # 参数名称标签
            label = QLabel(f"{label_text}:")
            label.setFont(QFont("微软雅黑", 12, QFont.Bold))
            label.setStyleSheet("color: #333; padding: 2px;")
            grid_layout1.addWidget(label, 0, i, 1, 1)
            
            # 当前值显示
            current_label = QLabel("当前:")
            current_label.setFont(QFont("微软雅黑", 10))
            current_label.setStyleSheet("color: #666;")
            grid_layout1.addWidget(current_label, 1, i, 1, 1)
            
            current_spinbox = CustomDoubleSpinBox()
            current_spinbox.setRange(min_val, max_val)
            current_spinbox.setDecimals(2)
            current_spinbox.setSingleStep(step)
            current_spinbox.setFont(QFont("微软雅黑", 13, QFont.Bold))
            current_spinbox.setMinimumWidth(95)
            current_spinbox.setMinimumHeight(40)
            current_spinbox.setStyleSheet("""
                QDoubleSpinBox { 
                    padding: 6px; 
                    border: 1px solid #ccc;
                    border-radius: 4px;
                    font-size: 13px;
                }
                QDoubleSpinBox:focus {
                    border: 1px solid #999;
                }
            """)
            # 设置点击回调函数
            def handle_click(event, sb=current_spinbox):
                self.on_adjust_spinbox_clicked(sb, event)
            current_spinbox.set_click_callback(handle_click)
            grid_layout1.addWidget(current_spinbox, 2, i, 1, 1)
            
            # 调整值输入
            adjust_label = QLabel("调整:")
            adjust_label.setFont(QFont("微软雅黑", 10))
            grid_layout1.addWidget(adjust_label, 3, i, 1, 1)
            
            adjust_spinbox = CustomDoubleSpinBox()
            adjust_spinbox.setRange(-100, 100)  # 调整范围 -100 到 +100
            adjust_spinbox.setDecimals(2)
            adjust_spinbox.setSingleStep(step)
            adjust_spinbox.setFont(QFont("微软雅黑", 11))
            adjust_spinbox.setMinimumWidth(85)
            adjust_spinbox.setMinimumHeight(30)
            adjust_spinbox.setStyleSheet("""
                QDoubleSpinBox { 
                    padding: 4px; 
                    border: 1px solid #ccc;
                    border-radius: 4px;
                    font-size: 11px;
                }
                QDoubleSpinBox:focus {
                    border: 1px solid #999;
                }
            """)
            # 设置点击回调函数
            def handle_click(event, sb=adjust_spinbox):
                self.on_adjust_spinbox_clicked(sb, event)
            adjust_spinbox.set_click_callback(handle_click)
            grid_layout1.addWidget(adjust_spinbox, 4, i, 1, 1)
            
            # 存储到字典
            self.param_inputs[key] = {
                'current': current_spinbox,
                'adjust': adjust_spinbox
            }
        
        layout1.addLayout(grid_layout1)
        tab_widget.addTab(tab1, "导轨位置")
        
        # 创建第二个 Tab：切削深度参数
        tab2 = QWidget()
        layout2 = QVBoxLayout(tab2)
        layout2.setSpacing(10)
        layout2.setContentsMargins(10, 10, 10, 10)
        
        title2 = QLabel("切削深度参数")
        title2.setFont(QFont("微软雅黑", 14, QFont.Bold))
        title2.setStyleSheet("padding: 3px;")
        layout2.addWidget(title2)
        
        hint2 = QLabel("提示：在调整值中输入正数表示增加，负数表示减少")
        hint2.setFont(QFont("微软雅黑", 9))
        hint2.setStyleSheet("padding: 3px;")
        layout2.addWidget(hint2)
        
        grid_layout2 = QGridLayout()
        grid_layout2.setSpacing(8)
        
        # 切削深度参数 (第 2 行)
        cut_configs = [config for config in self.param_configs if config[2] == 2]
        for i, config in enumerate(cut_configs):
            label_text, key, row, col, min_val, max_val, step = config
            
            # 参数名称标签
            label = QLabel(f"{label_text}:")
            label.setFont(QFont("微软雅黑", 12, QFont.Bold))
            label.setStyleSheet("color: #333; padding: 2px;")
            grid_layout2.addWidget(label, 0, i, 1, 1)
            
            # 当前值显示
            current_label = QLabel("当前:")
            current_label.setFont(QFont("微软雅黑", 10))
            current_label.setStyleSheet("color: #666;")
            grid_layout2.addWidget(current_label, 1, i, 1, 1)
            
            current_spinbox = CustomDoubleSpinBox()
            current_spinbox.setRange(min_val, max_val)
            current_spinbox.setDecimals(2)
            current_spinbox.setSingleStep(step)
            current_spinbox.setFont(QFont("微软雅黑", 13, QFont.Bold))
            current_spinbox.setMinimumWidth(95)
            current_spinbox.setMinimumHeight(40)
            current_spinbox.setStyleSheet("""
                QDoubleSpinBox { 
                    padding: 6px; 
                    border: 1px solid #ccc;
                    border-radius: 4px;
                    font-size: 13px;
                }
                QDoubleSpinBox:focus {
                    border: 1px solid #999;
                }
            """)
            # 设置点击回调函数
            def handle_click(event, sb=current_spinbox):
                self.on_adjust_spinbox_clicked(sb, event)
            current_spinbox.set_click_callback(handle_click)
            grid_layout2.addWidget(current_spinbox, 2, i, 1, 1)
            
            # 调整值输入
            adjust_label = QLabel("调整:")
            adjust_label.setFont(QFont("微软雅黑", 10))
            grid_layout2.addWidget(adjust_label, 3, i, 1, 1)
            
            adjust_spinbox = CustomDoubleSpinBox()
            adjust_spinbox.setRange(-100, 100)
            adjust_spinbox.setDecimals(2)
            adjust_spinbox.setSingleStep(step)
            adjust_spinbox.setFont(QFont("微软雅黑", 11))
            adjust_spinbox.setMinimumWidth(85)
            adjust_spinbox.setMinimumHeight(30)
            adjust_spinbox.setStyleSheet("""
                QDoubleSpinBox { 
                    padding: 4px; 
                    border: 1px solid #ccc;
                    border-radius: 4px;
                    font-size: 11px;
                }
                QDoubleSpinBox:focus {
                    border: 1px solid #999;
                }
            """)
            # 设置点击回调函数
            def handle_click(event, sb=adjust_spinbox):
                self.on_adjust_spinbox_clicked(sb, event)
            adjust_spinbox.set_click_callback(handle_click)
            grid_layout2.addWidget(adjust_spinbox, 4, i, 1, 1)
            
            # 存储到字典
            self.param_inputs[key] = {
                'current': current_spinbox,
                'adjust': adjust_spinbox
            }
        
        layout2.addLayout(grid_layout2)
        tab_widget.addTab(tab2, "切削深度")
        
        # 创建第三个 Tab：速度参数
        tab3 = QWidget()
        layout3 = QVBoxLayout(tab3)
        layout3.setSpacing(10)
        layout3.setContentsMargins(10, 10, 10, 10)
        
        title3 = QLabel("速度参数")
        title3.setFont(QFont("微软雅黑", 14, QFont.Bold))
        title3.setStyleSheet("padding: 3px;")
        layout3.addWidget(title3)
        
        hint3 = QLabel("提示：在调整值中输入正数表示增加，负数表示减少")
        hint3.setFont(QFont("微软雅黑", 9))
        hint3.setStyleSheet("padding: 3px;")
        layout3.addWidget(hint3)
        
        grid_layout3 = QGridLayout()
        grid_layout3.setSpacing(8)
        
        # 速度参数 (第 3 行)
        speed_configs = [config for config in self.param_configs if config[2] == 3]
        for i, config in enumerate(speed_configs):
            label_text, key, row, col, min_val, max_val, step = config
            
            # 参数名称标签
            label = QLabel(f"{label_text}:")
            label.setFont(QFont("微软雅黑", 12, QFont.Bold))
            label.setStyleSheet("color: #333; padding: 2px;")
            grid_layout3.addWidget(label, 0, i, 1, 1)
            
            # 当前值显示
            current_label = QLabel("当前:")
            current_label.setFont(QFont("微软雅黑", 10))
            current_label.setStyleSheet("color: #666;")
            grid_layout3.addWidget(current_label, 1, i, 1, 1)
            
            current_spinbox = CustomDoubleSpinBox()
            current_spinbox.setRange(min_val, max_val)
            current_spinbox.setDecimals(2)
            current_spinbox.setSingleStep(step)
            current_spinbox.setFont(QFont("微软雅黑", 13, QFont.Bold))
            current_spinbox.setMinimumWidth(95)
            current_spinbox.setMinimumHeight(40)
            current_spinbox.setStyleSheet("""
                QDoubleSpinBox { 
                    padding: 6px; 
                    border: 1px solid #ccc;
                    border-radius: 4px;
                    font-size: 13px;
                }
                QDoubleSpinBox:focus {
                    border: 1px solid #999;
                }
            """)
            # 设置点击回调函数
            def handle_click(event, sb=current_spinbox):
                self.on_adjust_spinbox_clicked(sb, event)
            current_spinbox.set_click_callback(handle_click)
            grid_layout3.addWidget(current_spinbox, 2, i, 1, 1)
            
            # 调整值输入
            adjust_label = QLabel("调整:")
            adjust_label.setFont(QFont("微软雅黑", 10))
            grid_layout3.addWidget(adjust_label, 3, i, 1, 1)
            
            adjust_spinbox = CustomDoubleSpinBox()
            adjust_spinbox.setRange(-500, 500)
            adjust_spinbox.setDecimals(0)
            adjust_spinbox.setSingleStep(step)
            adjust_spinbox.setFont(QFont("微软雅黑", 11))
            adjust_spinbox.setMinimumWidth(85)
            adjust_spinbox.setMinimumHeight(30)
            adjust_spinbox.setStyleSheet("""
                QDoubleSpinBox { 
                    padding: 4px; 
                    border: 1px solid #ccc;
                    border-radius: 4px;
                    font-size: 11px;
                }
                QDoubleSpinBox:focus {
                    border: 1px solid #999;
                }
            """)
            # 设置点击回调函数
            def handle_click(event, sb=adjust_spinbox):
                self.on_adjust_spinbox_clicked(sb, event)
            adjust_spinbox.set_click_callback(handle_click)
            grid_layout3.addWidget(adjust_spinbox, 4, i, 1, 1)
            
            # 存储到字典
            self.param_inputs[key] = {
                'current': current_spinbox,
                'adjust': adjust_spinbox
            }
        
        layout3.addLayout(grid_layout3)
        tab_widget.addTab(tab3, "速度参数")
        
        main_layout.addWidget(tab_widget)
        
        # 创建按钮区域 - 适配分辨率的按钮
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.setContentsMargins(10, 10, 10, 10)
        
        # 保存按钮
        self.pushButton_save_params = QPushButton("确认调整并保存")
        self.pushButton_save_params.setFont(QFont("微软雅黑", 12, QFont.Bold))
        self.pushButton_save_params.setStyleSheet("""
            QPushButton { 
                padding: 12px 18px; 
                border-radius: 6px;
                border: 1px solid #ccc;
            } 
            QPushButton:hover { 
                background-color: #f0f0f0;
            }
        """)
        self.pushButton_save_params.setMinimumHeight(45)
        self.pushButton_save_params.setMinimumWidth(140)
        self.pushButton_save_params.clicked.connect(self.save_params_to_csv)
        button_layout.addWidget(self.pushButton_save_params)
        
        # 应用按钮
        self.pushButton_apply_params = QPushButton("应用参数")
        self.pushButton_apply_params.setFont(QFont("微软雅黑", 12, QFont.Bold))
        self.pushButton_apply_params.setStyleSheet("""
            QPushButton { 
                padding: 12px 18px; 
                border-radius: 6px;
                border: 1px solid #ccc;
            } 
            QPushButton:hover { 
                background-color: #f0f0f0;
            }
        """)
        self.pushButton_apply_params.setMinimumHeight(45)
        self.pushButton_apply_params.setMinimumWidth(140)
        self.pushButton_apply_params.clicked.connect(self.apply_current_params)
        button_layout.addWidget(self.pushButton_apply_params)
        
        # 重置按钮
        self.pushButton_reset_params = QPushButton("清零调整值")
        self.pushButton_reset_params.setFont(QFont("微软雅黑", 12, QFont.Bold))
        self.pushButton_reset_params.setStyleSheet("""
            QPushButton { 
                padding: 12px 18px; 
                border-radius: 6px;
                border: 1px solid #ccc;
            } 
            QPushButton:hover { 
                background-color: #f0f0f0;
            }
        """)
        self.pushButton_reset_params.setMinimumHeight(45)
        self.pushButton_reset_params.setMinimumWidth(140)
        self.pushButton_reset_params.clicked.connect(self.reset_params)
        button_layout.addWidget(self.pushButton_reset_params)
        
        main_layout.addLayout(button_layout)
        
        # 状态标签
        self.label_param_status = QLabel("就绪 - 请选择线缆类型，调整参数后确认保存")
        self.label_param_status.setFont(QFont("微软雅黑", 10))
        self.label_param_status.setStyleSheet("padding: 6px; border-radius: 4px;")
        self.label_param_status.setAlignment(Qt.AlignCenter)
        self.label_param_status.setMinimumHeight(35)
        main_layout.addWidget(self.label_param_status)
        
        # 关闭按钮
        close_button = QPushButton("关闭")
        close_button.setFont(QFont("微软雅黑", 12))
        close_button.setStyleSheet("""
            QPushButton { 
                background-color: #9e9e9e; 
                color: white; 
                padding: 8px 25px; 
                border-radius: 4px;
            } 
            QPushButton:hover { 
                background-color: #757575;
            }
        """)
        close_button.setMinimumHeight(40)
        close_button.clicked.connect(self.param_dialog.close)
        main_layout.addWidget(close_button)
        
        # 创建完成后，立即加载当前线缆参数
        current_wire_type = self.comboBox_wire_type.currentText()
        if current_wire_type and current_wire_type in self.wire_params:
            self.update_param_editor(current_wire_type, self.wire_params[current_wire_type])

    def update_param_editor(self, wire_type, params):
        """更新参数编辑界面的值"""
        if not hasattr(self, 'param_inputs') or not self.param_inputs:
            # 如果参数输入框还没创建，跳过更新（会在创建时自动加载）
            return
        
        # 保存原始参数值
        self.original_params = params.copy()
        
        # 更新每个参数的当前值和重置调整值
        for key, value in params.items():
            if key in self.param_inputs:
                # 设置当前值（只读）
                self.param_inputs[key]['current'].blockSignals(True)
                self.param_inputs[key]['current'].setValue(value)
                self.param_inputs[key]['current'].blockSignals(False)
                
                # 重置调整值为 0
                self.param_inputs[key]['adjust'].blockSignals(True)
                self.param_inputs[key]['adjust'].setValue(0.0)
                self.param_inputs[key]['adjust'].blockSignals(False)
        
        if hasattr(self, 'label_param_status'):
            self.label_param_status.setText(f"当前编辑：{wire_type} - 请调整参数后点击保存")

    def save_params_to_csv(self):
        """保存参数到 CSV 文件"""
        try:
            # 确定 par.csv 的路径
            if getattr(sys, 'frozen', False):
                exe_dir = os.path.dirname(sys.executable)
                csv_path = os.path.join(exe_dir, "par.csv")
            else:
                csv_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "par.csv")
            
            # 获取当前选中的线缆类型
            current_wire_type = self.comboBox_wire_type.currentText()
            
            if not current_wire_type or current_wire_type not in self.wire_params:
                self.label_param_status.setText("❌ 错误：没有选中的线缆类型")
                return
            
            # 从输入框读取新参数值（当前值 + 调整值）
            new_params = {}
            adjustments_made = []
            
            for key, spinboxes in self.param_inputs.items():
                current_value = spinboxes['current'].value()
                adjust_value = spinboxes['adjust'].value()
                new_value = current_value + adjust_value
                
                # 限制在合理范围内
                min_val = spinboxes['current'].minimum()
                max_val = spinboxes['current'].maximum()
                new_value = max(min_val, min(max_val, new_value))
                
                new_params[key] = new_value
                
                # 记录有调整的参数
                if adjust_value != 0:
                    adjustments_made.append(f"{key}: {current_value:.2f} → {new_value:.2f} ({'+' if adjust_value > 0 else ''}{adjust_value:.2f})")
            
            # 显示调整摘要
            if adjustments_made:
                msg = "以下参数将被更新：\n\n" + "\n".join(adjustments_made)
                msg += "\n\n确定要保存吗？"
                reply = QMessageBox.question(self.param_dialog, '确认保存', msg, 
                                           QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                if reply == QMessageBox.No:
                    self.label_param_status.setText("已取消保存")
                    return
            else:
                QMessageBox.information(self.param_dialog, '提示', '没有参数被调整')
                return
            
            # 更新内存中的参数
            self.wire_params[current_wire_type] = new_params
            self.current_params = new_params
            
            # 读取现有 CSV 内容
            rows = []
            fieldnames = None
            
            if os.path.exists(csv_path):
                with open(csv_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    fieldnames = reader.fieldnames
                    for row in reader:
                        if row["线缆规格"].strip() == current_wire_type:
                            # 更新这一行
                            continue
                        rows.append(row)
            
            if not fieldnames:
                fieldnames = ["线缆规格", "左导轨位置", "中导轨位置", "右导轨位置", "传送带位置", 
                             "纵切部分下面导轨位置", "环切托板位置", "环切露线芯深度", "环切漏铜皮深度", 
                             "环切漏铠装深度", "纵切露线芯深度", "纵切漏铜皮深度", "纵切漏铠装深度",
                             "环切电机进刀速度", "环切下刀进刀 rpm", "环切上刀进刀 rpm", "环切上刀切削 rpm", "环切下刀退刀 rpm"]
            
            # 添加更新后的行
            new_row = {
                "线缆规格": current_wire_type,
                "左导轨位置": str(new_params["lft_stepper_position"]),
                "中导轨位置": str(new_params["mid_stepper_position"]),
                "右导轨位置": str(new_params["rgt_stepper_position"]),
                "传送带位置": str(new_params["trs_stepper_position"]),
                "纵切部分下面导轨位置": str(new_params["dn_stepper_position"]),
                "环切托板位置": str(new_params["ro_up_stepper_position"]),
                "环切露线芯深度": str(new_params["ro_dn_stepper_position_wire"]),
                "环切漏铜皮深度": str(new_params["ro_dn_stepper_position_cu"]),
                "环切漏铠装深度": str(new_params["ro_dn_stepper_position_fe"]),
                "纵切露线芯深度": str(new_params["ve_distance_wire"]),
                "纵切漏铜皮深度": str(new_params["ve_distance_cu"]),
                "纵切漏铠装深度": str(new_params["ve_distance_fe"]),
                "环切电机进刀速度": str(new_params["rotate_servo_speed"]),
                "环切下刀进刀 rpm": str(new_params.get("rotate_dn_feed_rpm", 700)),
                "环切上刀进刀 rpm": str(new_params.get("rotate_up_feed_rpm", 600)),
                "环切上刀切削 rpm": str(new_params["rotate_rpm"]),
                "环切下刀退刀 rpm": str(new_params.get("rotate_dn_return_rpm", 800)),
            }
            rows.append(new_row)
            
            # 写回 CSV
            with open(csv_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            
            # 保存成功后，更新当前值显示并清零调整值
            for key, spinboxes in self.param_inputs.items():
                current_value = new_params[key]
                spinboxes['current'].blockSignals(True)
                spinboxes['current'].setValue(current_value)
                spinboxes['current'].blockSignals(False)
                
                spinboxes['adjust'].blockSignals(True)
                spinboxes['adjust'].setValue(0.0)
                spinboxes['adjust'].blockSignals(False)
            
            self.label_param_status.setText(f"成功保存参数到：{csv_path}")
            
            # 显示成功消息框
            QMessageBox.information(self, "保存成功", f"参数已成功保存到 CSV 文件！\n\n线缆类型：{current_wire_type}")

        except Exception as e:
            self.label_param_status.setText(f"保存失败：{str(e)}")
            QMessageBox.critical(self, "保存失败", f"保存参数时出错：\n{str(e)}")
            import traceback
            traceback.print_exc()

    def apply_current_params(self):
        """应用当前参数到系统"""
        try:
            current_wire_type = self.comboBox_wire_type.currentText()
            
            # 从输入框读取新参数值（当前值 + 调整值）
            new_params = {}
            for key, spinboxes in self.param_inputs.items():
                current_value = spinboxes['current'].value()
                adjust_value = spinboxes['adjust'].value()
                new_value = current_value + adjust_value
                
                # 限制在合理范围内
                min_val = spinboxes['current'].minimum()
                max_val = spinboxes['current'].maximum()
                new_value = max(min_val, min(max_val, new_value))
                
                new_params[key] = new_value
            
            # 更新内存中的参数
            self.wire_params[current_wire_type] = new_params
            self.current_params = new_params
            
            self.label_param_status.setText(f"参数已应用 (未保存)")
            
        except Exception as e:
            self.label_param_status.setText(f"应用失败：{str(e)}")

    def reset_params(self):
        """重置所有调整值为 0"""
        current_wire_type = self.comboBox_wire_type.currentText()
        
        if current_wire_type and current_wire_type in self.wire_params:
            params = self.wire_params[current_wire_type]
            self.update_param_editor(current_wire_type, params)
            self.label_param_status.setText(f"调整值已清零，请重新调整或保存")

    def connect_motor(self, event):
        sender = self.sender()
        port = self.lineEdit_port_99.text()

        # 传输模块
        if sender == self.pushButton_link_1:
            self.transmitModule.connect_motors(port=port, up_servo_addr=int(self.lineEdit_id_1.text()))
            self.transmitModule.connect_motors(port=port, dn_servo_addr=int(self.lineEdit_id_2.text()))
            self.transmitModule.connect_motors(port=port, trs_stepper_addr=int(self.lineEdit_id_3.text()))
            self.transmitModule.connect_motors(port=port, lft_stepper_addr=int(self.lineEdit_id_4.text()))
            self.transmitModule.connect_motors(port=port, mid_stepper_addr=int(self.lineEdit_id_5.text()))
            self.transmitModule.connect_motors(port=port, rgt_stepper_addr=int(self.lineEdit_id_6.text()))

        # 环切模块
        if sender == self.pushButton_link_3:
            self.rotationalCutModule.connect_motors(port=port, rotate_servo_addr=int(self.lineEdit_id_13.text()))
            self.rotationalCutModule.connect_motors(port=port, cut_up_stepper_addr=int(self.lineEdit_id_14.text()))
            self.rotationalCutModule.connect_motors(port=port, cut_dn_stepper_addr=int(self.lineEdit_id_15.text()))

        # 纵切模块
        if sender == self.pushButton_link_4:
            self.verticalCutModule.connect_motors(port=port, up_servo_addr=int(self.lineEdit_id_16.text()))
            self.verticalCutModule.connect_motors(port=port, up_stepper_addr=int(self.lineEdit_id_18.text()))
            self.verticalCutModule.connect_motors(port=port, dn_stepper_addr=int(self.lineEdit_id_19.text()))

    def connect_all(self):
        self.pushButton_link_1.click()
        self.pushButton_link_3.click()
        self.pushButton_link_4.click()

    def set_motor(self, event):
        sender = self.sender()
        print(f'Button {sender.text()} was clicked')

        # 传送模块
        if sender == self.pushButton_set_t_3:
            pos = float(self.lineEdit_t_target_angle_1.text())
            self.transmitModule.set_positions(lft_stepper_pos=pos)
        elif sender == self.pushButton_set_t_4:
            pos = float(self.lineEdit_t_target_angle_2.text())
            self.transmitModule.set_positions(trs_stepper_pos=pos)
        elif sender == self.pushButton_set_t_5:
            pos = float(self.lineEdit_t_target_angle_3.text())
            self.transmitModule.set_positions(mid_stepper_pos=pos)
        elif sender == self.pushButton_set_t_6:
            pos = float(self.lineEdit_t_target_angle_4.text())
            self.transmitModule.set_positions(rgt_stepper_pos=pos)
        elif sender == self.pushButton_set_t_7:
            self.transmitModule.set_front(speed=20)
        elif sender == self.pushButton_set_t_8:
            self.transmitModule.set_back(speed=-20)
        elif sender == self.pushButton_set_t_9:
            self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        elif sender == self.pushButton_set_t_10:
            pos = float(self.lineEdit_t_target_angle_5.text())
            self.transmitModule.set_positions(lft_stepper_pos=pos, mid_stepper_pos=pos, rgt_stepper_pos=pos,
                                              trs_stepper_pos=pos)
        elif sender == self.pushButton_set_t_11:
            pos = 5.0
            self.transmitModule.set_positions(lft_stepper_pos=pos, mid_stepper_pos=pos, rgt_stepper_pos=pos,
                                              trs_stepper_pos=pos)
        elif sender == self.pushButton_set_t_12:
            speed = int(self.lineEdit_t_speed_3.text())
            self.transmitModule.set_speeds(up_servo_speed=-speed, dn_servo_speed=speed)
        elif sender == self.pushButton_set_t_13:
            speed = int(self.lineEdit_t_speed_3.text())
            self.transmitModule.set_speeds(up_servo_speed=speed, dn_servo_speed=-speed)
        elif sender == self.pushButton_set_t_14:
            pos = 5.0
            self.transmitModule.set_positions(lft_stepper_pos=pos)
        elif sender == self.pushButton_set_t_15:
            pos = 5.0
            self.transmitModule.set_positions(trs_stepper_pos=pos)
        elif sender == self.pushButton_set_t_16:
            pos = 5.0
            self.transmitModule.set_positions(mid_stepper_pos=pos)
        elif sender == self.pushButton_set_t_17:
            pos = 5.0
            self.transmitModule.set_positions(rgt_stepper_pos=pos)
        elif sender == self.pushButton_set_t_18:
            self.transmitModule.move(millimeter=20, speed=250)

        # 纵切模块
        if sender == self.pushButton_set_v_1:
            speed = int(self.lineEdit_v_speed_1.text())
            self.verticalCutModule.set_speeds(up_servo_speed=speed)
        elif sender == self.pushButton_set_v_5:
            pos = float(self.lineEdit_v_target_angle_1.text())
            self.verticalCutModule.set_positions(up_stepper_pos=pos, rpm=20)
        elif sender == self.pushButton_set_v_6:
            pos = float(self.lineEdit_v_target_angle_2.text())
            self.verticalCutModule.set_positions(dn_stepper_pos=pos)
        elif sender == self.pushButton_set_v_7:
            dis = float(self.lineEdit_v_target_angle_3.text())
            self.verticalCutModule.set_knife_distance(distance=dis, rpm=100)
        elif sender == self.pushButton_set_v_8:
            dis = float(self.lineEdit_v_target_angle_3.text())
            self.verticalCutModule.set_knife_distance(distance=dis, rpm=20)
        elif sender == self.pushButton_set_v_9:
            pos = 5
            self.verticalCutModule.set_positions(up_stepper_pos=pos, dn_stepper_pos=pos, rpm=100)
        elif sender == self.pushButton_set_v_10:
            self.verticalCutModule.set_stops(up_servo_stop=True)

        # 环切模块
        if sender == self.pushButton_set_r_1:
            speed = int(self.lineEdit_r_speed_1.text())
            self.rotationalCutModule.set_speeds(rotate_servo_speed=speed)
        elif sender == self.pushButton_set_r_2:
            self.rotationalCutModule.set_stops(rotate_servo_stop=True)
        elif sender == self.pushButton_set_r_3:
            pos = float(self.lineEdit_r_target_angle_1.text())
            self.rotationalCutModule.set_positions(cut_up_stepper_pos=pos)
        elif sender == self.pushButton_set_r_4:
            pos = float(self.lineEdit_r_target_angle_1.text())
            self.rotationalCutModule.set_positions(cut_up_stepper_pos=pos, rpm=10)
        elif sender == self.pushButton_set_r_5:
            pos = float(self.lineEdit_r_target_angle_2.text())
            self.rotationalCutModule.set_positions(cut_dn_stepper_pos=pos)
        elif sender == self.pushButton_set_r_6:
            pos = float(self.lineEdit_r_target_angle_2.text())
            self.rotationalCutModule.set_positions(cut_dn_stepper_pos=pos, rpm=20)
        elif sender == self.pushButton_set_r_7:
            r = float(self.lineEdit_r_target_angle_3.text())
            self.rotationalCutModule.set_knife_distance(r, 100)
        elif sender == self.pushButton_set_r_8:
            r = float(self.lineEdit_r_target_angle_3.text())
            self.rotationalCutModule.set_knife_distance(r, 10)
        elif sender == self.pushButton_set_r_9:
            self.rotationalCutModule.set_positions(cut_dn_stepper_pos=5, cut_up_stepper_pos=5)

    def rotate_process(self):
        rotate_servo_speed = int(self.lineEdit_u_1.text())
        outer_diameter = float(self.lineEdit_u_4.text())
        outer_speed = int(self.lineEdit_u_5.text())
        inner_diameter = float(self.lineEdit_u_6.text())
        inner_speed = int(self.lineEdit_u_7.text())
        time_to_sleep = float(self.lineEdit_u_8.text())

        self.rotationalCutModule.set_speeds(rotate_servo_speed)
        self.rotationalCutModule.set_knife_distance(r=outer_diameter, speed=outer_speed, wait=True)
        self.rotationalCutModule.set_knife_distance(r=inner_diameter, speed=inner_speed, wait=True)
        time.sleep(time_to_sleep)
        self.rotationalCutModule.set_stops(rotate_servo_stop=True)
        self.rotationalCutModule.set_knife_distance(r=30, speed=100, wait=True)
        self.rotationalCutModule.set_knife_distance(r=40, speed=100, wait=False)

    def rotate_process_x(self, up_stepper_pos=10.0, dn_stepper_pos=30.0):
        current_wire_type = self.comboBox_wire_type.currentText()
        rotate_servo_speed = int(self.wire_params.get(current_wire_type, {}).get("rotate_servo_speed", 2000))
        time_to_sleep = ROTATE_SLEEP
        rotate_rpm = int(self.wire_params.get(current_wire_type, {}).get("rotate_rpm", 200))

        self.rotationalCutModule.set_positions(cut_dn_stepper_pos=33, rpm=700, wait=True)
        time.sleep(0.2)
        # 旋转
        self.rotationalCutModule.set_speeds(rotate_servo_speed)
        time.sleep(0.2)
        self.rotationalCutModule.set_positions(cut_up_stepper_pos=3, rpm=600, wait=True)
        time.sleep(0.2 + 2)
        self.rotationalCutModule.set_positions(cut_up_stepper_pos=dn_stepper_pos, rpm=rotate_rpm, wait=True)

        time.sleep(time_to_sleep)
        # 停旋转
        self.rotationalCutModule.set_stops(rotate_servo_stop=True)
        time.sleep(1)
        self.rotationalCutModule.set_positions(cut_dn_stepper_pos=5, rpm=800, wait=True)
        time.sleep(0.2)
        self.rotationalCutModule.set_knife_distance(r=40, speed=600, wait=True)


    def vertical_process_x(self, distance=20.0, length=10.0, stop=False):
        v_servo_speed = 2500

        self.verticalCutModule.set_speeds(up_servo_speed=v_servo_speed)
        time.sleep(0.2)
        self.verticalCutModule.set_positions(up_stepper_pos=distance, rpm=6+100-50, wait=True)
        time.sleep(1)
        self.transmitModule.move(millimeter=length, speed=10+20+40)
        time.sleep(0.2)
        # self.transmit_cable(speed=speed, millimeter=length)

        if stop:
            self.verticalCutModule.set_stops(up_servo_stop=True)



    def transmit_cable(self, speed=100, millimeter=100.0):
        self.acq_angle_timer.stop()
        self.transmitModule.move(speed=speed, millimeter=millimeter)
        self.acq_angle_timer.start()


    def auto_process(self):
        """入口：防重入，启动后台加工线程"""
        if self._auto_process_running:
            return
        self._auto_process_running = True
        self._emergency_stop.clear()
        self.pushButton_auto_process.setEnabled(False)
        self.pushButton_auto_process.setText("加工中...")
        t = threading.Thread(target=self._auto_process_worker, daemon=True)
        t.start()

    def emergency_stop_all(self):
        """紧急停止所有电机"""
        self._emergency_stop.set()
        self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.verticalCutModule.set_stops(up_servo_stop=True)
        self.rotationalCutModule.set_stops(rotate_servo_stop=True)
        print("紧急停止！")

    def _check_stop(self):
        """检查是否需要紧急停止"""
        if self._emergency_stop.is_set():
            raise StopIteration()

    def _auto_process_worker(self):
        """后台线程执行体"""
        try:
            self.acq_angle_timer.stop()

            wire_type = self.comboBox_wire_type.currentText()
            if not wire_type or wire_type not in self.wire_params:
                print("请先选择有效的线缆类型！")
                return

            p = self.current_params

            fe_length = self.doubleSpinBox_fe.value() * 10
            cu_length = self.doubleSpinBox_cu.value() * 10
            wire_length = self.spinBox_wire.value() * 10

            # 设置左、中、右矫正步进电机、传送带步进电机初始位置
            self._check_stop()
            self.transmitModule.set_positions(
                lft_stepper_pos=p["lft_stepper_position"],
                mid_stepper_pos=p["mid_stepper_position"],
                rgt_stepper_pos=p["rgt_stepper_position"],
                trs_stepper_pos=p["trs_stepper_position"],
                wait=True
            )

            time.sleep(0.2)
            self._check_stop()
            self.verticalCutModule.set_positions(dn_stepper_pos=p["dn_stepper_position"], rpm=750, wait=True)
            time.sleep(0.2)

            # ========== 分段加工优化方案 ==========
            # 工序1: 环切线芯 + 纵切线芯
            # 工序2: 环切铜皮 + 纵切铜皮
            # 工序3: 环切铠装 + 纵切铠装
            # 工序4: 回原点

            # ========== 工序1: 环切线芯 ==========
            self._check_stop()
            self.transmitModule.move(millimeter=wire_length - 360, speed=TR_RAPID_SPEED)
            time.sleep(0.5)
            self._check_stop()
            self.rotate_process_x(up_stepper_pos=p["ro_up_stepper_position"], dn_stepper_pos=p["ro_dn_stepper_position_wire"])
            time.sleep(0.2)

            # ========== 工序1: 纵切线芯 ==========
            self._check_stop()
            self.verticalCutModule.set_positions(up_stepper_pos=p["ve_distance_wire"], rpm=VE_FEED_RPM, wait=True)
            time.sleep(1)
            self._check_stop()
            self.transmitModule.move(millimeter=wire_length, speed=TR_PROCESS_SPEED)
            time.sleep(0.2)
            self.verticalCutModule.set_stops(up_servo_stop=True)

            # ========== 工序2: 环切铜皮 ==========
            self._check_stop()
            self.transmitModule.move(millimeter=cu_length, speed=TR_MEDIUM_SPEED)
            time.sleep(0.5)
            self._check_stop()
            self.rotate_process_x(up_stepper_pos=p["ro_up_stepper_position"], dn_stepper_pos=p["ro_dn_stepper_position_cu"])
            time.sleep(0.2)

            # ========== 工序2: 纵切铜皮 ==========
            self._check_stop()
            self.verticalCutModule.set_positions(up_stepper_pos=p["ve_distance_cu"], rpm=VE_FEED_RPM, wait=True)
            time.sleep(1)
            self._check_stop()
            self.transmitModule.move(millimeter=cu_length, speed=TR_PROCESS_SPEED)
            time.sleep(0.2)
            self.verticalCutModule.set_stops(up_servo_stop=True)

            # ========== 工序3: 环切铠装 ==========
            self._check_stop()
            self.transmitModule.move(millimeter=fe_length, speed=TR_MEDIUM_SPEED)
            time.sleep(0.5)
            self._check_stop()
            self.rotate_process_x(up_stepper_pos=p["ro_up_stepper_position"], dn_stepper_pos=p["ro_dn_stepper_position_fe"])
            time.sleep(0.2)

            # ========== 工序3: 纵切铠装 ==========
            self._check_stop()
            self.verticalCutModule.set_positions(up_stepper_pos=p["ve_distance_fe"], rpm=VE_FEED_RPM, wait=True)
            time.sleep(1)
            self._check_stop()
            self.transmitModule.move(millimeter=fe_length, speed=TR_PROCESS_SPEED)
            time.sleep(0.2)
            self.verticalCutModule.set_stops(up_servo_stop=True)

            # ========== 工序4: 回原点 ==========
            self._check_stop()
            total_length = wire_length + cu_length + fe_length
            self.transmitModule.move(millimeter=RETURN_OFFSET - total_length, speed=TR_MEDIUM_SPEED)
            time.sleep(0.5)

            # ========== 收刀 ==========
            self._check_stop()
            self.verticalCutModule.set_positions(up_stepper_pos=5, rpm=500, wait=True)
            time.sleep(0.2)
            self._check_stop()
            self.transmitModule.move(millimeter=200, speed=400)
            time.sleep(0.5)
            self._check_stop()
            self.verticalCutModule.set_positions(dn_stepper_pos=10, rpm=400, wait=True)
            time.sleep(0.2)
            self._check_stop()
            self.transmitModule.set_positions(lft_stepper_pos=10, mid_stepper_pos=10,
                                              rgt_stepper_pos=10, trs_stepper_pos=10, wait=True)
            time.sleep(0.2)

            print("自动加工完成！")

        except StopIteration:
            print("加工已被紧急停止！")
        finally:
            self.acq_angle_timer.start()
            self._auto_process_running = False
            self.pushButton_auto_process.setEnabled(True)
            self.pushButton_auto_process.setText("自动加工")

    def _on_tab_changed(self, index):
        """切换到设备调试 tab 时暂停主轮询，避免串口竞争"""
        tab_text = self.tabWidget.tabText(index)
        if tab_text == "设备调试":
            self.acq_angle_timer.stop()
        else:
            if not self.acq_angle_timer.isActive() and not self._auto_process_running:
                self.acq_angle_timer.start(3000)



    def acq_info(self):
        al = self.transmitModule.get_angles()
        self.lineEdit_t_angle_1.setText(f'{al[0] / 90.0:.2f}mm({al[0]:.1f}°)')
        self.lineEdit_t_angle_2.setText(f'{al[3] / 138.5:.2f}mm({al[3]:.1f}°)')
        self.lineEdit_t_angle_3.setText(f'{al[1] / 90.0:.2f}mm({al[1]:.1f}°)')
        self.lineEdit_t_angle_4.setText(f'{al[2] / 90.0:.2f}mm({al[2]:.1f}°)')

        self.label_140.setText(f'PCNT:{al[4]}, {al[4] / 5720.23:.2f}mm')

        al = self.verticalCutModule.get_angles()
        self.lineEdit_v_angle_1.setText(f'{al[0] / 180.0:.2f}mm({al[0]:.1f}°)')
        self.lineEdit_v_angle_2.setText(f'{al[1] / 180.0:.2f}mm({al[1]:.1f}°)')

        al = self.rotationalCutModule.get_angles()
        self.lineEdit_r_angle_1.setText(f'{al[0] / 180.0:.2f}mm({al[0]:.1f}°)')
        self.lineEdit_r_angle_2.setText(f'{al[1] / 180.0:.2f}mm({al[1]:.1f}°)')

        sl = self.transmitModule.get_speeds()
        self.lineEdit_t_speed_1.setText(f'{sl[0]:.1f}')
        self.lineEdit_t_speed_2.setText(f'{sl[1]:.1f}')

        sl = self.verticalCutModule.get_speeds()
        self.lineEdit_v_speed_3.setText(f'{sl[0]:.1f}')

        sl = self.rotationalCutModule.get_speeds()
        self.lineEdit_r_speed_2.setText(f'{sl[0]:.1f}')


if __name__ == "__main__":
    app = QApplication(sys.argv)

    main_window = MainWindowV2()
    # main_window.showFullScreen()
    main_window.tabWidget.setCurrentIndex(2)
    main_window.show()

    sys.exit(app.exec_())
