import time

from PyQt5.QtGui import *
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QDialog, QFileDialog, QPushButton, QLabel
from PyQt5.QtCore import QTimer
import threading
import sys

from ui.cutModuleTest import Ui_MainWindow
from cpmmV1 import *
import inspect

# build cmd : pyinstaller.exe -w -F .\cableUnwrapMachine.py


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

        self.verticalCutModule = VerticalCutModule()
        self.rotationalCutModule = RotationalCutModule()
        self.transmitModule = TransmitModule()
        self.unwrapModule = UnwrapModule()

        self.acq_angle_timer = QTimer(self)
        self.acq_angle_timer.setInterval(3000)
        self.acq_angle_timer.timeout.connect(self.acq_info)
        self.acq_angle_timer.start()

        # 连接电机设备
        self.pushButton_link_1.clicked.connect(self.connect_motor)
        self.pushButton_link_2.clicked.connect(self.connect_motor)
        self.pushButton_link_3.clicked.connect(self.connect_motor)
        self.pushButton_link_4.clicked.connect(self.connect_motor)
        self.pushButton_link_5.clicked.connect(self.connect_motor)
        self.pushButton_link_6.clicked.connect(self.connect_motor)
        self.pushButton_link_7.clicked.connect(self.connect_motor)
        self.pushButton_link_8.clicked.connect(self.connect_motor)
        self.pushButton_link_9.clicked.connect(self.connect_motor)
        self.pushButton_link_10.clicked.connect(self.connect_motor)
        self.pushButton_link_11.clicked.connect(self.connect_motor)
        self.pushButton_link_12.clicked.connect(self.connect_motor)
        self.pushButton_link_13.clicked.connect(self.connect_motor)
        self.pushButton_link_14.clicked.connect(self.connect_motor)
        self.pushButton_link_15.clicked.connect(self.connect_motor)
        self.pushButton_link_16.clicked.connect(self.connect_motor)
        self.pushButton_link_17.clicked.connect(self.connect_motor)
        self.pushButton_link_18.clicked.connect(self.connect_motor)
        self.pushButton_link_19.clicked.connect(self.connect_motor)
        self.pushButton_link_20.clicked.connect(self.connect_motor)

        # 设置停止按钮
        self.pushButton_stop_1.clicked.connect(self.stop_motor)
        self.pushButton_stop_2.clicked.connect(self.stop_motor)
        self.pushButton_stop_3.clicked.connect(self.stop_motor)
        self.pushButton_stop_4.clicked.connect(self.stop_motor)
        self.pushButton_stop_5.clicked.connect(self.stop_motor)
        self.pushButton_stop_6.clicked.connect(self.stop_motor)
        self.pushButton_stop_7.clicked.connect(self.stop_motor)
        self.pushButton_stop_8.clicked.connect(self.stop_motor)
        self.pushButton_stop_two_servo_1.clicked.connect(self.stop_motor)
        self.pushButton_stop_two_servo_2.clicked.connect(self.stop_motor)
        self.pushButton_stop_two_servo_3.clicked.connect(self.stop_motor)

        # 设置电机速度
        self.pushButton_set_speed_1.clicked.connect(self.set_motor)
        self.pushButton_set_speed_2.clicked.connect(self.set_motor)
        self.pushButton_set_speed_3.clicked.connect(self.set_motor)
        self.pushButton_set_speed_4.clicked.connect(self.set_motor)
        self.pushButton_set_speed_5.clicked.connect(self.set_motor)
        self.pushButton_set_speed_6.clicked.connect(self.set_motor)
        self.pushButton_set_speed_7.clicked.connect(self.set_motor)
        self.pushButton_front_1.clicked.connect(self.set_motor)
        self.pushButton_back_1.clicked.connect(self.set_motor)

        for name in self.__dict__:
            if 'set_pos' in name and isinstance(self.__dict__[name], QPushButton):
                self.__dict__[name].clicked.connect(self.set_motor)

        # self.pushButton_set_pos_1.clicked.connect(self.set_motor)

        self.pushButton_start_two_servo_1.clicked.connect(self.set_motor)
        self.pushButton_start_two_servo_2.clicked.connect(self.set_motor)
        self.pushButton_start_two_servo_3.clicked.connect(self.set_motor)
        self.pushButton_start_two_servo_4.clicked.connect(self.set_motor)
        self.pushButton_start_two_servo_5.clicked.connect(self.set_motor)
        self.pushButton_start_two_servo_6.clicked.connect(self.set_motor)
        self.pushButton_start_two_stepper_1.clicked.connect(self.set_motor)
        self.pushButton_start_two_stepper_2.clicked.connect(self.set_motor)
        self.pushButton_start_two_stepper_3.clicked.connect(self.set_motor)
        self.pushButton_front_sync_1.clicked.connect(self.set_motor)
        self.pushButton_front_sync_2.clicked.connect(self.set_motor)
        self.pushButton_sync.clicked.connect(self.set_motor)
        self.pushButton_homing.clicked.connect(self.set_motor)

        self.pushButton_process_u_1.clicked.connect(self.set_motor)

        self.pushButton_uni_port.clicked.connect(self.uni_port)
        self.pushButton_connect_all.clicked.connect(self.connect_all)

        self.pushButton_start_auto_process_1.clicked.connect(self.start_auto_process_type_1)
        self.pushButton_start_auto_process_2.clicked.connect(self.start_auto_process_type_2)
        self.pushButton_prepare_auto_process_1.clicked.connect(self.before_auto_process_type_1)
        self.pushButton_prepare_auto_process_2.clicked.connect(self.before_auto_process_type_2)

        self.pushButton_start_auto_process_3.clicked.connect(self.auto_process_3)

    def start_auto_process_type_1(self):  # 24芯
        t = threading.Thread(target=self.auto_process_type_1)
        t.start()

    def before_auto_process_type_1(self):  # 24芯
        self.transmitModule.set_positions(lft_stepper_pos=31.0, trs_stepper_pos=32.0, mid_stepper_pos=31.0,
                                          rgt_stepper_pos=10.0)
        self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.unwrapModule.set_positions(fst_up_stepper_pos=30, fst_dn_stepper_pos=30)
        self.verticalCutModule.set_knife_distance(distance=50, rpm=50, wait=True)

        time.sleep(5)

        # 送线 58cm
        self.transmitModule.set_front(speed=100, millimeter=600)

        # 接住右端线缆
        self.transmitModule.set_positions(rgt_stepper_pos=31.5, wait=True)

        self.transmitModule.set_front(speed=100, millimeter=200 + 0)

    def auto_process_type_1(self):  # 24芯
        self.pushButton_start_auto_process_1.setEnabled(False)

        # inner_diameter = 15.2 + 0.05
        # outer_diameter = 22
        # fst_up_pos = 54
        # fst_dn_pos = 53
        # self.unwrapModule.set_positions(fst_up_stepper_pos=fst_up_pos, fst_dn_stepper_pos=fst_dn_pos, wait=True)
        # self.unwrapModule.set_speeds(rotate_servo_speed=1800)
        # self.unwrapModule.set_knife_distance(r=outer_diameter, speed=100, wait=True)
        # self.unwrapModule.set_knife_distance(r=inner_diameter, speed=25, wait=True)
        # time.sleep(3)
        # self.unwrapModule.set_stops(rotate_servo_stop=True)
        #
        # self.unwrapModule.set_positions(fst_up_stepper_pos=35, fst_dn_stepper_pos=35, wait=True)
        # self.transmitModule.set_positions(trs_stepper_pos=34.5, wait=True)
        # self.transmitModule.set_back(speed=50, millimeter=50)
        # self.transmitModule.set_positions(trs_stepper_pos=32, wait=False)
        # self.unwrapModule.set_knife_distance(35, wait=True)
        # self.transmitModule.set_front(speed=50, millimeter=50)
        # return

        print('正在切第一刀')
        # 切第一刀 深度 15.2 切到屏蔽层
        inner_diameter = 15.2 + 0.05 - 1.6
        outer_diameter = 22
        self.unwrapModule.cut_once(fst_up_pos=54, fst_dn_pos=53, outer_diameter=outer_diameter,
                                   inner_diameter=inner_diameter)
        # return
        print('正在送线')
        # 送线 10cm
        self.transmitModule.set_front(speed=100, millimeter=80)

        print('正在切第二刀')
        # 切第二刀 深度 16.7 切断铠,切到内护套
        inner_diameter = 16.5 - 1
        outer_diameter = 22
        self.unwrapModule.cut_once(fst_up_pos=54, fst_dn_pos=53, outer_diameter=outer_diameter,
                                   inner_diameter=inner_diameter)

        print('正在送线')
        # 送线 5cm
        self.transmitModule.set_front(speed=100, millimeter=50)

        print('正在切第四刀')
        # 切第四刀 深度 17.8 保留铠
        inner_diameter = 17.8 + 0.15 - 0.5
        outer_diameter = 22
        self.unwrapModule.cut_once(fst_up_pos=54, fst_dn_pos=53, outer_diameter=outer_diameter,
                                   inner_diameter=inner_diameter)

        print('正在退线')
        # 回线 23cm // 环切到纵切的距离
        self.transmitModule.set_back(speed=100, millimeter=230)

        print('正在纵切第一刀')
        # 纵切第一刀 18.8, 保留铠
        self.verticalCutModule.set_knife_distance(22, rpm=60, wait=True)
        distance = 18.9 - 0.5
        self.verticalCutModule.set_speeds(up_servo_speed=2500, dn_servo_speed=2500)
        self.verticalCutModule.set_knife_distance(distance, rpm=20, wait=True)

        print('正在退线')
        # 回线 5cm
        self.transmitModule.set_back(speed=50, millimeter=50)

        print('正在纵切第二刀')
        # 纵切第二刀 18， 去掉铠
        distance = 18 - 1
        self.verticalCutModule.set_speeds(up_servo_speed=2500, dn_servo_speed=2500)
        self.verticalCutModule.set_knife_distance(distance, rpm=20, wait=True)

        print('正在退线')
        # 回线 10 cm
        self.transmitModule.set_back(speed=10, millimeter=80)

        print('正在纵切第二刀')
        # 纵切第二刀 18， 去掉铠
        distance = 15.8 - 0.5
        self.verticalCutModule.set_speeds(up_servo_speed=2500, dn_servo_speed=2500)
        self.verticalCutModule.set_knife_distance(distance, rpm=20, wait=True)

        self.transmitModule.set_back(speed=10, millimeter=50)

        print('停止运行')
        self.verticalCutModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.verticalCutModule.set_knife_distance(30)
        self.transmitModule.set_back(speed=200, millimeter=350)

        self.pushButton_start_auto_process_1.setEnabled(True)

        return 0

    def start_auto_process_type_2(self):
        t = threading.Thread(target=self.auto_process_type_2)
        t.start()

    def before_auto_process_type_2(self):
        self.transmitModule.set_positions(lft_stepper_pos=33.5, trs_stepper_pos=34.0, mid_stepper_pos=33.5,
                                          rgt_stepper_pos=20.0)
        self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.unwrapModule.set_positions(fst_up_stepper_pos=30, fst_dn_stepper_pos=30)
        self.verticalCutModule.set_knife_distance(distance=30, rpm=30, wait=True)

    def auto_process_type_2(self):
        length1 = 150  # 150
        length2 = 0
        length3 = 30
        length4 = 30

        self.pushButton_start_auto_process_2.setEnabled(False)
        print('正在送线')
        # 送线 58cm
        self.transmitModule.set_front(speed=250, millimeter=580)

        # 接住右端线缆
        self.transmitModule.set_positions(rgt_stepper_pos=33.6, wait=True)

        print('正在送线')
        # 送线 30cm
        # self.transmitModule.set_front(speed=250, millimeter=300)
        self.transmitModule.set_front(speed=200, millimeter=300)

        print('正在切第一刀')
        # 切第一刀 深度 9.7, 切透内护套
        inner_diameter = 9.7
        outer_diameter = 16.5
        self.unwrapModule.cut_once(fst_up_pos=56, fst_dn_pos=55, outer_diameter=outer_diameter,
                                   inner_diameter=inner_diameter)

        print('正在送线')
        # 送线 15cm， 这部分之后是内护套
        self.transmitModule.set_front(speed=100, millimeter=length1)

        print('正在切第二刀')
        # 切第二刀 深度 10.7, 切到内护套，切破屏蔽层
        inner_diameter = 10.7
        outer_diameter = 16.5
        self.unwrapModule.cut_once(fst_up_pos=56, fst_dn_pos=55, outer_diameter=outer_diameter,
                                   inner_diameter=inner_diameter)

        if length2 > 0:
            print('正在送线')
            # 送线 15cm， 这部分之后是内护套
            self.transmitModule.set_front(speed=100, millimeter=length2)

            print('正在切第三刀')
            # 切第二刀 深度 10.7, 切到内护套，切破屏蔽层
            inner_diameter = 10.7
            outer_diameter = 16.5
            self.unwrapModule.cut_once(fst_up_pos=56, fst_dn_pos=55, outer_diameter=outer_diameter,
                                       inner_diameter=inner_diameter)

        print('正在送线')
        # 送线 3cm
        self.transmitModule.set_front(speed=100, millimeter=length3)

        print('正在切第四刀')
        # 切第四刀 深度 11.6, 切到屏蔽层，未切透
        inner_diameter = 11.6
        outer_diameter = 16.5
        self.unwrapModule.cut_once(fst_up_pos=56, fst_dn_pos=55, outer_diameter=outer_diameter,
                                   inner_diameter=inner_diameter)

        print('正在送线')
        # 送线 3cm
        self.transmitModule.set_front(speed=100, millimeter=length4)

        print('正在切第五刀')
        # 切第五刀 深度 15.0, 切到铠，没切破
        inner_diameter = 15.0
        outer_diameter = 16.5
        self.unwrapModule.cut_once(fst_up_pos=56, fst_dn_pos=55, outer_diameter=outer_diameter,
                                   inner_diameter=inner_diameter)

        self.unwrapModule.set_knife_distance(r=50, wait=True)
        # self.unwrapModule.set_positions(fst_up_stepper_pos=35, fst_dn_stepper_pos=55)

        print('正在退线')
        # 回线 23cm // 环切到纵切的距离
        self.transmitModule.set_back(speed=100, millimeter=233)

        print('正在纵切第一刀')
        # 纵切第一刀 15.8， 切到铠，没切破
        distance = 15.8
        self.verticalCutModule.set_speeds(up_servo_speed=2500, dn_servo_speed=2500)
        self.verticalCutModule.set_knife_distance(distance, rpm=20, wait=True)

        print('正在退线')
        # 回线 3cm
        self.transmitModule.set_back(speed=25, millimeter=length4)

        print('正在纵切第二刀')
        # 纵切第一刀 12.0， 切到屏蔽层，未切透
        distance = 12.0
        self.verticalCutModule.set_speeds(up_servo_speed=2500, dn_servo_speed=2500)
        self.verticalCutModule.set_knife_distance(distance, rpm=5, wait=True)

        print('正在退线')
        self.transmitModule.set_back(speed=25, millimeter=length3)

        print('正在纵切第二刀')
        # 纵切第一刀 10.6 切到内护套，切破屏蔽层
        distance = 10.6
        self.verticalCutModule.set_speeds(up_servo_speed=2500, dn_servo_speed=2500)
        self.verticalCutModule.set_knife_distance(distance, rpm=5, wait=True)

        print('正在退线')
        self.transmitModule.set_back(speed=10, millimeter=length2 + length1)

        # self.transmitModule.set_back(speed=10, millimeter=100)
        # self.verticalCutModule.set_knife_distance(10, rpm=5, wait=True)
        # self.transmitModule.set_front(speed=10, millimeter=100)
        # self.verticalCutModule.set_knife_distance(9, rpm=5, wait=True)
        # self.transmitModule.set_back(speed=10, millimeter=100)

        print('停止运行')
        self.verticalCutModule.set_knife_distance(30)
        self.verticalCutModule.set_stops(up_servo_stop=True, dn_servo_stop=True)
        self.transmitModule.set_back(speed=200, transmit_time=30)

        self.pushButton_start_auto_process_2.setEnabled(True)

    def auto_process_3(self):
        inner_diameter = 15.2 + 0.05
        outer_diameter = 22
        fst_up_pos = 54
        fst_dn_pos = 53
        self.unwrapModule.set_positions(fst_up_stepper_pos=fst_up_pos, fst_dn_stepper_pos=fst_dn_pos, wait=True)
        self.unwrapModule.set_speeds(rotate_servo_speed=1800)
        self.unwrapModule.set_knife_distance(r=outer_diameter, speed=100, wait=True)
        self.unwrapModule.set_knife_distance(r=inner_diameter, speed=25, wait=True)
        time.sleep(3)
        self.unwrapModule.set_stops(rotate_servo_stop=True)

        self.transmitModule.set_positions(trs_stepper_pos=34.5, wait=True)
        self.transmitModule.set_back(speed=50, millimeter=50)

        # self.unwrapModule.set_knife_distance(r=30, speed=100, wait=True)
        # self.unwrapModule.set_knife_distance(r=40, speed=100, wait=False)
        # self.unwrapModule.set_positions(fst_up_stepper_pos=fst_dn_pos - 10, fst_dn_stepper_pos=fst_dn_pos - 10, wait=True)
        # self.unwrapModule.set_positions(fst_up_stepper_pos=fst_dn_pos - 20, fst_dn_stepper_pos=fst_dn_pos - 20, wait=False)

    def connect_motor(self, event):
        sender = self.sender()
        # 纵切模块
        if sender == self.pushButton_link_1:  # 上切刀伺服
            port = self.lineEdit_port_1.text()
            addr = int(self.lineEdit_id_1.text())
            self.verticalCutModule.connect_motors(up_servo_port=port, up_servo_addr=addr)
        elif sender == self.pushButton_link_2:  # 下切刀伺服
            port = self.lineEdit_port_2.text()
            addr = int(self.lineEdit_id_2.text())
            self.verticalCutModule.connect_motors(dn_servo_port=port, dn_servo_addr=addr)
        elif sender == self.pushButton_link_3:  # 上切刀步进
            port = self.lineEdit_port_3.text()
            addr = int(self.lineEdit_id_3.text())
            self.verticalCutModule.connect_motors(up_stepper_port=port, up_stepper_addr=addr)
        elif sender == self.pushButton_link_4:  # 下切刀步进
            port = self.lineEdit_port_4.text()
            addr = int(self.lineEdit_id_4.text())
            self.verticalCutModule.connect_motors(dn_stepper_port=port, dn_stepper_addr=addr)

        # 环切模块
        if sender == self.pushButton_link_5:
            port = self.lineEdit_port_5.text()
            addr = int(self.lineEdit_id_5.text())
            self.rotationalCutModule.connect_motors(up_servo_port=port, up_servo_addr=addr)
        elif sender == self.pushButton_link_6:
            port = self.lineEdit_port_6.text()
            addr = int(self.lineEdit_id_6.text())
            self.rotationalCutModule.connect_motors(dn_servo_port=port, dn_servo_addr=addr)
        elif sender == self.pushButton_link_7:
            port = self.lineEdit_port_7.text()
            addr = int(self.lineEdit_id_7.text())
            self.rotationalCutModule.connect_motors(up_stepper_port=port, up_stepper_addr=addr)
        elif sender == self.pushButton_link_8:
            port = self.lineEdit_port_8.text()
            addr = int(self.lineEdit_id_8.text())
            self.rotationalCutModule.connect_motors(dn_stepper_port=port, dn_stepper_addr=addr)
        elif sender == self.pushButton_link_9:
            port = self.lineEdit_port_9.text()
            addr = int(self.lineEdit_id_9.text())
            self.rotationalCutModule.connect_motors(ro_stepper_port=port, ro_stepper_addr=addr)

        # 传输模块
        if sender == self.pushButton_link_10:
            port = self.lineEdit_port_10.text()
            addr = int(self.lineEdit_id_10.text())
            self.transmitModule.connect_motors(up_servo_port=port, up_servo_addr=addr)
        elif sender == self.pushButton_link_11:
            port = self.lineEdit_port_11.text()
            addr = int(self.lineEdit_id_11.text())
            self.transmitModule.connect_motors(dn_servo_port=port, dn_servo_addr=addr)
        elif sender == self.pushButton_link_12:
            port = self.lineEdit_port_12.text()
            addr = int(self.lineEdit_id_12.text())
            self.transmitModule.connect_motors(lft_stepper_port=port, lft_stepper_addr=addr)
        elif sender == self.pushButton_link_13:
            port = self.lineEdit_port_13.text()
            addr = int(self.lineEdit_id_13.text())
            self.transmitModule.connect_motors(trs_stepper_port=port, trs_stepper_addr=addr)
        elif sender == self.pushButton_link_14:
            port = self.lineEdit_port_14.text()
            addr = int(self.lineEdit_id_14.text())
            self.transmitModule.connect_motors(mid_stepper_port=port, mid_stepper_addr=addr)
        elif sender == self.pushButton_link_15:
            port = self.lineEdit_port_15.text()
            addr = int(self.lineEdit_id_15.text())
            self.transmitModule.connect_motors(rgt_stepper_port=port, rgt_stepper_addr=addr)

        # 去皮模块
        if sender == self.pushButton_link_16:
            port = self.lineEdit_port_16.text()
            addr = int(self.lineEdit_id_16.text())
            self.unwrapModule.connect_motors(rotate_servo_port=port, rotate_servo_addr=addr)
        elif sender == self.pushButton_link_17:
            port = self.lineEdit_port_17.text()
            addr = int(self.lineEdit_id_17.text())
            self.unwrapModule.connect_motors(fst_up_stepper_port=port, fst_up_stepper_addr=addr)
        elif sender == self.pushButton_link_18:
            port = self.lineEdit_port_18.text()
            addr = int(self.lineEdit_id_18.text())
            self.unwrapModule.connect_motors(fst_dn_stepper_port=port, fts_dn_stepper_addr=addr)
        elif sender == self.pushButton_link_19:
            port = self.lineEdit_port_19.text()
            addr = int(self.lineEdit_id_19.text())
            self.unwrapModule.connect_motors(cut_up_stepper_port=port, cut_up_stepper_addr=addr)
        elif sender == self.pushButton_link_20:
            port = self.lineEdit_port_20.text()
            addr = int(self.lineEdit_id_20.text())
            self.unwrapModule.connect_motors(cut_dn_stepper_port=port, cut_dn_stepper_addr=addr)

    def connect_all(self):
        self.pushButton_link_1.click()
        self.pushButton_link_2.click()
        self.pushButton_link_3.click()
        self.pushButton_link_4.click()
        self.pushButton_link_5.click()
        self.pushButton_link_6.click()
        self.pushButton_link_7.click()
        self.pushButton_link_8.click()
        self.pushButton_link_9.click()
        self.pushButton_link_10.click()
        self.pushButton_link_11.click()
        self.pushButton_link_12.click()
        self.pushButton_link_13.click()
        self.pushButton_link_14.click()
        self.pushButton_link_15.click()
        self.pushButton_link_16.click()
        self.pushButton_link_17.click()
        self.pushButton_link_18.click()
        self.pushButton_link_19.click()
        self.pushButton_link_20.click()

    def set_motor(self, event):
        sender = self.sender()
        # 纵切模块
        if sender == self.pushButton_set_speed_1:
            speed = int(self.lineEdit_speed_1.text())
            self.verticalCutModule.set_speeds(up_servo_speed=speed)
        elif sender == self.pushButton_set_speed_2:
            speed = int(self.lineEdit_speed_2.text())
            self.verticalCutModule.set_speeds(dn_servo_speed=speed)
        elif sender == self.pushButton_set_pos_1:
            if self.verticalCutModule.up_stepper_motor:
                pos = float(self.lineEdit_target_angle_1.text())
                self.verticalCutModule.up_stepper_motor.set_target_pos(pos, 100, 1)
        elif sender == self.pushButton_set_pos_2:
            if self.verticalCutModule.dn_stepper_motor:
                pos = float(self.lineEdit_target_angle_2.text())
                self.verticalCutModule.dn_stepper_motor.set_target_pos(pos, 100, 1)
        elif sender == self.pushButton_set_pos_13:
            dis = float(self.lineEdit_target_angle_13.text())
            self.verticalCutModule.set_knife_distance(distance=dis, rpm=40)
        elif sender == self.pushButton_set_pos_24:
            dis = float(self.lineEdit_target_angle_13.text())
            self.verticalCutModule.set_knife_distance(distance=dis, rpm=5)
        elif sender == self.pushButton_start_two_servo_1:
            speed1 = int(self.lineEdit_speed_1.text())
            speed2 = int(self.lineEdit_speed_2.text())
            self.verticalCutModule.set_speeds(up_servo_speed=speed1, dn_servo_speed=speed2)
        elif sender == self.pushButton_start_two_stepper_1:
            pos = 5.0
            self.verticalCutModule.set_positions(up_stepper_pos=pos, dn_stepper_pos=pos)
        elif sender == self.pushButton_start_two_stepper_2:
            pos = 20.0
            self.verticalCutModule.set_positions(up_stepper_pos=pos, dn_stepper_pos=pos)
        elif sender == self.pushButton_front_sync_1:
            if self.verticalCutModule.up_stepper_motor and self.verticalCutModule.dn_stepper_motor:
                self.verticalCutModule.up_stepper_motor.set_speed(-50, 1)
                self.verticalCutModule.dn_stepper_motor.set_speed(-50, 1)
        elif sender == self.pushButton_sync:
            if self.verticalCutModule.up_stepper_motor and self.verticalCutModule.dn_stepper_motor:
                self.verticalCutModule.up_stepper_motor.send_sync_cmd()

        # 环切模块
        if sender == self.pushButton_set_speed_3:
            speed = int(self.lineEdit_speed_3.text())
            self.rotationalCutModule.set_speeds(up_servo_speed=speed)
        elif sender == self.pushButton_set_speed_4:
            speed = int(self.lineEdit_speed_4.text())
            self.rotationalCutModule.set_speeds(dn_servo_speed=speed)
        elif sender == self.pushButton_front_1:
            self.rotationalCutModule.set_speeds(ro_stepper_speed=4)
        elif sender == self.pushButton_back_1:
            self.rotationalCutModule.set_speeds(ro_stepper_speed=-4)
        elif sender == self.pushButton_set_pos_3:
            pos = float(self.lineEdit_target_angle_3.text())
            self.rotationalCutModule.set_positions(up_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_4:
            pos = float(self.lineEdit_target_angle_4.text())
            self.rotationalCutModule.set_positions(dn_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_14:
            dis = float(self.lineEdit_target_angle_14.text())
            self.rotationalCutModule.set_knife_distance(distance=dis)
        elif sender == self.pushButton_set_pos_18:
            self.rotationalCutModule.ro_stepper_motor.set_target_angle(45, 4, 1)
        elif sender == self.pushButton_set_pos_19:
            self.rotationalCutModule.ro_stepper_motor.set_target_angle(-255, 4, 1)
        elif sender == self.pushButton_start_two_servo_2:
            speed1 = int(self.lineEdit_speed_3.text())
            speed2 = int(self.lineEdit_speed_4.text())
            self.rotationalCutModule.set_speeds(up_servo_speed=speed1, dn_servo_speed=speed2)
        elif sender == self.pushButton_start_two_stepper_3:
            pos = 4.0
            self.rotationalCutModule.set_positions(up_stepper_pos=pos, dn_stepper_pos=pos)
        elif sender == self.pushButton_homing:
            self.rotationalCutModule.set_homing()

        # 传送模块
        if sender == self.pushButton_set_speed_5:
            speed = int(self.lineEdit_speed_5.text())
            self.transmitModule.set_speeds(up_servo_speed=speed)
        elif sender == self.pushButton_set_speed_6:
            speed = int(self.lineEdit_speed_6.text())
            self.transmitModule.set_speeds(dn_servo_speed=speed)
        elif sender == self.pushButton_start_two_servo_3:
            speed1 = int(self.lineEdit_speed_5.text())
            speed2 = int(self.lineEdit_speed_6.text())
            self.transmitModule.set_speeds(up_servo_speed=speed1, dn_servo_speed=speed2)
        elif sender == self.pushButton_start_two_servo_4:
            self.transmitModule.set_speeds(up_servo_speed=-100, dn_servo_speed=100)
        elif sender == self.pushButton_start_two_servo_5:
            self.transmitModule.set_speeds(up_servo_speed=100, dn_servo_speed=-100)
        elif sender == self.pushButton_start_two_servo_6:
            self.transmitModule.set_speeds(up_servo_speed=-50, dn_servo_speed=50)  # 慢进
        elif sender == self.pushButton_set_pos_5:
            pos = float(self.lineEdit_target_angle_5.text())
            self.transmitModule.set_positions(lft_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_6:
            pos = float(self.lineEdit_target_angle_6.text())
            self.transmitModule.set_positions(trs_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_7:
            pos = float(self.lineEdit_target_angle_7.text())
            self.transmitModule.set_positions(mid_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_8:
            pos = float(self.lineEdit_target_angle_8.text())
            self.transmitModule.set_positions(rgt_stepper_pos=pos)

        # 剥皮模块
        if sender == self.pushButton_set_speed_7:
            speed = int(self.lineEdit_speed_7.text())
            self.unwrapModule.set_speeds(rotate_servo_speed=speed)
        if sender == self.pushButton_set_pos_9:
            pos = float(self.lineEdit_target_angle_9.text())
            self.unwrapModule.set_positions(fst_up_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_10:
            pos = float(self.lineEdit_target_angle_10.text())
            self.unwrapModule.set_positions(fst_dn_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_11:
            pos = float(self.lineEdit_target_angle_11.text())
            self.unwrapModule.set_positions(cut_up_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_12:
            pos = float(self.lineEdit_target_angle_12.text())
            self.unwrapModule.set_positions(cut_dn_stepper_pos=pos)
        elif sender == self.pushButton_set_pos_15:
            pos = float(self.lineEdit_target_angle_11.text())
            self.unwrapModule.cut_up_stepper_motor.set_target_pos(pos, 10, 1)
        elif sender == self.pushButton_set_pos_16:
            pos = float(self.lineEdit_target_angle_12.text())
            self.unwrapModule.cut_dn_stepper_motor.set_target_pos(pos, 10, 1)
        elif sender == self.pushButton_set_pos_17:
            self.unwrapModule.set_positions(cut_up_stepper_pos=5, cut_dn_stepper_pos=5)
        elif sender == self.pushButton_set_pos_20:
            r = float(self.lineEdit_target_angle_15.text())
            self.unwrapModule.set_knife_distance(r, 100)
            # self.unwrapModule.cut_up_stepper_motor.set_target_pos(pos, 100, 1, 1)
            # self.unwrapModule.cut_dn_stepper_motor.set_target_pos(pos, 100, 1, 1)
            # self.unwrapModule.cut_dn_stepper_motor.send_sync_cmd()
        elif sender == self.pushButton_set_pos_21:
            r = float(self.lineEdit_target_angle_15.text())
            self.unwrapModule.set_knife_distance(r, 5)
            # self.unwrapModule.cut_up_stepper_motor.set_target_pos(pos, 5, 1, 1)
            # self.unwrapModule.cut_dn_stepper_motor.set_target_pos(pos, 5, 1, 1)
            # self.unwrapModule.cut_dn_stepper_motor.send_sync_cmd()
        elif sender == self.pushButton_set_pos_22:
            self.unwrapModule.set_positions(fst_up_stepper_pos=40)
        elif sender == self.pushButton_set_pos_23:
            self.unwrapModule.set_positions(fst_dn_stepper_pos=40)
        elif sender == self.pushButton_process_u_1:
            rotate_servo_speed = int(self.lineEdit_u_1.text())
            fst_up_pos = float(self.lineEdit_u_2.text())
            fst_dn_pos = float(self.lineEdit_u_3.text())
            outer_diameter = float(self.lineEdit_u_4.text())
            outer_speed = int(self.lineEdit_u_5.text())
            inner_diameter = float(self.lineEdit_u_6.text())
            inner_speed = int(self.lineEdit_u_7.text())
            time_to_sleep = float(self.lineEdit_u_8.text())
            self.unwrapModule.set_positions(fst_up_stepper_pos=fst_up_pos, fst_dn_stepper_pos=fst_dn_pos, wait=True)
            self.unwrapModule.set_speeds(rotate_servo_speed=rotate_servo_speed)
            self.unwrapModule.set_knife_distance(r=outer_diameter, speed=outer_speed, wait=True)
            self.unwrapModule.set_knife_distance(r=inner_diameter, speed=inner_speed, wait=True)
            time.sleep(time_to_sleep)
            self.unwrapModule.set_stops(rotate_servo_stop=True)
            self.unwrapModule.set_knife_distance(r=30, speed=100, wait=True)
            self.unwrapModule.set_knife_distance(r=40, speed=100, wait=False)
            self.unwrapModule.set_positions(fst_up_stepper_pos=fst_dn_pos - 10, fst_dn_stepper_pos=fst_dn_pos - 10, wait=True)
            self.unwrapModule.set_positions(fst_up_stepper_pos=fst_dn_pos - 20, fst_dn_stepper_pos=fst_dn_pos - 20, wait=False)

    def stop_motor(self, event):
        sender = self.sender()
        # 纵切模块
        if sender == self.pushButton_stop_1:
            self.verticalCutModule.set_stops(up_servo_stop=True)
        elif sender == self.pushButton_stop_2:
            self.verticalCutModule.set_stops(dn_servo_stop=True)
        elif sender == self.pushButton_stop_two_servo_1:
            self.verticalCutModule.set_stops(up_servo_stop=True, dn_servo_stop=True)

        # 环切模块
        if sender == self.pushButton_stop_3:
            self.rotationalCutModule.set_stops(up_servo_stop=True)
        elif sender == self.pushButton_stop_4:
            self.rotationalCutModule.set_stops(dn_servo_stop=True)
        elif sender == self.pushButton_stop_5:
            self.rotationalCutModule.set_stops(ro_stepper_stop=True)
        elif sender == self.pushButton_stop_two_servo_2:
            self.rotationalCutModule.set_stops(up_servo_stop=True, dn_servo_stop=True)

        # 传送模块
        if sender == self.pushButton_stop_6:
            self.transmitModule.set_stops(up_servo_stop=True)
        elif sender == self.pushButton_stop_7:
            self.transmitModule.set_stops(dn_servo_stop=True)
        elif sender == self.pushButton_stop_two_servo_3:
            self.transmitModule.set_stops(up_servo_stop=True, dn_servo_stop=True)

        if sender == self.pushButton_stop_8:
            self.unwrapModule.set_stops(rotate_servo_stop=True)

    def uni_port(self):
        port = self.lineEdit_port_99.text()
        self.lineEdit_port_1.setText(port)
        self.lineEdit_port_2.setText(port)
        self.lineEdit_port_3.setText(port)
        self.lineEdit_port_4.setText(port)
        self.lineEdit_port_5.setText(port)
        self.lineEdit_port_6.setText(port)
        self.lineEdit_port_7.setText(port)
        self.lineEdit_port_8.setText(port)
        self.lineEdit_port_9.setText(port)
        self.lineEdit_port_10.setText(port)
        self.lineEdit_port_11.setText(port)
        self.lineEdit_port_12.setText(port)
        self.lineEdit_port_13.setText(port)
        self.lineEdit_port_14.setText(port)
        self.lineEdit_port_15.setText(port)
        self.lineEdit_port_16.setText(port)
        self.lineEdit_port_17.setText(port)
        self.lineEdit_port_18.setText(port)
        self.lineEdit_port_19.setText(port)
        self.lineEdit_port_20.setText(port)

    def acq_info(self):
        cl = [0, 0, 0, 0, 0]

        al = self.verticalCutModule.get_angles()
        # cl = self.verticalCutModule.get_currents()
        self.lineEdit_angle_1.setText(f'{al[0] / 180.0:.2f}mm({al[0]:.1f}°)({cl[0]:.1f}ma)')
        self.lineEdit_angle_2.setText(f'{al[1] / 180.0:.2f}mm({al[1]:.1f}°)({cl[1]:.1f}ma)')

        # al = self.rotationalCutModule.get_angles()
        # cl = self.rotationalCutModule.get_currents()
        # self.lineEdit_angle_3.setText(f'{al[0] / 180.0:.2f}mm({al[0]:.1f}°)({cl[0]:.1f}ma)')
        # self.lineEdit_angle_4.setText(f'{al[1] / 180.0:.2f}mm({al[1]:.1f}°)({cl[1]:.1f}ma)')
        # self.lineEdit_angle_5.setText(f'({al[2]:.1f}°)')

        al = self.transmitModule.get_angles()
        # cl = self.transmitModule.get_currents()
        self.lineEdit_angle_6.setText(f'{al[0] / 90.0:.2f}mm({al[0]:.1f}°)({cl[0]:.1f}ma)')
        self.lineEdit_angle_8.setText(f'{al[1] / 90.0:.2f}mm({al[1]:.1f}°)({cl[1]:.1f}ma)')
        self.lineEdit_angle_9.setText(f'{al[2] / 90.0:.2f}mm({al[2]:.1f}°)({cl[2]:.1f}ma)')
        self.lineEdit_angle_7.setText(f'{al[3] / 146.34:.2f}mm({al[3]:.1f}°)({cl[3]:.1f}ma)')

        self.label_140.setText(f'PCNT:{al[4]}')

        al = self.unwrapModule.get_angles()
        # cl = self.unwrapModule.get_currents()
        self.lineEdit_angle_10.setText(f'{al[0] / 180.0:.2f}mm({al[0]:.1f}°)({cl[0]:.1f}ma)')
        self.lineEdit_angle_11.setText(f'{al[1] / 180.0:.2f}mm({al[1]:.1f}°)({cl[1]:.1f}ma)')
        self.lineEdit_angle_12.setText(f'{al[2] / 180.0:.2f}mm({al[2]:.1f}°)({cl[2]:.1f}ma)')
        self.lineEdit_angle_13.setText(f'{al[3] / 180.0:.2f}mm({al[3]:.1f}°)({cl[3]:.1f}ma)')

        sl = self.verticalCutModule.get_speeds()
        self.lineEdit_cur_speed_1.setText(f'{sl[0]:.1f}')
        self.lineEdit_cur_speed_2.setText(f'{sl[1]:.1f}')

        # sl = self.rotationalCutModule.get_speeds()
        # self.lineEdit_cur_speed_3.setText(f'{sl[0]:.1f}')
        # self.lineEdit_cur_speed_4.setText(f'{sl[1]:.1f}')

        sl = self.transmitModule.get_speeds()
        self.lineEdit_cur_speed_5.setText(f'{sl[0]:.1f}')
        self.lineEdit_cur_speed_6.setText(f'{sl[1]:.1f}')

        sl = self.unwrapModule.get_speeds()
        self.lineEdit_cur_speed_7.setText(f'{sl[0]:.1f}')


if __name__ == "__main__":
    app = QApplication(sys.argv)

    main_window = MainWindowV2()
    # main_window.showFullScreen()
    main_window.tabWidget.setCurrentIndex(0)
    main_window.show()

    sys.exit(app.exec_())