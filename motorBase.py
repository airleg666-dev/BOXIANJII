import os.path
import sqlite3
import time

import serial
import logging
import crcmod
from threading import Lock
import numpy as np

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')


class DatabaseManager:
    """SQLite 连接单例，所有 Motor 实例共享一个连接"""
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


class SerialPortManager:
    _instances = {}
    _locks = {}
    _class_lock = Lock()

    @classmethod
    def get_instance(cls, port_name, baudrate=19200):
        with cls._class_lock:
            if port_name not in cls._instances:
                cls._locks[port_name] = Lock()
                try:
                    timeout = 0.03 if baudrate <= 19200 else 0.01
                    ser = serial.Serial(port_name, baudrate=baudrate, timeout=timeout)
                    cls._instances[port_name] = ser
                except Exception as e:
                    logging.error(f"Failed to open serial port {port_name}: {e}")
                    del cls._locks[port_name]
                    raise
            return cls._instances[port_name], cls._locks[port_name]

    @classmethod
    def close_port(cls, port_name):
        with cls._class_lock:
            if port_name in cls._instances:
                if cls._instances[port_name] and cls._instances[port_name].is_open:
                    cls._instances[port_name].close()
                del cls._instances[port_name]
            if port_name in cls._locks:
                del cls._locks[port_name]

    @classmethod
    def close_all(cls):
        with cls._class_lock:
            for port_name in list(cls._instances.keys()):
                cls.close_port(port_name)


class Modbus485:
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
            self._logger.error(f'Serial port {port} unavailable, motor {addr} offline')

    def send_command(self, command: bytes, recv=True, special_addr=None) -> bytes:
        if self.serial_port is None or self._lock is None:
            return bytes([])
        if not self.serial_port.is_open:
            self._logger.warning('Serial Port is not opened')
            return bytes([])

        frame = bytes([self.addr if special_addr is None else special_addr]) + command
        crc = self._crc_module(frame)
        frame += crc.to_bytes(2, 'little')
        # print(frame)

        with self._lock:
            self.serial_port.write(frame)
            response = self.serial_port.read(36)
            return response


class Motor:

    def __init__(self, motor_name='MOTOR', port='COM3', addr=0x01):
        self.motor_name = motor_name
        self._speed = 0.0
        self._position = 0.0
        self._logger = logging.getLogger('Motor {0}'.format(motor_name))
        self._modbus485 = Modbus485(port, addr)
        self._table_name = motor_name.replace(' ', '_').replace('-', '_')
        self._database_connection = DatabaseManager.get_connection()
        self._database_cursor = self._database_connection.cursor()
        create_table_sql = f'''
        CREATE TABLE IF NOT EXISTS {self._table_name}(
            operation TEXT NOT NULL,
            parameters TEXT NOT NULL,
            result TEXT,
            succeed TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        '''
        self._database_cursor.execute(create_table_sql)

    def log(self, operation: str, parameters: str, result: str, succeed: bool):
        insert_sql = f'''
        INSERT INTO {self._table_name} (operation, parameters, result, succeed)
        VALUES (?, ?, ?, ?);
        '''
        self._database_cursor.execute(insert_sql, (operation, parameters, result, succeed))
        self._database_connection.commit()

    def get_speed(self):
        return self._speed

    def get_position(self):
        return self._position


class ServoMotor(Motor):

    def __init__(self, motor_name='MOTOR', port='COM3', addr=0x01):
        super().__init__(motor_name, port, addr)
        self.enable_modbus()
        self.enable_output()
        self.set_stop()

    def enable_modbus(self):
        command = bytes([0x06, 0x00, 0x00, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form enable modbus:{recv.hex()}')
        self.log('ENABLE MODBUS', 'ENABLE', recv.hex(), len(recv) == 8 and recv[5] == 0x01)

    def enable_output(self):
        command = bytes([0x06, 0x00, 0x01, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form enable output:{recv.hex()}')
        self.log('ENABLE OUTPUT', 'ENABLE', recv.hex(), len(recv) == 8 and recv[5] == 0x01)

    def set_stop(self):
        self.set_speed(0)

    def set_speed(self, speed: int):
        if speed < 0:
            speed = 0xFFFFFFFF + speed + 1
        command = bytes([0x06, 0x00, 0x02]) + (speed & 0xFFFF).to_bytes(2, 'big')
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form set speed:{recv.hex()}')
        self.log('SET SPEED', str(speed), recv.hex(), len(recv) == 8 and recv[5] == 0x01)

    def get_speed(self):
        command = bytes([0x03, 0x00, 0x10, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form get speed:{recv.hex()}')
        if len(recv) == 7:
            speed = int.from_bytes(recv[3:5], 'big', signed=True) / 10.0
        else:
            speed = 0.0
        self.log('GET SPEED', 'NONE', str(speed), len(recv) == 7)
        return speed

    def get_abs_position(self):
        command = bytes([0x03, 0x00, 0x16, 0x00, 0x02])
        recv = self._modbus485.send_command(command)
        if len(recv) < 7:
            return 0
        p_cnt_bytes = [recv[5], recv[6], recv[3], recv[4]]
        p = int.from_bytes(p_cnt_bytes, 'big', signed=True)
        # self.log('GET SPEED', str(speed), 'SUCCESS' if len(recv) == 7 else 'FAILED')
        return p

    def set_pulse_cnt(self, pulse_count):
        if pulse_count < 0:
            pulse_count = 0xFFFFFFFF + pulse_count + 1
        command = bytes([0x10, 0x00, 0x0C, 0x00, 0x02, 0x04])
        command += (pulse_count & 0xFFFF).to_bytes(2, 'big') + (pulse_count >> 16).to_bytes(2, 'big')
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form set pulse cnt:{recv.hex()}')


class StepperMotor(Motor):

    def __init__(self, motor_name='MOTOR', port='COM3', addr=0x01):
        super().__init__(motor_name, port, addr)
        self._target_angle = None
        self.linear_travel = 2.0
        self.basic_offset = 0.0
        self.range = [0.0, 100.0]
        self.divide = 16
        self.set_stop()
        self.get_driver_parameters()

    def homing(self, sync=0):
        command = bytes([0x10, 0x00, 0x9A, 0x00, 0x01, 0x02])
        command += bytes([0x03, sync])  # 限位回零 ， sync
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form homing:{recv.hex()}')

    def wait(self, wait=True):
        wait_time = 0
        while wait_time < 100 and wait:
            diff = self.get_angle_diff()
            if diff < 4.0:
                self._logger.info(f'Reached target position difference:{diff}')
                break
            # else:
            #     self._logger.info(f'difference:{diff}')

            wait_time += 1
            time.sleep(0.5)

    def set_zero_pos(self):
        command = bytes([0x06, 0x00, 0x0A, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form set zero pos:{recv.hex()}')

    def set_stop(self):
        command = bytes([0x10, 0x00, 0xFE, 0x00, 0x01, 0x02, 0x98, 0x00])
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form set stop:{recv.hex()}')

    def set_speed(self, speed=0, sync=0):
        d = 0 if speed > 0 else 1
        speed = abs(speed)

        command = bytes([0x10, 0x00, 0xF6, 0x00, 0x03, 0x06])
        command += bytes([d, 0])  # 方向,加速度
        command += speed.to_bytes(2, 'big')  # RPM
        command += bytes([sync, 0])  # 多机标志

        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form set speed:{recv.hex()}')

    def set_pulse_cnt(self, pulse_count=0, rpm=100, abs_mode=0, sync=0):
        command = bytes([0x10, 0x00, 0xFD, 0x00, 0x05, 0x0A])
        d = 0 if pulse_count > 0 else 1
        pulse_count = abs(pulse_count)

        if not isinstance(rpm, int):
            rpm = int(rpm)

        command += bytes([d, 0])
        command += rpm.to_bytes(2, 'big')
        command += (pulse_count & 0xFFFF).to_bytes(4, 'big')
        command += bytes([abs_mode, sync])
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form set pulse cnt:{recv.hex()}')

    def set_target_pos(self, mm=0.0, rpm=200, abs_mode=0, sync=0, wait=False):
        if mm < self.range[0]:
            mm = self.range[0]
        elif mm > self.range[1]:
            mm = self.range[1]

        self._target_angle = mm / self.linear_travel * 360.0
        p = int(mm / self.linear_travel * 360.0 / 1.8 * self.divide)
        self._logger.info(f'Set target pos:{mm}mm, p cnt:{p}')
        self.set_pulse_cnt(p, rpm, abs_mode, sync)

        if wait:
            self.wait()

    def set_target_angle(self, angle=0.0, rpm=100, abs_mode=0, sync=0, wait=False):
        self._target_angle = angle
        p = angle / 1.8 * self.divide
        self.set_pulse_cnt(int(p), rpm, 1, sync)

    def send_sync_cmd(self):
        command = bytes([0x10, 0x00, 0xFF, 0x00, 0x01, 0x02, 0x66, 0x00])
        recv = self._modbus485.send_command(command, special_addr=0x00)

        # self._logger.info(f'Recv send sync:{recv.hex()}')

    def unlock_block_protect(self):
        command = bytes([0x06, 0x00, 0x0E, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        self._logger.info(f'Recv form unlock block protect:{recv.hex()}')

    def get_state(self):
        command = bytes([0x04, 0x00, 0x3A, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        self._logger.info(f'Recv form unlock block protect:{recv.hex()}')
        if len(recv) > 5:
            x = recv[4]
            enable_flag = x & 0x01
            reach_flag = x & 0x02
            block_flag = x & 0x04
            block_protect_flag = x & 0x08
            state = [enable_flag, reach_flag, block_flag, block_protect_flag]
        else:
            state = [False * 4]
        return state

    def get_current(self):
        command = bytes([0x04, 0x00, 0x27, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        if len(recv) > 6:
            current = int.from_bytes(recv[3:5], 'big')
        else:
            current = 0
        return current

    def get_encoder_cnt(self):
        command = bytes([0x04, 0x00, 0x31, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        self._logger.info(f'Recv form get encoder cnt:{recv.hex()}')
        cnt = int.from_bytes(recv[3:4], 'big')
        return cnt

    def get_angle(self):
        command = bytes([0x04, 0x00, 0x36, 0x00, 0x03])
        recv = self._modbus485.send_command(command)
        # self._logger.info(f'Recv form get pos:{recv.hex()}')
        if len(recv) > 10:
            # print('angle bytes', recv[5:9].hex())
            pos = int.from_bytes(recv[5:9], 'big')
            d = 1 if recv[4] == 0 else -1
            angle = pos / 65536.0 * 360
            return angle * d
        return 0

    def get_angle_diff(self):
        angle = self.get_angle()
        if self._target_angle is None:
            self._target_angle = angle
        return abs(self._target_angle - angle)

    def get_position(self):
        command = bytes([0x04, 0x00, 0x36, 0x00, 0x03])
        recv = self._modbus485.send_command(command)
        pos = int.from_bytes(recv[5:9], 'big')
        d = 1 if recv[4] == 0 else -1
        angle = pos / 65536.0 * 360 * d
        p = angle / 360.0 * self.linear_travel + self.basic_offset
        return p

    def get_set_zero_status(self):
        command = bytes([0x04, 0x00, 0x3B, 0x00, 0x01])
        recv = self._modbus485.send_command(command)
        self._logger.info(f'Recv form get set zero res:{recv.hex()}')
        return recv[4]

    def get_driver_parameters(self):
        command = bytes([0x04, 0x00, 0x42, 0x00, 0x0F])
        recv = self._modbus485.send_command(command)
        self._logger.info(f'Recv form get paras:{recv.hex()}')
        if len(recv) > 10:
            self.divide = int(recv[10])
            self._logger.info(f'Set divide to {self.divide}')
        return recv


if __name__ == '__main__':
    # m485 = Modbus485('COM7', 0x01)
    #
    # command = bytes([0x06, 0x00, 0x00, 0x00, 0x01])
    # recv = m485.send_command(command)
    # print(f'Recv form enable modbus:{recv}')

    # command = bytes([0x06, 0x00, 0x0A, 0x00, 0x01])
    # recv = m485.send_command(command)
    # print(f'Recv form set zero pos:{recv}')

    # m = ServoMotor('Up Cut', 'COM7', 0x01)
    # m.enable_modbus()
    # m.enable_output()
    # m.set_speed(10)
    # time.sleep(10)
    # m.set_speed(0)

    up_stepper_motor = StepperMotor('UP STEPPER', 'COM3', 0x01)
    up_stepper_motor.set_stop()
    up_stepper_motor.set_speed(100, 1)
    time.sleep(5)
    up_stepper_motor.set_stop()

    pass
