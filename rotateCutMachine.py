import PyQt5

from ui.rotateCutMachineUI import Ui_MainWindow
from tests.cpmmV1 import *


class RotateCutModule:

    def __init__(self):
        self.com_port = 'COM7'
        self.l_f_u_stepper = StepperMotor('LFT FST UP STEPPER', self.com_port, 1)  # 左上
        self.l_f_d_stepper = StepperMotor('LFT FST DN STEPPER', self.com_port, 2)  # 左下
        self.r_f_u_stepper = StepperMotor('RGT FST UP STEPPER', self.com_port, 3)  # 左上
        self.r_f_d_stepper = StepperMotor('RGT FST DN STEPPER', self.com_port, 4)  # 左下
        self.c_u_stepper = StepperMotor('CUT UP STEPPER', self.com_port, 5)  # 右上
        self.c_d_stepper = StepperMotor('CUT DN STEPPER', self.com_port, 6)  # 右下
        self.r_servo = ServoMotor('ROTATE SERVO', self.com_port, 7)

    def cut_once(self, fst_up_pos=50, fst_dn_pos=50, inner_diameter=30, outer_diameter=30):
        self.set_positions(fst_up_stepper_pos=fst_up_pos, fst_dn_stepper_pos=fst_dn_pos, wait=True)
        self.set_speeds(rotate_servo_speed=1800)
        self.set_knife_distance(r=outer_diameter, speed=100, wait=True)
        self.set_knife_distance(r=inner_diameter, speed=20, wait=True)
        time.sleep(3)
        self.set_stops(rotate_servo_stop=True)
        self.set_knife_distance(r=30, speed=100, wait=True)
        self.set_knife_distance(r=40, speed=100, wait=False)
        self.set_positions(fst_up_stepper_pos=fst_dn_pos - 10, fst_dn_stepper_pos=fst_dn_pos - 10, wait=True)
        self.set_positions(fst_up_stepper_pos=fst_dn_pos - 20, fst_dn_stepper_pos=fst_dn_pos - 20, wait=False)

    def set_speeds(self, rotate_servo_speed=None):
        if self.r_servo and rotate_servo_speed:
            self.r_servo.set_speed(rotate_servo_speed)

    def set_positions(self, fst_up_stepper_pos=None, fst_dn_stepper_pos=None, cut_up_stepper_pos=None,
                      cut_dn_stepper_pos=None, rotate_servo_pos=None, wait=False):
        if self.l_f_u_stepper and fst_up_stepper_pos:
            self.l_f_u_stepper.set_target_pos(fst_up_stepper_pos, 100, 1)
        if self.l_f_d_stepper and fst_dn_stepper_pos:
            self.l_f_d_stepper.set_target_pos(fst_dn_stepper_pos, 100, 1)
        if self.c_u_stepper and cut_up_stepper_pos:
            self.c_u_stepper.set_target_pos(cut_up_stepper_pos, 100, 1)
        if self.c_d_stepper and cut_dn_stepper_pos:
            self.c_d_stepper.set_target_pos(cut_dn_stepper_pos, 100, 1)

        if wait:
            if self.l_f_u_stepper and fst_up_stepper_pos:
                self.l_f_u_stepper.wait()
            if self.l_f_d_stepper and fst_dn_stepper_pos:
                self.l_f_d_stepper.wait()
            if self.c_u_stepper and cut_up_stepper_pos:
                self.c_u_stepper.wait()
            if self.c_d_stepper and cut_dn_stepper_pos:
                self.c_d_stepper.wait()

    def set_stops(self, rotate_servo_stop=False):
        if self.r_servo and rotate_servo_stop:
            self.r_servo.set_stop()

    def set_knife_distance(self, r=None, speed=100, wait=False):
        if self.c_u_stepper and self.c_d_stepper:
            if r:
                delta_d = (15 * 2 ** 0.5 - r) * 2 ** 0.5
                up_stepper_pos = 30 + delta_d / 2.0 - self.c_u_stepper.basic_offset
                dn_stepper_pos = 30 + delta_d / 2.0 - self.c_d_stepper.basic_offset
                self.c_u_stepper.set_target_pos(up_stepper_pos, speed, 1)
                self.c_d_stepper.set_target_pos(dn_stepper_pos, speed, 1)
                if wait:
                    self.c_u_stepper.wait()
                    self.c_d_stepper.wait()

    def get_angles(self):
        angles = [0 if not self.l_f_u_stepper else self.l_f_u_stepper.get_angle(),
                  0 if not self.l_f_d_stepper else self.l_f_d_stepper.get_angle(),
                  0 if not self.c_u_stepper else self.c_u_stepper.get_angle(),
                  0 if not self.c_d_stepper else self.c_d_stepper.get_angle()]
        return angles

    def get_currents(self):
        currents = [0 if not self.l_f_u_stepper else self.l_f_u_stepper.get_current(),
                    0 if not self.l_f_d_stepper else self.l_f_d_stepper.get_current(),
                    0 if not self.c_u_stepper else self.c_u_stepper.get_current(),
                    0 if not self.c_d_stepper else self.c_d_stepper.get_current()]
        return currents

    def get_speeds(self):
        speeds = [0 if not self.r_servo else self.r_servo.get_speed()]
        return speeds


class MainWindow(QMainWindow, Ui_MainWindow):

    def __init__(self):
        super(MainWindow, self).__init__()
        self.setupUi(self)

        self.setWindowFlags(self.windowFlags() | PyQt5.QtCore.Qt.FramelessWindowHint)
        self.showFullScreen()


if __name__ == '__main__':
    app = QApplication(sys.argv)

    main_window = MainWindow()
    main_window.tabWidget.setCurrentIndex(0)
    main_window.show()

    sys.exit(app.exec_())