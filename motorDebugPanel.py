import time
import struct
from datetime import datetime

import serial.tools.list_ports
from PyQt5.QtGui import QFont, QColor, QBrush
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                              QGroupBox, QLabel, QComboBox, QPushButton,
                              QTreeWidget, QTreeWidgetItem, QSpinBox,
                              QDoubleSpinBox, QTextEdit, QLineEdit, QSplitter,
                              QMessageBox, QApplication, QHeaderView)
from PyQt5.QtCore import Qt, QThread, pyqtSignal

from motorBase import ServoMotor, StepperMotor, Modbus485

# ========== 电机注册表 ==========
MOTOR_CONFIGS = [
    ("transmit", "传送模块 (TransmitModule)", "TR-UP SERVO",    "servo",   0x01),
    ("transmit", "传送模块 (TransmitModule)", "TR-DN SERVO",    "servo",   0x02),
    ("transmit", "传送模块 (TransmitModule)", "TR-LFT STEPPER", "stepper", 0x05),
    ("transmit", "传送模块 (TransmitModule)", "TR-MID STEPPER", "stepper", 0x07),
    ("transmit", "传送模块 (TransmitModule)", "TR-RGT STEPPER", "stepper", 0x0C),
    ("transmit", "传送模块 (TransmitModule)", "TR-TRS STEPPER", "stepper", 0x06),
    ("rotational", "环切模块 (RotationalCutModule)", "RO-RO SERVO",      "servo",   0x03),
    ("rotational", "环切模块 (RotationalCutModule)", "RO-CUT UP STEPPER", "stepper", 0x08),
    ("rotational", "环切模块 (RotationalCutModule)", "RO-CUT DN STEPPER", "stepper", 0x09),
    ("vertical", "纵切模块 (VerticalCutModule)", "VE-UP SERVO",   "servo",   0x04),
    ("vertical", "纵切模块 (VerticalCutModule)", "VE-UP STEPPER", "stepper", 0x0A),
    ("vertical", "纵切模块 (VerticalCutModule)", "VE-DN STEPPER", "stepper", 0x0B),
]

MODULE_KEYS = ["transmit", "rotational", "vertical"]

BAUD_RATES = ["9600", "14400", "19200", "38400", "57600", "115200"]

STYLE_TOUCH_BTN = """
    QPushButton {
        min-height: 48px; min-width: 80px; font-size: 13pt;
        padding: 6px 14px; border: 1px solid #aaa; border-radius: 6px;
        background-color: #f9f9f9;
    }
    QPushButton:hover { background-color: #e0e0e0; }
    QPushButton:pressed { background-color: #d0d0d0; }
"""

STYLE_STOP_BTN = """
    QPushButton {
        min-height: 48px; min-width: 80px; font-size: 13pt; font-weight: bold;
        padding: 6px 14px; border: 1px solid #c62828; border-radius: 6px;
        background-color: #ef5350; color: white;
    }
    QPushButton:hover { background-color: #e53935; }
    QPushButton:pressed { background-color: #c62828; }
"""

STYLE_EMERGENCY_BTN = """
    QPushButton {
        min-height: 56px; min-width: 160px; font-size: 15pt; font-weight: bold;
        padding: 8px 20px; border: 2px solid #b71c1c; border-radius: 8px;
        background-color: #d32f2f; color: white;
    }
    QPushButton:hover { background-color: #c62828; }
    QPushButton:pressed { background-color: #b71c1c; }
"""

STYLE_GROUP_BOX = """
    QGroupBox {
        font-size: 14pt; font-weight: bold; border: 2px solid #ccc;
        border-radius: 8px; margin-top: 12px; padding-top: 18px;
    }
    QGroupBox::title { subcontrol-origin: margin; left: 14px; padding: 0 6px; }
"""


def find_com_ports():
    """扫描可用串口，CH340 优先"""
    ch340 = []
    others = []
    for port in serial.tools.list_ports.comports():
        if 'CH340' in port.description:
            ch340.append(port.device)
        else:
            others.append(port.device)
    return ch340 + others


class _MotorStatusPoller(QThread):
    """后台线程：定时轮询已连接电机状态"""
    status_updated = pyqtSignal(str, str, object)  # name, icon_state, detail_dict

    def __init__(self, motor_instances, interval_ms=500):
        super().__init__()
        self._motors = motor_instances
        self._interval = interval_ms
        self._running = False

    def run(self):
        self._running = True
        while self._running:
            for name, motor in list(self._motors.items()):
                try:
                    if motor is None:
                        self.status_updated.emit(name, "disconnected", {})
                        continue
                    if isinstance(motor, ServoMotor):
                        speed = motor.get_speed()
                        pos = motor.get_abs_position()
                        detail = {"speed": speed, "position": pos}
                        icon = "running" if speed != 0 else "connected"
                        self.status_updated.emit(name, icon, detail)
                    elif isinstance(motor, StepperMotor):
                        angle = motor.get_angle()
                        current = motor.get_current()
                        state = motor.get_state()
                        detail = {"angle": angle, "current": current, "state": state}
                        self.status_updated.emit(name, "connected", detail)
                except Exception:
                    self.status_updated.emit(name, "error", {})
            self.msleep(self._interval)

    def stop(self):
        self._running = False


class MotorDebugPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._port = "COM3"
        self._baudrate = 19200
        self._motor_instances = {}   # name -> Motor
        self._tree_items = {}        # name -> QTreeWidgetItem
        self._poller = None
        self._init_ui()
        self._refresh_ports()

    # ==================== UI 构建 ====================

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(6)

        # ---- 顶部端口栏 ----
        top_bar = QHBoxLayout()
        top_bar.setSpacing(8)

        top_bar.addWidget(QLabel("COM 端口:"))
        self._combo_port = QComboBox()
        self._combo_port.setMinimumWidth(100)
        self._combo_port.setFont(QFont("微软雅黑", 12))
        top_bar.addWidget(self._combo_port)

        top_bar.addWidget(QLabel("波特率:"))
        self._combo_baud = QComboBox()
        self._combo_baud.addItems(BAUD_RATES)
        self._combo_baud.setCurrentText("19200")
        self._combo_baud.setFont(QFont("微软雅黑", 12))
        top_bar.addWidget(self._combo_baud)

        btn_refresh = QPushButton("刷新端口")
        btn_refresh.setStyleSheet(STYLE_TOUCH_BTN)
        btn_refresh.clicked.connect(self._refresh_ports)
        top_bar.addWidget(btn_refresh)

        btn_connect_all = QPushButton("全部连接")
        btn_connect_all.setStyleSheet(STYLE_TOUCH_BTN)
        btn_connect_all.clicked.connect(self._connect_all)
        top_bar.addWidget(btn_connect_all)

        btn_disconnect_all = QPushButton("全部断开")
        btn_disconnect_all.setStyleSheet(STYLE_TOUCH_BTN)
        btn_disconnect_all.clicked.connect(self._disconnect_all)
        top_bar.addWidget(btn_disconnect_all)

        top_bar.addStretch()
        main_layout.addLayout(top_bar)

        # ---- 主分栏 ----
        splitter = QSplitter(Qt.Horizontal)

        # ---- 左：电机树 ----
        self._motor_tree = QTreeWidget()
        self._motor_tree.setColumnCount(3)
        self._motor_tree.setHeaderLabels(["电机名称", "地址", "状态"])
        self._motor_tree.setFont(QFont("微软雅黑", 12))
        self._motor_tree.setMinimumWidth(320)
        self._motor_tree.setIconSize(self._motor_tree.iconSize().scaled(24, 24, Qt.KeepAspectRatio))
        header = self._motor_tree.header()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.Fixed)
        header.setSectionResizeMode(2, QHeaderView.Fixed)
        header.resizeSection(1, 60)
        header.resizeSection(2, 80)
        self._motor_tree.setStyleSheet("""
            QTreeWidget { font-size: 13pt; }
            QTreeWidget::item { padding: 6px 4px; min-height: 36px; }
        """)
        self._motor_tree.currentItemChanged.connect(self._on_motor_selected)
        self._build_motor_tree()
        splitter.addWidget(self._motor_tree)

        # ---- 右：控制面板 + 通信调试 ----
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(6)

        # 电机控制组
        self._grp_motor = QGroupBox("电机控制")
        self._grp_motor.setStyleSheet(STYLE_GROUP_BOX)
        grp_layout = QVBoxLayout(self._grp_motor)
        grp_layout.setSpacing(8)

        self._lbl_selected = QLabel("未选择电机")
        self._lbl_selected.setFont(QFont("微软雅黑", 14, QFont.Bold))
        self._lbl_selected.setStyleSheet("padding: 4px;")
        grp_layout.addWidget(self._lbl_selected)

        # 速度行
        speed_row = QHBoxLayout()
        speed_row.addWidget(QLabel("速度 (RPM):"))
        self._spin_speed = QSpinBox()
        self._spin_speed.setRange(-5000, 5000)
        self._spin_speed.setValue(0)
        self._spin_speed.setFont(QFont("微软雅黑", 13))
        self._spin_speed.setMinimumHeight(40)
        self._spin_speed.setMinimumWidth(100)
        speed_row.addWidget(self._spin_speed)
        self._btn_set_speed = QPushButton("设置速度")
        self._btn_set_speed.setStyleSheet(STYLE_TOUCH_BTN)
        self._btn_set_speed.clicked.connect(self._on_set_speed)
        speed_row.addWidget(self._btn_set_speed)
        self._btn_stop = QPushButton("停止")
        self._btn_stop.setStyleSheet(STYLE_STOP_BTN)
        self._btn_stop.clicked.connect(self._on_stop)
        speed_row.addWidget(self._btn_stop)
        self._btn_read_state = QPushButton("读取状态")
        self._btn_read_state.setStyleSheet(STYLE_TOUCH_BTN)
        self._btn_read_state.clicked.connect(self._on_read_state)
        speed_row.addWidget(self._btn_read_state)
        speed_row.addStretch()
        grp_layout.addLayout(speed_row)

        # 位置行（步进专用）
        pos_row = QHBoxLayout()
        pos_row.addWidget(QLabel("位置 (mm):"))
        self._spin_position = QDoubleSpinBox()
        self._spin_position.setRange(-9999.0, 9999.0)
        self._spin_position.setDecimals(2)
        self._spin_position.setSingleStep(0.1)
        self._spin_position.setFont(QFont("微软雅黑", 13))
        self._spin_position.setMinimumHeight(40)
        self._spin_position.setMinimumWidth(100)
        pos_row.addWidget(self._spin_position)
        self._btn_set_pos = QPushButton("设置位置")
        self._btn_set_pos.setStyleSheet(STYLE_TOUCH_BTN)
        self._btn_set_pos.clicked.connect(self._on_set_position)
        pos_row.addWidget(self._btn_set_pos)
        pos_row.addStretch()
        grp_layout.addLayout(pos_row)

        # 脉冲行（步进专用）
        pulse_row = QHBoxLayout()
        pulse_row.addWidget(QLabel("脉冲数:"))
        self._spin_pulse = QSpinBox()
        self._spin_pulse.setRange(-999999, 999999)
        self._spin_pulse.setFont(QFont("微软雅黑", 13))
        self._spin_pulse.setMinimumHeight(40)
        self._spin_pulse.setMinimumWidth(100)
        pulse_row.addWidget(self._spin_pulse)
        self._btn_set_pulse = QPushButton("设置脉冲")
        self._btn_set_pulse.setStyleSheet(STYLE_TOUCH_BTN)
        self._btn_set_pulse.clicked.connect(self._on_set_pulse)
        pulse_row.addWidget(self._btn_set_pulse)
        pulse_row.addStretch()
        grp_layout.addLayout(pulse_row)

        # 伺服/步进专用按钮行
        aux_row = QHBoxLayout()
        self._btn_enable = QPushButton("使能输出 (伺服)")
        self._btn_enable.setStyleSheet(STYLE_TOUCH_BTN)
        self._btn_enable.clicked.connect(self._on_enable_output)
        aux_row.addWidget(self._btn_enable)
        self._btn_homing = QPushButton("回零 (步进)")
        self._btn_homing.setStyleSheet(STYLE_TOUCH_BTN)
        self._btn_homing.clicked.connect(self._on_homing)
        aux_row.addWidget(self._btn_homing)
        aux_row.addStretch()
        grp_layout.addLayout(aux_row)

        self._btn_emergency = QPushButton("紧急停止全部")
        self._btn_emergency.setStyleSheet(STYLE_EMERGENCY_BTN)
        self._btn_emergency.clicked.connect(self._on_emergency_stop_all)
        grp_layout.addWidget(self._btn_emergency)

        # 状态显示区
        self._txt_status = QTextEdit()
        self._txt_status.setReadOnly(True)
        self._txt_status.setFont(QFont("Consolas", 11))
        self._txt_status.setMaximumHeight(100)
        self._txt_status.setPlaceholderText("电机状态信息…")
        grp_layout.addWidget(self._txt_status)

        right_layout.addWidget(self._grp_motor)

        # 原始指令调试组
        grp_raw = QGroupBox("原始指令调试")
        grp_raw.setStyleSheet(STYLE_GROUP_BOX)
        raw_layout = QVBoxLayout(grp_raw)
        raw_layout.setSpacing(6)

        raw_input_row = QHBoxLayout()
        raw_input_row.addWidget(QLabel("地址:"))
        self._spin_addr = QSpinBox()
        self._spin_addr.setRange(1, 255)
        self._spin_addr.setValue(1)
        self._spin_addr.setFont(QFont("微软雅黑", 13))
        self._spin_addr.setMinimumHeight(40)
        raw_input_row.addWidget(self._spin_addr)

        raw_input_row.addWidget(QLabel("数据 (Hex):"))
        self._edit_raw_cmd = QLineEdit()
        self._edit_raw_cmd.setPlaceholderText("01 06 00 02 00 64")
        self._edit_raw_cmd.setFont(QFont("Consolas", 12))
        self._edit_raw_cmd.setMinimumHeight(40)
        raw_input_row.addWidget(self._edit_raw_cmd)

        self._btn_send_raw = QPushButton("发送")
        self._btn_send_raw.setStyleSheet(STYLE_TOUCH_BTN)
        self._btn_send_raw.clicked.connect(self._on_send_raw)
        raw_input_row.addWidget(self._btn_send_raw)
        raw_layout.addLayout(raw_input_row)

        resp_row = QHBoxLayout()
        resp_row.addWidget(QLabel("响应:"))
        self._edit_response = QLineEdit()
        self._edit_response.setReadOnly(True)
        self._edit_response.setFont(QFont("Consolas", 12))
        self._edit_response.setMinimumHeight(40)
        self._edit_response.setPlaceholderText("发送指令后此处显示响应…")
        resp_row.addWidget(self._edit_response)
        raw_layout.addLayout(resp_row)

        right_layout.addWidget(grp_raw)

        # 通信日志组
        grp_log = QGroupBox("通信日志")
        grp_log.setStyleSheet(STYLE_GROUP_BOX)
        log_layout = QVBoxLayout(grp_log)
        log_layout.setSpacing(4)

        self._txt_log = QTextEdit()
        self._txt_log.setReadOnly(True)
        self._txt_log.setFont(QFont("Consolas", 10))
        self._txt_log.document().setMaximumBlockCount(500)
        self._txt_log.setPlaceholderText("通信日志将在此实时显示…")
        log_layout.addWidget(self._txt_log)

        btn_clear_log = QPushButton("清除日志")
        btn_clear_log.setStyleSheet(STYLE_TOUCH_BTN)
        btn_clear_log.clicked.connect(lambda: self._txt_log.clear())
        log_layout.addWidget(btn_clear_log)

        right_layout.addWidget(grp_log)

        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 5)

        main_layout.addWidget(splitter)
        self._update_controls_visibility()

    def _build_motor_tree(self):
        """按模块分组构建电机树"""
        self._motor_tree.clear()
        self._tree_items.clear()

        module_items = {}
        for mk in MODULE_KEYS:
            item = QTreeWidgetItem(self._motor_tree)
            item.setText(0, next(c[1] for c in MOTOR_CONFIGS if c[0] == mk))
            item.setFont(0, QFont("微软雅黑", 13, QFont.Bold))
            item.setFlags(item.flags() & ~Qt.ItemIsSelectable)
            item.setExpanded(True)
            module_items[mk] = item

        for mk, module_display, motor_name, motor_type, default_addr in MOTOR_CONFIGS:
            child = QTreeWidgetItem(module_items[mk])
            child.setText(0, motor_name)
            child.setText(1, f"0x{default_addr:02X}")
            child.setText(2, "未连接")
            child.setForeground(2, QBrush(QColor("#999")))
            child.setData(0, Qt.UserRole, {
                "name": motor_name,
                "type": motor_type,
                "module": mk,
                "default_addr": default_addr,
            })
            self._tree_items[motor_name] = child

    # ==================== 端口 & 连接 ====================

    def _refresh_ports(self):
        current = self._combo_port.currentText()
        self._combo_port.clear()
        ports = find_com_ports()
        if ports:
            self._combo_port.addItems(ports)
        else:
            self._combo_port.addItem("COM3")
        if current and self._combo_port.findText(current) >= 0:
            self._combo_port.setCurrentText(current)

    def _connect_all(self):
        port = self._combo_port.currentText()
        baud = int(self._combo_baud.currentText())
        self._port = port
        self._baudrate = baud

        count_ok = 0
        count_err = 0
        for _, _, motor_name, motor_type, default_addr in MOTOR_CONFIGS:
            if motor_name in self._motor_instances and self._motor_instances[motor_name] is not None:
                count_ok += 1
                continue
            try:
                addr_str = f"0x{default_addr:02X}"
                if motor_type == "servo":
                    motor = ServoMotor(motor_name, port, default_addr)
                else:
                    motor = StepperMotor(motor_name, port, default_addr)
                self._motor_instances[motor_name] = motor
                self._update_tree_item(motor_name, "已连接", "#4caf50")
                self._log(addr_str, f"✅ {motor_name} 连接成功")
                count_ok += 1
            except Exception as e:
                self._motor_instances[motor_name] = None
                self._update_tree_item(motor_name, "连接失败", "#f44336")
                self._log(f"0x{default_addr:02X}", f"❌ {motor_name} 连接失败: {e}")
                count_err += 1
            QApplication.processEvents()

        self._log("系统", f"全部连接完成 — 成功 {count_ok}, 失败 {count_err}")

        if count_ok > 0 and self._poller is None:
            self._start_poller()

    def _disconnect_all(self):
        for name in list(self._motor_instances.keys()):
            self._motor_instances[name] = None
            self._update_tree_item(name, "未连接", "#999")
        self._motor_instances.clear()
        if self._poller:
            self._poller.stop()
            self._poller.wait(2000)
            self._poller = None
        self._log("系统", "全部断开")

    # ==================== 单电机控制 ====================

    def _get_selected_motor(self):
        item = self._motor_tree.currentItem()
        if item is None:
            return None, None
        data = item.data(0, Qt.UserRole)
        if data is None:
            return None, None
        name = data["name"]
        motor = self._motor_instances.get(name)
        return motor, data

    def _on_motor_selected(self, current, previous):
        motor, data = self._get_selected_motor()
        if data is None:
            self._lbl_selected.setText("未选择电机")
            return
        type_label = "伺服电机" if data["type"] == "servo" else "步进电机"
        addr = data["default_addr"]
        connected = motor is not None
        status = "● 已连接" if connected else "○ 未连接"
        color = "#4caf50" if connected else "#999"
        self._lbl_selected.setText(f"{data['name']} [{type_label}] 地址 0x{addr:02X} {status}")
        self._lbl_selected.setStyleSheet(f"padding: 4px; color: {color};")
        self._update_controls_visibility()

    def _update_controls_visibility(self):
        _, data = self._get_selected_motor()
        is_stepper = data is not None and data["type"] == "stepper"
        is_servo = data is not None and data["type"] == "servo"

        self._spin_position.setVisible(is_stepper)
        self._btn_set_pos.setVisible(is_stepper)
        self._spin_pulse.setVisible(is_stepper)
        self._btn_set_pulse.setVisible(is_stepper)
        self._btn_homing.setVisible(is_stepper)
        self._btn_enable.setVisible(is_servo)

    def _check_motor(self, operation_name):
        motor, data = self._get_selected_motor()
        if motor is None or data is None:
            QMessageBox.warning(self, "提示", "请先在左侧树中选择一个已连接的电机")
            return None, None
        return motor, data

    def _on_set_speed(self):
        motor, data = self._check_motor("设置速度")
        if motor is None:
            return
        speed = self._spin_speed.value()
        try:
            motor.set_speed(speed)
            self._log(data["default_addr"], f"TX→ 设置速度: {speed} RPM", True)
        except Exception as e:
            self._log(data["default_addr"], f"❌ 设置速度失败: {e}", True)

    def _on_set_position(self):
        motor, data = self._check_motor("设置位置")
        if motor is None or not isinstance(motor, StepperMotor):
            QMessageBox.warning(self, "提示", "设置位置仅适用于步进电机")
            return
        mm = self._spin_position.value()
        rpm = 100
        try:
            motor.set_target_pos(mm=mm, rpm=rpm, abs_mode=1)
            self._log(data["default_addr"], f"TX→ 设置位置: {mm:.2f} mm", True)
        except Exception as e:
            self._log(data["default_addr"], f"❌ 设置位置失败: {e}", True)

    def _on_set_pulse(self):
        motor, data = self._check_motor("设置脉冲")
        if motor is None or not isinstance(motor, StepperMotor):
            QMessageBox.warning(self, "提示", "设置脉冲仅适用于步进电机")
            return
        pulse = self._spin_pulse.value()
        rpm = 100
        try:
            motor.set_pulse_cnt(pulse_count=pulse, rpm=rpm)
            self._log(data["default_addr"], f"TX→ 设置脉冲: {pulse}", True)
        except Exception as e:
            self._log(data["default_addr"], f"❌ 设置脉冲失败: {e}", True)

    def _on_stop(self):
        motor, data = self._check_motor("停止")
        if motor is None:
            return
        try:
            motor.set_stop()
            self._log(data["default_addr"], "TX→ 停止", True)
        except Exception as e:
            self._log(data["default_addr"], f"❌ 停止失败: {e}", True)

    def _on_read_state(self):
        motor, data = self._check_motor("读取状态")
        if motor is None:
            return
        try:
            lines = [f"=== {data['name']} 状态 ==="]
            if isinstance(motor, ServoMotor):
                speed = motor.get_speed()
                pos = motor.get_abs_position()
                lines.append(f"速度: {speed} RPM")
                lines.append(f"绝对位置: {pos}")
            elif isinstance(motor, StepperMotor):
                angle = motor.get_angle()
                current = motor.get_current()
                state = motor.get_state()
                state_labels = ["使能", "到位", "堵转", "堵转保护"]
                state_str = ", ".join(f"{sl}={v}" for sl, v in zip(state_labels, state))
                lines.append(f"角度: {angle:.2f}°")
                lines.append(f"电流: {current}")
                lines.append(f"状态: {state_str}")
            self._txt_status.setPlainText("\n".join(lines))
            self._log(data["default_addr"], "TX→ 读取状态 ✓", True)
        except Exception as e:
            self._txt_status.setPlainText(f"读取失败: {e}")
            self._log(data["default_addr"], f"❌ 读取状态失败: {e}", True)

    def _on_enable_output(self):
        motor, data = self._check_motor("使能输出")
        if motor is None or not isinstance(motor, ServoMotor):
            QMessageBox.warning(self, "提示", "使能输出仅适用于伺服电机")
            return
        try:
            motor.enable_output()
            self._log(data["default_addr"], "TX→ 使能输出", True)
        except Exception as e:
            self._log(data["default_addr"], f"❌ 使能输出失败: {e}", True)

    def _on_homing(self):
        motor, data = self._check_motor("回零")
        if motor is None or not isinstance(motor, StepperMotor):
            QMessageBox.warning(self, "提示", "回零仅适用于步进电机")
            return
        try:
            motor.homing()
            self._log(data["default_addr"], "TX→ 回零", True)
        except Exception as e:
            self._log(data["default_addr"], f"❌ 回零失败: {e}", True)

    def _on_emergency_stop_all(self):
        count = 0
        for name, motor in self._motor_instances.items():
            if motor is not None:
                try:
                    motor.set_stop()
                    count += 1
                except Exception:
                    pass
        self._log("广播", f"紧急停止全部 — 已停止 {count} 个电机")

    # ==================== 原始指令调试 ====================

    def _on_send_raw(self):
        port = self._combo_port.currentText()
        baud = int(self._combo_baud.currentText())
        addr = self._spin_addr.value()
        hex_str = self._edit_raw_cmd.text().strip()

        if not hex_str:
            QMessageBox.warning(self, "提示", "请输入十六进制指令数据")
            return

        try:
            cmd_bytes = bytes.fromhex(hex_str.replace(" ", ""))
        except ValueError:
            QMessageBox.warning(self, "提示", "无效的十六进制字符串\n示例: 01 06 00 02 00 64")
            return

        try:
            m485 = Modbus485(port, addr, baud)
            resp = m485.send_command(cmd_bytes)
            resp_hex = resp.hex(" ").upper() if resp else "(无响应/超时)"
            self._edit_response.setText(resp_hex)
            self._log(addr, f"TX→ {hex_str.upper()}", raw_addr=addr)
            self._log(addr, f"RX← {resp_hex}", raw_addr=addr)
        except Exception as e:
            self._edit_response.setText(f"错误: {e}")
            self._log(addr, f"❌ 发送失败: {e}")

    # ==================== 通信日志 ====================

    def _log(self, addr_hint, message, is_control=False, raw_addr=None):
        ts = datetime.now().strftime("%H:%M:%S.") + f"{datetime.now().microsecond // 1000:03d}"
        if isinstance(addr_hint, int):
            addr_hint = f"0x{addr_hint:02X}"
        elif isinstance(addr_hint, str) and not addr_hint.startswith("0x") and addr_hint.startswith(("TX", "RX", "✅", "❌", "紧急", "全部", "系统")):
            pass

        prefix = "[CTRL]" if is_control else "[RAW]"
        line = f"{ts} {prefix} [{addr_hint}] {message}"
        self._txt_log.append(line)

        sb = self._txt_log.verticalScrollBar()
        sb.setValue(sb.maximum())

    # ==================== 树节点更新 ====================

    def _update_tree_item(self, motor_name, status_text, color_hex):
        item = self._tree_items.get(motor_name)
        if item is None:
            return
        item.setText(2, status_text)
        item.setForeground(2, QBrush(QColor(color_hex)))

    # ==================== 状态轮询 ====================

    def _start_poller(self):
        self._poller = _MotorStatusPoller(self._motor_instances, interval_ms=500)
        self._poller.status_updated.connect(self._on_poller_update)
        self._poller.start()

    def _on_poller_update(self, name, icon_state, detail):
        color_map = {
            "connected": "#4caf50",
            "running": "#2196f3",
            "disconnected": "#999",
            "error": "#f44336",
        }
        state_text = {
            "connected": "已连接",
            "running": "运行中",
            "disconnected": "未连接",
            "error": "错误",
        }
        self._update_tree_item(name, state_text.get(icon_state, icon_state),
                               color_map.get(icon_state, "#999"))

        # 如果轮询的是当前选中电机，更新状态显示区
        motor, data = self._get_selected_motor()
        if data and data["name"] == name and detail:
            lines = [f"=== {name} (实时) ==="]
            for k, v in detail.items():
                if isinstance(v, float):
                    lines.append(f"{k}: {v:.2f}")
                elif isinstance(v, list):
                    lines.append(f"{k}: {v}")
                else:
                    lines.append(f"{k}: {v}")
            self._txt_status.setPlainText("\n".join(lines))


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    panel = MotorDebugPanel()
    panel.resize(1200, 800)
    panel.setWindowTitle("电机调试面板 - 独立测试")
    panel.show()
    sys.exit(app.exec_())
