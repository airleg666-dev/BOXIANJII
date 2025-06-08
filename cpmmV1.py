import time
from motorBase import ServoMotor, StepperMotor


class VerticalCutModule:

    def __init__(self):
        self.up_servo_motor = None
        self.dn_servo_motor = None
        self.up_stepper_motor = None
        self.dn_stepper_motor = None

    def connect_motors(self, up_servo_port=None, up_servo_addr=None, dn_servo_port=None, dn_servo_addr=None,
                       up_stepper_port=None, up_stepper_addr=None, dn_stepper_port=None, dn_stepper_addr=None):
        if up_servo_port and up_servo_addr:
            self.up_servo_motor = ServoMotor('VE-UP SERVO', up_servo_port, up_servo_addr)
        if dn_servo_port and dn_servo_addr:
            self.dn_servo_motor = ServoMotor('VE-DN SERVO', dn_servo_port, dn_servo_addr)
        if up_stepper_port and up_stepper_port:
            self.up_stepper_motor = StepperMotor('VE-UP STEPPER', up_stepper_port, up_stepper_addr)
            self.up_stepper_motor.basic_offset = 5.90
        if dn_stepper_port and dn_stepper_addr:
            self.dn_stepper_motor = StepperMotor('VE-DN STEPPER', dn_stepper_port, dn_stepper_addr)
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


class RotationalCutModule:

    def __init__(self):
        self.up_servo_motor = None
        self.dn_servo_motor = None
        self.up_stepper_motor = None
        self.dn_stepper_motor = None
        self.ro_stepper_motor = None

    def connect_motors(self, up_servo_port=None, up_servo_addr=None, dn_servo_port=None, dn_servo_addr=None,
                       up_stepper_port=None, up_stepper_addr=None, dn_stepper_port=None, dn_stepper_addr=None,
                       ro_stepper_port=None, ro_stepper_addr=None):
        if up_servo_port and up_servo_addr:
            self.up_servo_motor = ServoMotor('RO-UP SERVO', up_servo_port, up_servo_addr)
        if dn_servo_port and dn_servo_addr:
            self.dn_servo_motor = ServoMotor('RO-DN SERVO', dn_servo_port, dn_servo_addr)
        if up_stepper_port and up_stepper_port:
            self.up_stepper_motor = StepperMotor('RO-UP STEPPER', up_stepper_port, up_stepper_addr)
            self.up_stepper_motor.range = [0, 18.0]
            self.up_stepper_motor.basic_offset = 4.50
        if dn_stepper_port and dn_stepper_addr:
            self.dn_stepper_motor = StepperMotor('RO-DN STEPPER', dn_stepper_port, dn_stepper_addr)
            self.dn_stepper_motor.range = [0, 18.0]
            self.dn_stepper_motor.basic_offset = 4.70 - 3.0
        if ro_stepper_port and ro_stepper_addr:
            self.ro_stepper_motor = StepperMotor('RO-RO STEPPER', ro_stepper_port, ro_stepper_addr)
            self.ro_stepper_motor.linear_travel = 1.0
            self.ro_stepper_motor.range = [-2, 2]

    def set_speeds(self, up_servo_speed=None, dn_servo_speed=None, up_stepper_speed=None, dn_stepper_speed=None,
                   ro_stepper_speed=None):
        if self.up_servo_motor and up_servo_speed:
            self.up_servo_motor.set_speed(up_servo_speed)
        if self.dn_servo_motor and dn_servo_speed:
            self.dn_servo_motor.set_speed(dn_servo_speed)
        if self.up_stepper_motor and up_stepper_speed:
            self.up_stepper_motor.set_speed(up_stepper_speed)
        if self.dn_stepper_motor and dn_stepper_speed:
            self.dn_stepper_motor.set_speed(dn_stepper_speed)
        if self.ro_stepper_motor and ro_stepper_speed:
            self.ro_stepper_motor.set_speed(ro_stepper_speed)

    def set_positions(self, up_servo_pos=None, dn_servo_pos=None, up_stepper_pos=None, dn_stepper_pos=None,
                      ro_stepper_pos=None, wait=False):
        if self.up_stepper_motor and up_stepper_pos:
            self.up_stepper_motor.set_target_pos(up_stepper_pos, 100, 1, 0, wait)
        if self.dn_stepper_motor and dn_stepper_pos:
            self.dn_stepper_motor.set_target_pos(dn_stepper_pos, 100, 1, 0, wait)
        if self.ro_stepper_motor and ro_stepper_pos:
            self.ro_stepper_motor.set_target_pos(ro_stepper_pos, 100, 1, 0, wait)

    def set_stops(self, up_servo_stop=False, dn_servo_stop=False, up_stepper_stop=False, dn_stepper_stop=False,
                  ro_stepper_stop=False):
        if self.up_servo_motor and up_servo_stop:
            self.up_servo_motor.set_stop()
        if self.dn_servo_motor and dn_servo_stop:
            self.dn_servo_motor.set_stop()
        if self.up_stepper_motor and up_stepper_stop:
            self.up_stepper_motor.set_stop()
        if self.dn_stepper_motor and dn_stepper_stop:
            self.dn_stepper_motor.set_stop()
        if self.ro_stepper_motor and ro_stepper_stop:
            self.ro_stepper_motor.set_stop()

    def set_knife_distance(self, distance=None, up_stepper_pos=None, dn_stepper_pos=None, wait=False):
        if self.up_stepper_motor and self.dn_stepper_motor:
            if distance:
                up_stepper_pos = 25.0 - distance / 2.0 - self.up_stepper_motor.basic_offset
                dn_stepper_pos = 25.0 - distance / 2.0 - self.dn_stepper_motor.basic_offset
            self.set_positions(up_stepper_pos=up_stepper_pos, dn_stepper_pos=dn_stepper_pos, wait=wait)

    def set_homing(self):
        self.ro_stepper_motor.set_speed(4)
        time.sleep(4)
        self.ro_stepper_motor.set_stop()
        self.ro_stepper_motor.homing()

    def get_angles(self):
        angles = [0 if not self.up_stepper_motor else self.up_stepper_motor.get_angle(),
                  0 if not self.dn_stepper_motor else self.dn_stepper_motor.get_angle(),
                  0 if not self.ro_stepper_motor else self.ro_stepper_motor.get_angle()]
        return angles

    def get_currents(self):
        currents = [0 if not self.up_stepper_motor else self.up_stepper_motor.get_current(),
                    0 if not self.dn_stepper_motor else self.dn_stepper_motor.get_current(),
                    0 if not self.ro_stepper_motor else self.ro_stepper_motor.get_current()]
        return currents

    def get_speeds(self):
        speeds = [0 if not self.up_servo_motor else self.up_servo_motor.get_speed(),
                  0 if not self.dn_servo_motor else self.dn_servo_motor.get_speed()]
        return speeds


class TransmitModule:

    def __init__(self):
        self.up_servo_motor = None  # 上传送带
        self.dn_servo_motor = None  # 下传送带
        self.lft_stepper_motor = None  # 左步进
        self.mid_stepper_motor = None  # 中间步进
        self.rgt_stepper_motor = None  # 右步进
        self.trs_stepper_motor = None  # 传输步进

    def connect_motors(self, up_servo_port=None, up_servo_addr=None, dn_servo_port=None, dn_servo_addr=None,
                       lft_stepper_port=None, lft_stepper_addr=None, mid_stepper_port=None, mid_stepper_addr=None,
                       rgt_stepper_port=None, rgt_stepper_addr=None, trs_stepper_port=None, trs_stepper_addr=None):
        if up_servo_port and up_servo_addr:
            self.up_servo_motor = ServoMotor('TR-UP SERVO', up_servo_port, up_servo_addr)
        if dn_servo_port and dn_servo_addr:
            self.dn_servo_motor = ServoMotor('TR-DN SERVO', dn_servo_port, dn_servo_addr)
        if lft_stepper_port and lft_stepper_addr:
            self.lft_stepper_motor = StepperMotor('TR-LFT STEPPER', lft_stepper_port, lft_stepper_addr)
            self.lft_stepper_motor.linear_travel = 4.0
            self.lft_stepper_motor.range = [0, 37.5]
        if mid_stepper_port and mid_stepper_addr:
            self.mid_stepper_motor = StepperMotor('TR-MID STEPPER', mid_stepper_port, mid_stepper_addr)
            self.mid_stepper_motor.linear_travel = 4.0
            self.mid_stepper_motor.range = [0, 37.5]
        if rgt_stepper_port and rgt_stepper_addr:
            self.rgt_stepper_motor = StepperMotor('TR-RGT STEPPER', rgt_stepper_port, rgt_stepper_addr)
            self.rgt_stepper_motor.linear_travel = 4.0
            self.rgt_stepper_motor.range = [0, 37.5]
        if trs_stepper_port and trs_stepper_addr:
            self.trs_stepper_motor = StepperMotor('TR-TRS STEPPER', trs_stepper_port, trs_stepper_addr)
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

    def set_positions(self, up_servo_pos=None, dn_servo_pos=None, lft_stepper_pos=None, mid_stepper_pos=None,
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
                time.sleep(0.5)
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
                time.sleep(0.5)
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


class UnwrapModule:

    def __init__(self):
        self.fst_up_stepper_motor = None  # 左上
        self.fst_dn_stepper_motor = None  # 左下
        self.cut_up_stepper_motor = None  # 右上
        self.cut_dn_stepper_motor = None  # 右下
        self.rotate_servo_motor = None  # 旋转电机

    def cut_once(self, fst_up_pos=50, fst_dn_pos=50, inner_diameter=30, outer_diameter=30):
        self.set_positions(fst_up_stepper_pos=fst_up_pos, fst_dn_stepper_pos=fst_dn_pos, wait=True)
        self.set_speeds(rotate_servo_speed=1800)
        self.set_knife_distance(r=outer_diameter, speed=100, wait=True)
        self.set_knife_distance(r=inner_diameter, speed=25, wait=True)
        time.sleep(3)
        self.set_stops(rotate_servo_stop=True)
        self.set_knife_distance(r=30, speed=100, wait=True)
        self.set_knife_distance(r=40, speed=100, wait=False)
        self.set_positions(fst_up_stepper_pos=fst_dn_pos - 10, fst_dn_stepper_pos=fst_dn_pos - 10, wait=True)
        self.set_positions(fst_up_stepper_pos=fst_dn_pos - 20, fst_dn_stepper_pos=fst_dn_pos - 20, wait=False)

    def connect_motors(self, fst_up_stepper_port=None, fst_up_stepper_addr=None, fst_dn_stepper_port=None,
                       fts_dn_stepper_addr=None, cut_up_stepper_port=None, cut_up_stepper_addr=None,
                       cut_dn_stepper_port=None, cut_dn_stepper_addr=None, rotate_servo_port=None,
                       rotate_servo_addr=None):
        if fst_up_stepper_port and fst_up_stepper_addr:
            self.fst_up_stepper_motor = StepperMotor('UN-FST UP STEPPER', fst_up_stepper_port, fst_up_stepper_addr)
        if fst_dn_stepper_port and fts_dn_stepper_addr:
            self.fst_dn_stepper_motor = StepperMotor('UN-FST DN STEPPER', fst_dn_stepper_port, fts_dn_stepper_addr)
        if cut_up_stepper_port and cut_up_stepper_addr:
            self.cut_up_stepper_motor = StepperMotor('UN-CUT UP STEPPER', cut_up_stepper_port, cut_up_stepper_addr)
            self.cut_up_stepper_motor.range = [0, 35.0]
            self.cut_up_stepper_motor.basic_offset = 7.16
        if cut_dn_stepper_port and cut_dn_stepper_addr:
            self.cut_dn_stepper_motor = StepperMotor('UN-CUT DN STEPPER', cut_dn_stepper_port, cut_dn_stepper_addr)
            self.cut_dn_stepper_motor.range = [0, 35.0]
            self.cut_dn_stepper_motor.basic_offset = 6.20
        if rotate_servo_port and rotate_servo_addr:
            self.rotate_servo_motor = ServoMotor('UN-ROTATE SERVO', rotate_servo_port, rotate_servo_addr)

    def set_speeds(self, rotate_servo_speed=None):
        if self.rotate_servo_motor and rotate_servo_speed:
            self.rotate_servo_motor.set_speed(rotate_servo_speed)

    def set_positions(self, fst_up_stepper_pos=None, fst_dn_stepper_pos=None, cut_up_stepper_pos=None,
                      cut_dn_stepper_pos=None, rotate_servo_pos=None, wait=False):
        if self.fst_up_stepper_motor and fst_up_stepper_pos:
            self.fst_up_stepper_motor.set_target_pos(fst_up_stepper_pos, 100, 1)
        if self.fst_dn_stepper_motor and fst_dn_stepper_pos:
            self.fst_dn_stepper_motor.set_target_pos(fst_dn_stepper_pos, 100, 1)
        if self.cut_up_stepper_motor and cut_up_stepper_pos:
            self.cut_up_stepper_motor.set_target_pos(cut_up_stepper_pos, 100, 1)
        if self.cut_dn_stepper_motor and cut_dn_stepper_pos:
            self.cut_dn_stepper_motor.set_target_pos(cut_dn_stepper_pos, 100, 1)

        if wait:
            if self.fst_up_stepper_motor and fst_up_stepper_pos:
                self.fst_up_stepper_motor.wait()
            if self.fst_dn_stepper_motor and fst_dn_stepper_pos:
                self.fst_dn_stepper_motor.wait()
            if self.cut_up_stepper_motor and cut_up_stepper_pos:
                self.cut_up_stepper_motor.wait()
            if self.cut_dn_stepper_motor and cut_dn_stepper_pos:
                self.cut_dn_stepper_motor.wait()

    def set_stops(self, rotate_servo_stop=False):
        if self.rotate_servo_motor and rotate_servo_stop:
            self.rotate_servo_motor.set_stop()

    def set_knife_distance(self, r=None, speed=100, wait=False):
        if self.cut_up_stepper_motor and self.cut_dn_stepper_motor:
            if r:
                delta_d = (15 * 2 ** 0.5 - r) * 2 ** 0.5
                up_stepper_pos = 30 + delta_d / 2.0 - self.cut_up_stepper_motor.basic_offset
                dn_stepper_pos = 30 + delta_d / 2.0 - self.cut_dn_stepper_motor.basic_offset
                self.cut_up_stepper_motor.set_target_pos(up_stepper_pos, speed, 1)
                self.cut_dn_stepper_motor.set_target_pos(dn_stepper_pos, speed, 1)
                if wait:
                    self.cut_up_stepper_motor.wait()
                    self.cut_dn_stepper_motor.wait()

    def get_angles(self):
        angles = [0 if not self.fst_up_stepper_motor else self.fst_up_stepper_motor.get_angle(),
                  0 if not self.fst_dn_stepper_motor else self.fst_dn_stepper_motor.get_angle(),
                  0 if not self.cut_up_stepper_motor else self.cut_up_stepper_motor.get_angle(),
                  0 if not self.cut_dn_stepper_motor else self.cut_dn_stepper_motor.get_angle()]
        return angles

    def get_currents(self):
        currents = [0 if not self.fst_up_stepper_motor else self.fst_up_stepper_motor.get_current(),
                    0 if not self.fst_dn_stepper_motor else self.fst_dn_stepper_motor.get_current(),
                    0 if not self.cut_up_stepper_motor else self.cut_up_stepper_motor.get_current(),
                    0 if not self.cut_dn_stepper_motor else self.cut_dn_stepper_motor.get_current()]
        return currents

    def get_speeds(self):
        speeds = [0 if not self.rotate_servo_motor else self.rotate_servo_motor.get_speed()]
        return speeds
