import time
import serial.tools.list_ports
from PyQt5.QtGui import *
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QDialog, QFileDialog, QPushButton, QLabel
from PyQt5.QtCore import QTimer
import threading
import inspect
import sys

from ui.cableProcessMachineUIV2 import Ui_MainWindow
from cableProcessMachineModules import *
# from resources.res import *


# build cmd : pyinstaller.exe -w -F .\cableProcessMachine.py

# 5个伺服， 14个步进， 19个485接口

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


def get_variable_name(var):
    frame = inspect.currentframe()
    try:
        for name, value in frame.f_back.f_locals.items():
            if value is var:
                return name
    finally:
        del frame


class MainWindowV2(QMainWindow, Ui_MainWindow):

    def __init__(self):
        super(MainWindowV2, self).__init__()
        self.setupUi(self)

        self.layoutWidget5.raise_()

        com_ports = list_com_ports()
        if len(com_ports) > 0:
            self.lineEdit_port_99.setText(str(com_ports[0]))

        self.transmitModule = TransmitModule()
        self.fastenModule = FastenModule()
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
        #
        # self.pushButton_uni_port.clicked.connect(self.uni_port)
        # self.pushButton_connect_all.clicked.connect(self.connect_all)
        #
        # self.pushButton_auto_core_7_1.clicked.connect(self.before_auto_process_core_7)
        # self.pushButton_auto_core_7_2.clicked.connect(self.start_auto_process_core_7)

        # self.pushButton_auto_core_24_1.clicked.connect(self.before_auto_process_core_24)
        # self.pushButton_auto_core_24_2.clicked.connect(self.start_auto_process_core_24)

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

        # 模块
        if sender == self.pushButton_link_2:
            self.fastenModule.connect_motors(port=port, fst_1_up_addr=int(self.lineEdit_id_7.text()))
            self.fastenModule.connect_motors(port=port, fst_1_dn_addr=int(self.lineEdit_id_8.text()))
            self.fastenModule.connect_motors(port=port, fst_2_up_addr=int(self.lineEdit_id_9.text()))
            self.fastenModule.connect_motors(port=port, fst_2_dn_addr=int(self.lineEdit_id_10.text()))
            self.fastenModule.connect_motors(port=port, fst_3_up_addr=int(self.lineEdit_id_11.text()))
            self.fastenModule.connect_motors(port=port, fst_3_dn_addr=int(self.lineEdit_id_12.text()))

        # 环切模块
        if sender == self.pushButton_link_3:
            self.rotationalCutModule.connect_motors(port=port, rotate_servo_addr=int(self.lineEdit_id_13.text()))
            self.rotationalCutModule.connect_motors(port=port, cut_up_stepper_addr=int(self.lineEdit_id_14.text()))
            self.rotationalCutModule.connect_motors(port=port, cut_dn_stepper_addr=int(self.lineEdit_id_15.text()))

        # 纵切模块
        if sender == self.pushButton_link_4:
            text = self.lineEdit_id_18.text()
            x = int(self.lineEdit_id_18.text())
            self.verticalCutModule.connect_motors(port=port, up_servo_addr=int(self.lineEdit_id_16.text()))
            self.verticalCutModule.connect_motors(port=port, dn_servo_addr=int(self.lineEdit_id_17.text()))
            self.verticalCutModule.connect_motors(port=port, up_stepper_addr=int(self.lineEdit_id_18.text()))
            self.verticalCutModule.connect_motors(port=port, dn_stepper_addr=int(self.lineEdit_id_19.text()))

    def connect_all(self):
        self.pushButton_link_1.click()
        self.pushButton_link_2.click()
        self.pushButton_link_3.click()
        self.pushButton_link_4.click()

    def set_motor(self, event):
        sender = self.sender()
        print(f'Button {sender.text()} was clicked')

        # 传送模块
        # if sender == self.pushButton_set_t_1:
        #     speed = int(self.lineEdit_t_speed_3.text())
        #     self.transmitModule.set_speeds(up_servo_speed=speed)
        # if sender == self.pushButton_set_t_2:
        #     speed = int(self.lineEdit_t_speed_4.text())
        #     self.transmitModule.set_speeds(dn_servo_speed=speed)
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
            self.transmitModule.set_front(speed=200)
        elif sender == self.pushButton_set_t_8:
            self.transmitModule.set_back(speed=200)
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
            self.transmitModule.move(millimeter=100, speed=500)

        # 固定机构
        if sender == self.pushButton_set_f_1:
            pos = float(self.lineEdit_f_target_angle_1.text())
            self.fastenModule.set_positions(fst_1_up_pos=pos)
        elif sender == self.pushButton_set_f_2:
            pos = float(self.lineEdit_f_target_angle_2.text())
            self.fastenModule.set_positions(fst_1_dn_pos=pos)
        elif sender == self.pushButton_set_f_3:
            pos = float(self.lineEdit_f_target_angle_3.text())
            self.fastenModule.set_positions(fst_2_up_pos=pos)
        elif sender == self.pushButton_set_f_4:
            pos = float(self.lineEdit_f_target_angle_4.text())
            self.fastenModule.set_positions(fst_2_dn_pos=pos)
        elif sender == self.pushButton_set_f_5:
            pos = float(self.lineEdit_f_target_angle_5.text())
            self.fastenModule.set_positions(fst_3_up_pos=pos)
        elif sender == self.pushButton_set_f_6:
            pos = float(self.lineEdit_f_target_angle_6.text())
            self.fastenModule.set_positions(fst_3_dn_pos=pos)
        elif sender == self.pushButton_set_f_7:
            pos = 5
            self.fastenModule.set_positions(fst_1_up_pos=pos)
        elif sender == self.pushButton_set_f_8:
            pos = 5
            self.fastenModule.set_positions(fst_1_dn_pos=pos)
        elif sender == self.pushButton_set_f_9:
            pos = 5
            self.fastenModule.set_positions(fst_2_up_pos=pos)
        elif sender == self.pushButton_set_f_10:
            pos = 5
            self.fastenModule.set_positions(fst_2_dn_pos=pos)
        elif sender == self.pushButton_set_f_11:
            pos = 5
            self.fastenModule.set_positions(fst_3_up_pos=pos)
        elif sender == self.pushButton_set_f_12:
            pos = 5
            self.fastenModule.set_positions(fst_3_dn_pos=pos)
        elif sender == self.pushButton_set_f_13:
            pos = float(self.lineEdit_f_target_angle_7.text())
            self.fastenModule.set_up_level(pos)
        elif sender == self.pushButton_set_f_14:
            pos = 5
            self.fastenModule.set_up_level(pos)
        elif sender == self.pushButton_set_f_15:
            pos = float(self.lineEdit_f_target_angle_8.text())
            self.fastenModule.set_dn_level(pos)
        elif sender == self.pushButton_set_f_16:
            pos = 5
            self.fastenModule.set_dn_level(pos)

        # 纵切模块
        if sender == self.pushButton_set_v_1:
            speed = int(self.lineEdit_v_speed_1.text())
            self.verticalCutModule.set_speeds(up_servo_speed=speed)
        elif sender == self.pushButton_set_v_2:
            speed = int(self.lineEdit_v_speed_1.text())
            self.verticalCutModule.set_speeds(dn_servo_speed=speed)
        elif sender == self.pushButton_set_v_3:
            speed = int(self.lineEdit_v_speed_1.text())
            self.verticalCutModule.set_speeds(up_servo_speed=speed)
            speed = int(self.lineEdit_v_speed_1.text())
            self.verticalCutModule.set_speeds(dn_servo_speed=speed)
        elif sender == self.pushButton_set_v_4:
            self.verticalCutModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        elif sender == self.pushButton_set_v_5:
            pos = float(self.lineEdit_v_target_angle_1.text())
            self.verticalCutModule.set_positions(up_stepper_pos=pos)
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
        elif sender == self.pushButton_set_v_11:
            self.verticalCutModule.set_stops(dn_servo_stop=True)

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
            self.rotationalCutModule.set_positions(cut_up_stepper_pos=pos, rpm=20)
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
        dn_level = float(self.lineEdit_u_2.text())
        up_level = float(self.lineEdit_u_3.text())
        outer_diameter = float(self.lineEdit_u_4.text())
        outer_speed = int(self.lineEdit_u_5.text())
        inner_diameter = float(self.lineEdit_u_6.text())
        inner_speed = int(self.lineEdit_u_7.text())
        time_to_sleep = float(self.lineEdit_u_8.text())

        self.fastenModule.set_up_level(up_level)
        self.fastenModule.set_dn_level(dn_level)
        self.fastenModule.wait()

        self.rotationalCutModule.set_speeds(rotate_servo_speed)
        self.rotationalCutModule.set_knife_distance(r=outer_diameter, speed=outer_speed, wait=True)
        self.rotationalCutModule.set_knife_distance(r=inner_diameter, speed=inner_speed, wait=True)
        time.sleep(time_to_sleep)
        self.rotationalCutModule.set_stops(rotate_servo_stop=True)
        self.rotationalCutModule.set_knife_distance(r=30, speed=100, wait=True)
        self.rotationalCutModule.set_knife_distance(r=40, speed=100, wait=False)

        self.fastenModule.set_up_level(up_level - 10)
        self.fastenModule.set_dn_level(dn_level - 10)
        self.fastenModule.wait()

    def rotate_process_x(self, up_level=10.0, dn_level=10.0, outer_diameter=30.0, inner_diameter=25.0):
        rotate_servo_speed = 1200
        outer_speed = 100
        inner_speed = 25
        time_to_sleep = 3

        self.fastenModule.set_up_level(up_level, p1_enable=True, p2_enable=True, p3_enable=False)
        self.fastenModule.set_dn_level(dn_level, p1_enable=True, p2_enable=True, p3_enable=False)
        self.fastenModule.wait()

        self.rotationalCutModule.set_speeds(rotate_servo_speed)
        self.rotationalCutModule.set_knife_distance(r=outer_diameter, speed=outer_speed, wait=True)
        self.rotationalCutModule.set_knife_distance(r=inner_diameter, speed=inner_speed, wait=True)
        time.sleep(time_to_sleep)
        self.rotationalCutModule.set_stops(rotate_servo_stop=True)
        self.rotationalCutModule.set_knife_distance(r=30, speed=100, wait=True)
        self.rotationalCutModule.set_knife_distance(r=40, speed=100, wait=False)

        self.fastenModule.set_up_level(up_level - 10, p1_enable=True, p2_enable=True, p3_enable=False)
        # self.fastenModule.set_dn_level(dn_level - 10, p1_enable=True, p2_enable=True, p3_enable=False)
        self.fastenModule.wait()

    def vertical_process_x(self, up_level=10.0, dn_level=10.0, distance=20.0, length=10.0, speed=100, stop=False):
        v_servo_speed = 1800

        self.fastenModule.set_up_level(up_level, p1_enable=False, p2_enable=True, p3_enable=False)
        self.fastenModule.set_dn_level(dn_level, p1_enable=False, p2_enable=True, p3_enable=True)
        self.fastenModule.wait()

        self.verticalCutModule.set_speeds(up_servo_speed=v_servo_speed, dn_servo_speed=v_servo_speed)
        # self.verticalCutModule.set_knife_distance(25.0, rpm=100.0, wait=True)
        self.verticalCutModule.set_knife_distance(distance, rpm=10.0, wait=True)
        self.transmit_cable(speed=speed, millimeter=length)

        if stop:
            self.verticalCutModule.set_stops(up_servo_stop=True, dn_servo_stop=True)

    def transmit_cable(self, speed=100, millimeter=100.0):
        self.acq_angle_timer.stop()
        self.transmitModule.move(speed=speed, millimeter=millimeter)
        self.acq_angle_timer.start()

    def auto_process(self):
        wire_type = self.comboBox_wire_type.currentText()

        print(wire_type)

        fe_length = self.doubleSpinBox_fe.value() * 10.0  # mm
        cu_length = self.doubleSpinBox_cu.value() * 10.0
        no_length = self.doubleSpinBox_no.value() * 10.0
        wire_length = self.spinBox_wire.value() * 10.0

        wire_length = 300.0


        t_pos = 20
        outer_diameter = 22.0
        inner_diameter_1 = 12.0
        inner_diameter_2 = 13.5 + 0.3
        inner_diameter_3 = 16.5 + 0.3
        inner_diameter_4 = 25.0

        ro_up_level = 31.5
        ro_dn_level = 31.5

        ve_up_level = 31.5
        ve_dn_level = 31.5
        ve_distance_1 = 12.9
        ve_distance_2 = 12.0

        if wire_type == '7芯 4mm²线缆':
            t_pos = 21

            outer_diameter = 22.0
            inner_diameter_1 = 14.2
            inner_diameter_2 = 14.9
            inner_diameter_3 = 17.5

            ro_up_level = 25.0
            ro_dn_level = 30.0

            ve_up_level = 26.0
            ve_dn_level = 29.0
            ve_distance_1 = 14.2 - 1.0
            ve_distance_2 = 17.5
            ve_speed = 10.0
        else:
            return

        self.fastenModule.set_up_level(10)
        self.fastenModule.set_dn_level(10)
        self.transmitModule.set_positions(lft_stepper_pos=t_pos, mid_stepper_pos=t_pos, rgt_stepper_pos=t_pos, trs_stepper_pos=t_pos, wait=True)

        self.transmit_cable(millimeter=370, speed=400)
        self.fastenModule.set_dn_level(30.0, p1_enable=True, p2_enable=True, p3_enable=False)

        self.transmit_cable(millimeter=160, speed=400)
        self.fastenModule.set_dn_level(30.0, p1_enable=True, p2_enable=True, p3_enable=True)

        t_len = wire_length - 236.0

        self.transmit_cable(millimeter=t_len, speed=400)

        # 环切第一刀
        self.rotate_process_x(up_level=ro_up_level, dn_level=ro_dn_level, inner_diameter=inner_diameter_1, outer_diameter=outer_diameter)

        self.transmit_cable(millimeter=cu_length, speed=150)

        # 环切第二刀 切刀屏蔽层
        self.rotate_process_x(up_level=ro_up_level, dn_level=ro_dn_level, inner_diameter=inner_diameter_2, outer_diameter=outer_diameter)

        self.transmit_cable(millimeter=fe_length, speed=150)

        # 环切第三刀 切到铠
        self.rotate_process_x(up_level=ro_up_level, dn_level=ro_dn_level, inner_diameter=inner_diameter_3, outer_diameter=outer_diameter)

        # 准备开始纵切
        self.transmitModule.move(millimeter=-(fe_length + cu_length + t_len), speed=200)

        self.verticalCutModule.set_knife_distance(25.0, rpm=100.0, wait=True)

        self.vertical_process_x(up_level=ve_up_level, dn_level=ve_dn_level, distance=ve_distance_1, length=wire_length, speed=ve_speed, stop=False)

        self.vertical_process_x(up_level=ve_up_level, dn_level=ve_dn_level, distance=ve_distance_2, length=fe_length, speed=ve_speed * 5, stop=True)

        pos = 5
        self.transmitModule.set_positions(lft_stepper_pos=pos, mid_stepper_pos=pos, rgt_stepper_pos=pos, trs_stepper_pos=pos)
        self.fastenModule.set_up_level(pos)
        self.fastenModule.set_dn_level(pos)
        self.rotationalCutModule.set_knife_distance(40.0)
        self.verticalCutModule.set_knife_distance(40.0)


    # 准备阶段， 目标让中间固定机构夹住线，准备完成后可以开始第一次环切
    def before_auto_process_core_7(self):  # 7芯
        pos = 26
        self.transmitModule.set_positions(lft_stepper_pos=pos, mid_stepper_pos=pos, rgt_stepper_pos=pos,
                                          trs_stepper_pos=15)
        self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.fastenModule.set_up_level(20)
        self.fastenModule.set_dn_level(20)
        self.rotationalCutModule.set_positions(cut_up_stepper_pos=5, cut_dn_stepper_pos=5)
        self.verticalCutModule.set_knife_distance(distance=40, rpm=50, wait=True)

        time.sleep(5)

        # 送线 58cm
        self.transmitModule.set_front(speed=250, millimeter=600)

        # 接住右端线缆
        self.transmitModule.set_positions(rgt_stepper_pos=pos, wait=True)

        self.start_auto_process_core_7()

    def start_auto_process_core_7(self):  # 24芯
        t = threading.Thread(target=self.auto_process_core_7)
        t.start()

    def auto_process_core_7(self):  # 24芯
        # self.pushButton_start_auto_process_1.setEnabled(False)

        v_servo_speed = 2000

        print('正在切第一刀')
        # 切第一刀 深度 15.2 切到内护套
        inner_diameter = 15.0
        outer_diameter = 22.0
        self.rotate_process_x(up_level=27.5, dn_level=27, inner_diameter=inner_diameter, outer_diameter=outer_diameter)

        print('正在进线')
        # 送线 10cm
        self.transmitModule.set_front(speed=120, millimeter=100)

        print('正在切第二刀')
        # 切第二刀 深度 16.7 切断铠,切到内护套
        inner_diameter = 16.0
        outer_diameter = 22.0
        self.rotate_process_x(up_level=27.5, dn_level=27, inner_diameter=inner_diameter, outer_diameter=outer_diameter)

        print('正在进线')
        # 送线 3cm
        self.transmitModule.set_front(speed=100, millimeter=30)

        print('正在切第三刀')
        # 切第三刀 切到屏蔽层
        inner_diameter = 17.0
        outer_diameter = 22.0
        self.rotate_process_x(up_level=27.5, dn_level=27, inner_diameter=inner_diameter, outer_diameter=outer_diameter)

        print('正在进线')
        # 送线 3cm
        self.transmitModule.set_front(speed=100, millimeter=30)

        print('正在切第四刀')
        # 切第四刀 保留铠
        inner_diameter = 19.5
        outer_diameter = 22
        self.rotate_process_x(up_level=27.5, dn_level=27, inner_diameter=inner_diameter, outer_diameter=outer_diameter)

        print('正在进线')
        # 环切切刀到纵切切刀距离 236mm - 已经送线的距离 --------------------------------------------------------------
        trs = 236 - 100 - 30 - 30
        if trs > 0:
            self.transmitModule.set_front(speed=100, millimeter=trs)
        else:
            self.transmitModule.set_back(speed=100, millimeter=trs)

        print('正在纵切第一刀')
        # 纵切第一刀 18.8, 保留铠
        self.verticalCutModule.set_knife_distance(22, rpm=60, wait=True)
        distance = 18.9 - 0.5
        self.verticalCutModule.set_speeds(up_servo_speed=v_servo_speed, dn_servo_speed=v_servo_speed)
        self.verticalCutModule.set_knife_distance(distance, rpm=20, wait=True)

        print('正在送线')
        self.transmitModule.set_front(speed=100, millimeter=100)

        print('正在纵切第二刀')
        # 纵切第二刀 18， 去掉铠
        distance = 18 - 1
        self.verticalCutModule.set_speeds(up_servo_speed=v_servo_speed, dn_servo_speed=v_servo_speed)
        self.verticalCutModule.set_knife_distance(distance, rpm=20, wait=True)

        print('正在退线')
        # 回线 10 cm
        self.transmitModule.set_back(speed=10, millimeter=80)

        print('正在纵切第二刀')
        # 纵切第二刀 18， 去掉铠
        distance = 15.8 - 0.5
        self.verticalCutModule.set_speeds(up_servo_speed=v_servo_speed, dn_servo_speed=v_servo_speed)
        self.verticalCutModule.set_knife_distance(distance, rpm=20, wait=True)

        self.transmitModule.set_back(speed=10, millimeter=50)

        print('停止运行')
        self.verticalCutModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.verticalCutModule.set_knife_distance(30)
        self.transmitModule.set_back(speed=200, millimeter=350)

        # self.pushButton_start_auto_process_1.setEnabled(True)

        return 0

    def before_auto_process_core_24(self):  # 24芯
        pos = 20
        self.transmitModule.set_positions(lft_stepper_pos=pos, mid_stepper_pos=pos, rgt_stepper_pos=pos,
                                          trs_stepper_pos=pos)
        self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.fastenModule.set_up_level(10)
        self.fastenModule.set_dn_level(20, p2_enable=False, p3_enable=False)
        self.rotationalCutModule.set_positions(cut_up_stepper_pos=5, cut_dn_stepper_pos=5)

        self.verticalCutModule.set_knife_distance(distance=50, rpm=100, wait=True)
        self.rotationalCutModule.set_knife_distance(r=50, speed=100, wait=True)

        self.transmitModule.set_positions(lft_stepper_pos=pos, mid_stepper_pos=pos, rgt_stepper_pos=pos,
                                          trs_stepper_pos=pos, wait=True)

        # 送线
        self.transmit_cable(speed=400, millimeter=500)

        self.fastenModule.set_dn_level(30, p3_enable=False)

        # //
        self.start_auto_process_core_24()

    def start_auto_process_core_24(self):  # 24芯
        t = threading.Thread(target=self.auto_process_core_24)
        t.start()

    def auto_process_core_24(self):  # 24芯
        self.pushButton_auto_core_24_2.setEnabled(False)

        v_servo_speed = 2000
        start_position = self.transmitModule.get_position()

        print('正在切第一刀')
        # 切第一刀 几乎切透内护套
        inner_diameter = 15.0
        outer_diameter = 22.0
        self.rotate_process_x(up_level=27, dn_level=30, inner_diameter=inner_diameter, outer_diameter=outer_diameter)

        print('正在进线')
        # 送线 10cm
        self.transmit_cable(speed=400, millimeter=100)

        print('正在切第二刀')
        # 切第二刀 几乎切透内护套
        inner_diameter = 15.0
        outer_diameter = 22.0
        self.rotate_process_x(up_level=27, dn_level=30, inner_diameter=inner_diameter, outer_diameter=outer_diameter)

        print('正在进线')
        # 送线 3cm
        self.transmit_cable(speed=400, millimeter=30)

        print('正在切第三刀')
        # 切第三刀 切到屏蔽层
        inner_diameter = 16.0
        outer_diameter = 22.0
        self.rotate_process_x(up_level=27, dn_level=30, inner_diameter=inner_diameter, outer_diameter=outer_diameter)

        print('正在进线')
        # 送线 3cm
        self.transmit_cable(speed=400, millimeter=30)
        self.fastenModule.set_dn_level(30)

        print('正在切第四刀')
        # 切第四刀 保留铠
        inner_diameter = 19.3
        outer_diameter = 22
        self.rotate_process_x(up_level=27, dn_level=30, inner_diameter=inner_diameter, outer_diameter=outer_diameter)

        print('正在进线')
        # 环切切刀到纵切切刀距离 236mm - 已经送线的距离 --------------------------------------------------------------
        current_position = self.transmitModule.get_position()
        trs = 236 - (current_position - start_position)
        self.transmit_cable(speed=400, millimeter=trs)

        self.verticalCutModule.set_knife_distance(24, rpm=120, wait=True)

        print('正在纵切第一刀')
        # 纵切第一刀 18.8, 保留铠
        distance = 16.0
        self.vertical_process_x(27, 29, distance, 100, speed=100, stop=False)

        print('正在纵切第二刀')
        distance = 17.0
        self.vertical_process_x(27, 29, distance, 30, speed=100, stop=False)

        print('正在纵切第三刀')
        distance = 18.4
        self.vertical_process_x(27, 29, distance, 30, speed=100, stop=True)

        self.verticalCutModule.set_knife_distance(distance=50, rpm=100)
        self.fastenModule.set_up_level(10)
        self.fastenModule.set_dn_level(10)

        self.pushButton_auto_core_24_2.setEnabled(True)

        return 0

    def acq_info(self):
        al = self.transmitModule.get_angles()
        self.lineEdit_t_angle_1.setText(f'{al[0] / 90.0:.2f}mm({al[0]:.1f}°)')
        self.lineEdit_t_angle_2.setText(f'{al[3] / 138.5:.2f}mm({al[3]:.1f}°)')
        self.lineEdit_t_angle_3.setText(f'{al[1] / 90.0:.2f}mm({al[1]:.1f}°)')
        self.lineEdit_t_angle_4.setText(f'{al[2] / 90.0:.2f}mm({al[2]:.1f}°)')

        self.label_140.setText(f'PCNT:{al[4]}, {al[4] / 5720.23:.2f}mm')

        al = self.fastenModule.get_angles()
        self.lineEdit_f_angle_1.setText(f'{al[0] / 180.0:.2f}mm({al[0]:.1f}°)')
        self.lineEdit_f_angle_2.setText(f'{al[1] / 180.0:.2f}mm({al[1]:.1f}°)')
        self.lineEdit_f_angle_3.setText(f'{al[2] / 180.0:.2f}mm({al[2]:.1f}°)')
        self.lineEdit_f_angle_4.setText(f'{al[3] / 180.0:.2f}mm({al[3]:.1f}°)')
        self.lineEdit_f_angle_5.setText(f'{al[4] / 180.0:.2f}mm({al[4]:.1f}°)')
        self.lineEdit_f_angle_6.setText(f'{al[5] / 180.0:.2f}mm({al[5]:.1f}°)')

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
        self.lineEdit_v_speed_4.setText(f'{sl[1]:.1f}')

        sl = self.rotationalCutModule.get_speeds()
        self.lineEdit_r_speed_2.setText(f'{sl[0]:.1f}')


if __name__ == "__main__":
    app = QApplication(sys.argv)

    main_window = MainWindowV2()
    # main_window.showFullScreen()
    main_window.tabWidget.setCurrentIndex(2)
    main_window.show()

    sys.exit(app.exec_())
