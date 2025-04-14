import time
from motorBase import ServoMotor, StepperMotor


# 传输机构
class TransmitModule:

    def __init__(self):
        self.up_servo_motor = None  # 上传送带
        self.dn_servo_motor = None  # 下传送带
        self.lft_stepper_motor = None  # 左步进
        self.mid_stepper_motor = None  # 中间步进
        self.rgt_stepper_motor = None  # 右步进
        self.trs_stepper_motor = None  # 传输步进

    def connect_motors(self, port=None, up_servo_addr=None, dn_servo_addr=None, lft_stepper_addr=None,
                       mid_stepper_addr=None, rgt_stepper_addr=None, trs_stepper_addr=None):
        if port:
            if up_servo_addr:
                self.up_servo_motor = ServoMotor('TR-UP SERVO', port, up_servo_addr)
            if dn_servo_addr:
                self.dn_servo_motor = ServoMotor('TR-DN SERVO', port, dn_servo_addr)
            if lft_stepper_addr:
                self.lft_stepper_motor = StepperMotor('TR-LFT STEPPER', port, lft_stepper_addr)
                self.lft_stepper_motor.linear_travel = 4.0
                self.lft_stepper_motor.range = [0, 37.5]
            if mid_stepper_addr:
                self.mid_stepper_motor = StepperMotor('TR-MID STEPPER', port, mid_stepper_addr)
                self.mid_stepper_motor.linear_travel = 4.0
                self.mid_stepper_motor.range = [0, 37.5]
            if rgt_stepper_addr:
                self.rgt_stepper_motor = StepperMotor('TR-RGT STEPPER', port, rgt_stepper_addr)
                self.rgt_stepper_motor.linear_travel = 4.0
                self.rgt_stepper_motor.range = [0, 37.5]
            if trs_stepper_addr:
                self.trs_stepper_motor = StepperMotor('TR-TRS STEPPER', port, trs_stepper_addr)
                self.trs_stepper_motor.linear_travel = 2.46
                self.trs_stepper_motor.range = [0, 55]

    def set_speeds(self, up_servo_speed=None, dn_servo_speed=None, lft_stepper_speed=None, mid_stepper_speed=None,
                   rgt_stepper_speed=None, trs_stepper_speed=None):
        if self.up_servo_motor and up_servo_speed:
            self.up_servo_motor.set_speed(up_servo_speed)
        if self.dn_servo_motor and dn_servo_speed:
            self.dn_servo_motor.set_speed(dn_servo_speed)
        if self.lft_stepper_motor and lft_stepper_speed:
            self.lft_stepper_motor.set_speed(lft_stepper_speed)
        if self.mid_stepper_motor and mid_stepper_speed:
            self.mid_stepper_motor.set_speed(mid_stepper_speed)
        if self.rgt_stepper_motor and rgt_stepper_speed:
            self.rgt_stepper_motor.set_speed(rgt_stepper_speed)
        if self.trs_stepper_motor and trs_stepper_speed:
            self.trs_stepper_motor.set_speed(trs_stepper_speed)

    def set_positions(self, lft_stepper_pos=None, mid_stepper_pos=None,
                      rgt_stepper_pos=None, trs_stepper_pos=None, wait=False):
        if self.lft_stepper_motor and lft_stepper_pos:
            self.lft_stepper_motor.set_target_pos(lft_stepper_pos, 100, 1)
        if self.mid_stepper_motor and mid_stepper_pos:
            self.mid_stepper_motor.set_target_pos(mid_stepper_pos, 100, 1)
        if self.rgt_stepper_motor and rgt_stepper_pos:
            self.rgt_stepper_motor.set_target_pos(rgt_stepper_pos, 100, 1)
        if self.trs_stepper_motor and trs_stepper_pos:
            self.trs_stepper_motor.set_target_pos(trs_stepper_pos, 100, 1)

        if wait:
            if self.lft_stepper_motor and lft_stepper_pos:
                self.lft_stepper_motor.wait()
            if self.mid_stepper_motor and mid_stepper_pos:
                self.mid_stepper_motor.wait()
            if self.rgt_stepper_motor and rgt_stepper_pos:
                self.rgt_stepper_motor.wait()
            if self.trs_stepper_motor and trs_stepper_pos:
                self.trs_stepper_motor.wait()

    def set_stops(self, up_servo_stop=False, dn_servo_stop=False, lft_stepper_stop=False, mid_stepper_stop=False,
                  rgt_stepper_stop=False, trs_stepper_stop=False):
        if self.up_servo_motor and up_servo_stop:
            self.up_servo_motor.set_stop()
        if self.dn_servo_motor and dn_servo_stop:
            self.dn_servo_motor.set_stop()
        if self.lft_stepper_motor and lft_stepper_stop:
            self.lft_stepper_motor.set_stop()
        if self.mid_stepper_motor and mid_stepper_stop:
            self.mid_stepper_motor.set_stop()
        if self.rgt_stepper_motor and rgt_stepper_stop:
            self.rgt_stepper_motor.set_stop()
        if self.trs_stepper_motor and trs_stepper_stop:
            self.trs_stepper_motor.set_stop()

    def set_front(self, speed=100, transmit_time=None, millimeter=None):
        self.set_speeds(up_servo_speed=-speed, dn_servo_speed=speed)
        if transmit_time:
            time.sleep(transmit_time)
            self.set_stops(up_servo_stop=True, dn_servo_stop=True)
        if millimeter:
            current_p_cnt = self.up_servo_motor.get_abs_position()
            target_p_cnt = current_p_cnt + millimeter * -4603.67
            while current_p_cnt > target_p_cnt:
                time.sleep(0.4)
                current_p_cnt = self.up_servo_motor.get_abs_position()
            self.set_stops(up_servo_stop=True, dn_servo_stop=True)

    def set_back(self, speed=100, transmit_time=None, millimeter=None):
        self.set_speeds(up_servo_speed=speed, dn_servo_speed=-speed)
        if transmit_time:
            time.sleep(transmit_time)
            self.set_stops(up_servo_stop=True, dn_servo_stop=True)
        if millimeter:
            current_p_cnt = self.up_servo_motor.get_abs_position()
            target_p_cnt = current_p_cnt - millimeter * -4603.67
            while current_p_cnt < target_p_cnt:
                time.sleep(0.4)
                current_p_cnt = self.up_servo_motor.get_abs_position()
            self.set_stops(up_servo_stop=True, dn_servo_stop=True)

    def get_angles(self):
        angles = [0 if not self.lft_stepper_motor else self.lft_stepper_motor.get_angle(),
                  0 if not self.mid_stepper_motor else self.mid_stepper_motor.get_angle(),
                  0 if not self.rgt_stepper_motor else self.rgt_stepper_motor.get_angle(),
                  0 if not self.trs_stepper_motor else self.trs_stepper_motor.get_angle(),
                  0 if not self.up_servo_motor else self.up_servo_motor.get_abs_position()]
        return angles

    def get_currents(self):
        currents = [0 if not self.lft_stepper_motor else self.lft_stepper_motor.get_current(),
                    0 if not self.mid_stepper_motor else self.mid_stepper_motor.get_current(),
                    0 if not self.rgt_stepper_motor else self.rgt_stepper_motor.get_current(),
                    0 if not self.trs_stepper_motor else self.trs_stepper_motor.get_current()]
        return currents

    def get_speeds(self):
        speeds = [0 if not self.up_servo_motor else self.up_servo_motor.get_speed(),
                  0 if not self.dn_servo_motor else self.dn_servo_motor.get_speed()]
        return speeds


# 固定机构
class FastenModule:

    def __init__(self):
        self.fst_1_up_stepper = None  # 左上
        self.fst_1_dn_stepper = None  # 左下
        self.fst_2_up_stepper = None  # 左上
        self.fst_2_dn_stepper = None  # 左下
        self.fst_3_up_stepper = None  # 左上
        self.fst_3_dn_stepper = None  # 左下

    def connect_motors(self, port=None, fst_1_up_addr=None, fst_1_dn_addr=None, fst_2_up_addr=None, fst_2_dn_addr=None,
                       fst_3_up_addr=None, fst_3_dn_addr=None, ):
        if port:
            if fst_1_up_addr:
                self.fst_1_up_stepper = StepperMotor('FST-1-UP', port, fst_1_up_addr)
            if fst_1_dn_addr:
                self.fst_1_dn_stepper = StepperMotor('FST-1-DN', port, fst_1_dn_addr)
            if fst_2_up_addr:
                self.fst_2_up_stepper = StepperMotor('FST-2-UP', port, fst_2_up_addr)
            if fst_2_dn_addr:
                self.fst_2_dn_stepper = StepperMotor('FST-2-DN', port, fst_2_dn_addr)
            if fst_3_up_addr:
                self.fst_3_up_stepper = StepperMotor('FST-3-UP', port, fst_3_up_addr)
            if fst_3_dn_addr:
                self.fst_3_dn_stepper = StepperMotor('FST-3-DN', port, fst_3_dn_addr)

    def set_up_level(self, up_level):
        if self.fst_1_up_stepper:
            self.fst_1_up_stepper.set_target_pos(up_level - self.fst_1_up_stepper.basic_offset, rpm=100, abs_mode=1)
        if self.fst_2_up_stepper:
            self.fst_2_up_stepper.set_target_pos(up_level - self.fst_2_up_stepper.basic_offset, rpm=100, abs_mode=1)
        if self.fst_3_up_stepper:
            self.fst_3_up_stepper.set_target_pos(up_level - self.fst_3_up_stepper.basic_offset, rpm=100, abs_mode=1)

    def set_dn_level(self, dn_level):
        if self.fst_1_dn_stepper:
            self.fst_1_dn_stepper.set_target_pos(dn_level - self.fst_1_dn_stepper.basic_offset, rpm=100, abs_mode=1)
        if self.fst_2_dn_stepper:
            self.fst_2_dn_stepper.set_target_pos(dn_level - self.fst_2_dn_stepper.basic_offset, rpm=100, abs_mode=1)
        if self.fst_3_dn_stepper:
            self.fst_3_dn_stepper.set_target_pos(dn_level - self.fst_3_dn_stepper.basic_offset, rpm=100, abs_mode=1)

    def wait(self):
        if self.fst_1_up_stepper:
            self.fst_1_up_stepper.wait()
        if self.fst_1_dn_stepper:
            self.fst_1_dn_stepper.wait()
        if self.fst_2_up_stepper:
            self.fst_2_up_stepper.wait()
        if self.fst_2_dn_stepper:
            self.fst_2_dn_stepper.wait()
        if self.fst_3_up_stepper:
            self.fst_3_up_stepper.wait()
        if self.fst_3_dn_stepper:
            self.fst_3_dn_stepper.wait()

    def set_positions(self, fst_1_up_pos=None, fst_1_dn_pos=None, fst_2_up_pos=None, fst_2_dn_pos=None,
                      fst_3_up_pos=None, fst_3_dn_pos=None, rpm=100, wait=False):
        if self.fst_1_up_stepper and fst_1_up_pos:
            self.fst_1_up_stepper.set_target_pos(fst_1_up_pos, rpm, 1)
        if self.fst_1_dn_stepper and fst_1_dn_pos:
            self.fst_1_dn_stepper.set_target_pos(fst_1_dn_pos, rpm, 1)
        if self.fst_2_up_stepper and fst_2_up_pos:
            self.fst_2_up_stepper.set_target_pos(fst_2_up_pos, rpm, 1)
        if self.fst_2_dn_stepper and fst_2_dn_pos:
            self.fst_2_dn_stepper.set_target_pos(fst_2_dn_pos, rpm, 1)
        if self.fst_3_up_stepper and fst_3_up_pos:
            self.fst_3_up_stepper.set_target_pos(fst_3_up_pos, rpm, 1)
        if self.fst_3_dn_stepper and fst_3_dn_pos:
            self.fst_3_dn_stepper.set_target_pos(fst_3_dn_pos, rpm, 1)

        if wait:
            if self.fst_1_up_stepper and fst_1_up_pos:
                self.fst_1_up_stepper.wait()
            if self.fst_1_dn_stepper and fst_1_dn_pos:
                self.fst_1_dn_stepper.wait()
            if self.fst_2_up_stepper and fst_2_up_pos:
                self.fst_2_up_stepper.wait()
            if self.fst_2_dn_stepper and fst_2_dn_pos:
                self.fst_2_dn_stepper.wait()
            if self.fst_3_up_stepper and fst_3_up_pos:
                self.fst_3_up_stepper.wait()
            if self.fst_3_dn_stepper and fst_3_dn_pos:
                self.fst_3_dn_stepper.wait()

    def set_stops(self, fst_1_up_stop=None, fst_1_dn_stop=None, fst_2_up_stop=None, fst_2_dn_stop=None, fst_3_up_stop=None,
                  fst_3_dn_stop=None):
        if self.fst_1_up_stepper and fst_1_up_stop:
            self.fst_1_up_stepper.set_stop()
        if self.fst_1_dn_stepper and fst_1_dn_stop:
            self.fst_1_dn_stepper.set_stop()
        if self.fst_2_up_stepper and fst_2_up_stop:
            self.fst_2_up_stepper.set_stop()
        if self.fst_2_dn_stepper and fst_2_dn_stop:
            self.fst_2_dn_stepper.set_stop()
        if self.fst_3_up_stepper and fst_3_up_stop:
            self.fst_3_up_stepper.set_stop()
        if self.fst_3_dn_stepper and fst_3_dn_stop:
            self.fst_3_dn_stepper.set_stop()

    def get_angles(self):
        angles = [0 if not self.fst_1_up_stepper else self.fst_1_up_stepper.get_angle(),
                  0 if not self.fst_1_dn_stepper else self.fst_1_dn_stepper.get_angle(),
                  0 if not self.fst_2_up_stepper else self.fst_2_up_stepper.get_angle(),
                  0 if not self.fst_2_dn_stepper else self.fst_2_dn_stepper.get_angle(),
                  0 if not self.fst_3_up_stepper else self.fst_3_up_stepper.get_angle(),
                  0 if not self.fst_3_dn_stepper else self.fst_3_dn_stepper.get_angle()]
        return angles


class RotationalCutModule:

    def __init__(self):
        self.cut_up_stepper = None  # 右上
        self.cut_dn_stepper = None  # 右下
        self.rotate_servo = None  # 旋转电机

    # def cut_once(self, fst_up_pos=50, fst_dn_pos=50, inner_diameter=30, outer_diameter=30):
    #     self.set_positions(fst_up_stepper_pos=fst_up_pos, fst_dn_stepper_pos=fst_dn_pos, wait=True)
    #     self.set_speeds(rotate_servo_speed=1800)
    #     self.set_knife_distance(r=outer_diameter, speed=100, wait=True)
    #     self.set_knife_distance(r=inner_diameter, speed=25, wait=True)
    #     time.sleep(3)
    #     self.set_stops(rotate_servo_stop=True)
    #     self.set_knife_distance(r=30, speed=100, wait=True)
    #     self.set_knife_distance(r=40, speed=100, wait=False)
    #     self.set_positions(fst_up_stepper_pos=fst_dn_pos - 10, fst_dn_stepper_pos=fst_dn_pos - 10, wait=True)
    #     self.set_positions(fst_up_stepper_pos=fst_dn_pos - 20, fst_dn_stepper_pos=fst_dn_pos - 20, wait=False)

    def connect_motors(self, port=None, cut_up_stepper_addr=None, cut_dn_stepper_addr=None, rotate_servo_addr=None):
        if port:
            if cut_up_stepper_addr:
                self.cut_up_stepper = StepperMotor('RO-CUT UP STEPPER', port, cut_up_stepper_addr)
            if cut_dn_stepper_addr:
                self.cut_dn_stepper = StepperMotor('RO-CUT UP STEPPER', port, cut_dn_stepper_addr)
            if rotate_servo_addr:
                self.rotate_servo = ServoMotor('RO-RO SERVO', port, rotate_servo_addr)

    def set_speeds(self, rotate_servo_speed=None):
        if self.rotate_servo and rotate_servo_speed:
            self.rotate_servo.set_speed(rotate_servo_speed)

    def set_positions(self, cut_up_stepper_pos=None, cut_dn_stepper_pos=None, rpm=100, wait=False):
        if self.cut_up_stepper and cut_up_stepper_pos:
            self.cut_up_stepper.set_target_pos(cut_up_stepper_pos, rpm, 1)
        if self.cut_dn_stepper and cut_dn_stepper_pos:
            self.cut_dn_stepper.set_target_pos(cut_dn_stepper_pos, rpm, 1)

        if wait:
            if self.cut_up_stepper and cut_up_stepper_pos:
                self.cut_up_stepper.wait()
            if self.cut_dn_stepper and cut_dn_stepper_pos:
                self.cut_dn_stepper.wait()

    def set_stops(self, rotate_servo_stop=False):
        if self.rotate_servo and rotate_servo_stop:
            self.rotate_servo.set_stop()

    def set_knife_distance(self, r=None, speed=100, wait=False):
        if self.cut_up_stepper and self.cut_dn_stepper:
            if r:
                delta_d = (15 * 2 ** 0.5 - r) * 2 ** 0.5
                up_stepper_pos = 30 + delta_d / 2.0 - self.cut_up_stepper.basic_offset
                dn_stepper_pos = 30 + delta_d / 2.0 - self.cut_dn_stepper.basic_offset
                self.cut_up_stepper.set_target_pos(up_stepper_pos, speed, 1)
                self.cut_dn_stepper.set_target_pos(dn_stepper_pos, speed, 1)
                if wait:
                    self.cut_up_stepper.wait()
                    self.cut_dn_stepper.wait()

    def get_angles(self):
        angles = [0 if not self.cut_up_stepper else self.cut_up_stepper.get_angle(),
                  0 if not self.cut_dn_stepper else self.cut_dn_stepper.get_angle()]
        return angles

    def get_speeds(self):
        speeds = [0 if not self.rotate_servo else self.rotate_servo.get_speed()]
        return speeds


class VerticalCutModule:

    def __init__(self):
        self.up_servo_motor = None
        self.dn_servo_motor = None
        self.up_stepper_motor = None
        self.dn_stepper_motor = None

    def connect_motors(self, port=None, up_servo_addr=None, dn_servo_addr=None, up_stepper_port=None,
                       up_stepper_addr=None, dn_stepper_addr=None):
        if port:
            if up_servo_addr:
                self.up_servo_motor = ServoMotor('VE-UP SERVO', port, up_servo_addr)
            if dn_servo_addr:
                self.dn_servo_motor = ServoMotor('VE-DN SERVO', port, dn_servo_addr)
            if up_stepper_port:
                self.up_stepper_motor = StepperMotor('VE-UP STEPPER', port, up_stepper_addr)
                self.up_stepper_motor.basic_offset = 5.90
            if dn_stepper_addr:
                self.dn_stepper_motor = StepperMotor('VE-DN STEPPER', port, dn_stepper_addr)
                self.dn_stepper_motor.basic_offset = 5.30

    def set_speeds(self, up_servo_speed=None, dn_servo_speed=None, up_stepper_speed=None, dn_stepper_speed=None):
        if self.up_servo_motor and up_servo_speed:
            self.up_servo_motor.set_speed(up_servo_speed)
        if self.dn_servo_motor and dn_servo_speed:
            self.dn_servo_motor.set_speed(dn_servo_speed)
        if self.up_stepper_motor and up_stepper_speed:
            self.up_stepper_motor.set_speed(up_stepper_speed)
        if self.dn_stepper_motor and dn_stepper_speed:
            self.dn_stepper_motor.set_speed(dn_stepper_speed)

    def set_positions(self, up_servo_pos=None, dn_servo_pos=None, up_stepper_pos=None, dn_stepper_pos=None, rpm=100,
                      wait=False):
        if self.up_stepper_motor and up_stepper_pos:
            self.up_stepper_motor.set_target_pos(up_stepper_pos, rpm, 1)
        if self.dn_stepper_motor and dn_stepper_pos:
            self.dn_stepper_motor.set_target_pos(dn_stepper_pos, rpm, 1)

        if wait:
            self.up_stepper_motor.wait()
            self.dn_stepper_motor.wait()

    def set_stops(self, up_servo_stop=False, dn_servo_stop=False, up_stepper_stop=False, dn_stepper_stop=False):
        if self.up_servo_motor and up_servo_stop:
            self.up_servo_motor.set_stop()
        if self.dn_servo_motor and dn_servo_stop:
            self.dn_servo_motor.set_stop()
        if self.up_stepper_motor and up_stepper_stop:
            self.up_stepper_motor.set_stop()
        if self.dn_stepper_motor and dn_stepper_stop:
            self.dn_stepper_motor.set_stop()

    def set_pulse_counts(self, up_stepper_cnt=None, dn_stepper_cnt=None):
        if self.up_stepper_motor and up_stepper_cnt:
            self.up_stepper_motor.set_pulse_cnt(up_stepper_cnt)
        if self.dn_stepper_motor and dn_stepper_cnt:
            self.dn_stepper_motor.set_pulse_cnt(dn_stepper_cnt)

    def set_knife_distance(self, distance=None, up_stepper_pos=None, dn_stepper_pos=None, rpm=100, wait=False):
        if self.up_stepper_motor and self.dn_stepper_motor:
            if distance:
                up_stepper_pos = 35.0 - distance / 2.0 - self.up_stepper_motor.basic_offset
                dn_stepper_pos = 35.0 - distance / 2.0 - self.dn_stepper_motor.basic_offset
            self.set_positions(up_stepper_pos=up_stepper_pos, dn_stepper_pos=dn_stepper_pos, rpm=rpm, wait=wait)

    def get_angles(self):
        angles = [0 if not self.up_stepper_motor else self.up_stepper_motor.get_angle(),
                  0 if not self.dn_stepper_motor else self.dn_stepper_motor.get_angle()]
        return angles

    def get_currents(self):
        currents = [0 if not self.up_stepper_motor else self.up_stepper_motor.get_current(),
                    0 if not self.dn_stepper_motor else self.dn_stepper_motor.get_current()]
        return currents

    def get_speeds(self):
        speeds = [0 if not self.up_servo_motor else self.up_servo_motor.get_speed(),
                  0 if not self.dn_servo_motor else self.dn_servo_motor.get_speed()]
        return speeds
