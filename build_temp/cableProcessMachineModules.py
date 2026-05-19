import time
from motorBase import ServoMotor, StepperMotor
import datetime  # 用于生成时间戳文件名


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
                self.lft_stepper_motor.basic_offset = 0.5
                self.lft_stepper_motor.range = [0, 25.0]
            if mid_stepper_addr:
                self.mid_stepper_motor = StepperMotor('TR-MID STEPPER', port, mid_stepper_addr)
                self.mid_stepper_motor.linear_travel = 4.0
                self.mid_stepper_motor.basic_offset = 5.60
                self.mid_stepper_motor.range = [0, 25.0]
            if rgt_stepper_addr:
                self.rgt_stepper_motor = StepperMotor('TR-RGT STEPPER', port, rgt_stepper_addr)
                self.rgt_stepper_motor.linear_travel = 4.0
                self.rgt_stepper_motor.basic_offset = 5.20
                self.rgt_stepper_motor.range = [0, 25.0]
            if trs_stepper_addr:
                self.trs_stepper_motor = StepperMotor('TR-TRS STEPPER', port, trs_stepper_addr)
                self.trs_stepper_motor.linear_travel = 2.6
                self.trs_stepper_motor.basic_offset = 5.80
                self.trs_stepper_motor.range = [0, 25.0]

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
            self.lft_stepper_motor.set_target_pos(lft_stepper_pos, 200, 1)
            time.sleep(0.2)
        if self.mid_stepper_motor and mid_stepper_pos:
            self.mid_stepper_motor.set_target_pos(mid_stepper_pos, 200, 1)
            time.sleep(0.2)
        if self.rgt_stepper_motor and rgt_stepper_pos:
            self.rgt_stepper_motor.set_target_pos(rgt_stepper_pos, 200, 1)
            time.sleep(0.2)
        if self.trs_stepper_motor and trs_stepper_pos:
            self.trs_stepper_motor.set_target_pos(trs_stepper_pos, 200, 1)
            time.sleep(0.2)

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
            target_p_cnt = current_p_cnt + millimeter * -(5720.23 - 77.63)
            while current_p_cnt > target_p_cnt:
                time.sleep(0.05)
                current_p_cnt = self.up_servo_motor.get_abs_position()
            self.set_stops(up_servo_stop=True, dn_servo_stop=True)

    def set_back(self, speed=100, transmit_time=None, millimeter=None):
        self.set_speeds(up_servo_speed=speed, dn_servo_speed=speed)
        if transmit_time:
            time.sleep(transmit_time)
            self.set_stops(up_servo_stop=True, dn_servo_stop=True)
        if millimeter:
            current_p_cnt = self.up_servo_motor.get_abs_position()
            target_p_cnt = current_p_cnt - millimeter * -(5720.23 - 77.63)
            while current_p_cnt < target_p_cnt:
                time.sleep(0.05)
                current_p_cnt = self.up_servo_motor.get_abs_position()
            self.set_stops(up_servo_stop=True, dn_servo_stop=True)

    # def move(self, millimeter, speed=100, tolerance_mm=1.5, max_adjustments=8):
    #     millimeter = millimeter*-1.0
    #     # ========== 调试日志初始化 ==========
    #     log_filename = f"move_debug_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    #
    #     def write_log(content, print_console=True):
    #         try:
    #             with open(log_filename, 'a', encoding='utf-8') as f:
    #                 f.write(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {content}\n")
    #             if print_console:
    #                 print(f"[调试日志] {content}")
    #         except Exception as e:
    #             print(f"[日志写入失败] {e}")
    #
    #     # ========== 常量与参数初始化 ==========
    #     PULSE_PER_MM = 5720.23
    #     TOLERANCE_PULSE = tolerance_mm * PULSE_PER_MM
    #     SPEED_THRESHOLD = 50
    #     DECELERATION_FACTOR = 5
    #     MAX_ADJUSTMENTS = max_adjustments
    #
    #     initial_p = self.up_servo_motor.get_abs_position()
    #     current_p = initial_p
    #     # 目标位置计算逻辑（保持不变，验证值已匹配设定距离）
    #     target_p = current_p + millimeter * PULSE_PER_MM
    #     adjustment_count = 0
    #     last_direction = None
    #     prev_error = float('inf')
    #     stable_counter = 0
    #
    #     # ========== 初始化日志 ==========
    #     write_log("===== 初始化参数 =====")
    #     write_log(f"设定移动距离(mm)：{millimeter}")
    #     write_log(f"基础速度：{speed} | 允许误差(mm)：{tolerance_mm} | 最大调整次数：{max_adjustments}")
    #     write_log(f"脉冲/毫米：{PULSE_PER_MM} | 允许误差(脉冲)：{TOLERANCE_PULSE} | 速度阈值：{SPEED_THRESHOLD}")
    #     write_log(f"初始位置(脉冲)：{initial_p} | 目标位置(脉冲)：{target_p}")
    #     write_log(f"目标位置验证：(目标位置-初始位置)/PULSE_PER_MM = {(target_p - initial_p) / PULSE_PER_MM:.4f}mm")
    #     # 明确修正后的硬件逻辑映射
    #     write_log(f"硬件逻辑：正转(up负/dn正)→脉冲减小 | 反转(up正/dn负)→脉冲增大；error>0→需反转（脉冲增大） | error<0→需正转（脉冲减小）")
    #
    #     try:
    #         write_log("===== 进入闭环控制循环 =====")
    #         while adjustment_count <= MAX_ADJUSTMENTS:
    #             # 获取实时状态
    #             current_p = self.up_servo_motor.get_abs_position()
    #             current_speed = self.up_servo_motor.get_speed()
    #             # 误差定义：目标-当前，正数=需增大脉冲（反转），负数=需减小脉冲（正转）
    #             error = target_p - current_p
    #             # 已移动距离（正数=向目标移动，负数=反向移动）
    #             moved_mm = (current_p - initial_p) / PULSE_PER_MM
    #             remaining_mm = millimeter - moved_mm
    #
    #             # 写入本轮数据
    #             write_log(f"【循环{adjustment_count + 1}】")
    #             write_log(f"当前位置(脉冲)：{current_p} | 当前速度：{current_speed}")
    #             write_log(f"位置误差(脉冲)：{error:.2f} | 位置误差(mm)：{error / PULSE_PER_MM:.4f}")
    #             write_log(f"已移动距离(mm)：{moved_mm:.4f} | 剩余距离(mm)：{remaining_mm:.4f}")
    #
    #             # 停止条件
    #             if abs(error) <= TOLERANCE_PULSE and abs(current_speed) <= SPEED_THRESHOLD:
    #                 write_log(f"✅ 满足停止条件：误差≤{TOLERANCE_PULSE}脉冲 且 速度≤{SPEED_THRESHOLD}")
    #                 self.set_stops(up_servo_stop=True, dn_servo_stop=True)
    #                 break
    #
    #             # 误差趋势监测（仅误差增大超5%计数，减小则重置）
    #             error_increase_ratio = abs(error) / abs(prev_error) if abs(prev_error) != 0 else 1
    #             if error_increase_ratio > 1.05:
    #                 adjustment_count += 1
    #                 write_log(f"⚠️  误差增大超5%，调整次数+1 → {adjustment_count}")
    #                 if adjustment_count > MAX_ADJUSTMENTS:
    #                     write_log(f"❌ 超过最大调整次数({MAX_ADJUSTMENTS})，退出循环")
    #                     break
    #             else:
    #                 adjustment_count = 0  # 误差减小/稳定，重置计数
    #
    #             # ========== 核心修正：误差与速度方向的映射逻辑（彻底颠倒） ==========
    #             # error>0：目标脉冲>当前脉冲→需增大脉冲→反转（up正/dn负）
    #             # error<0：目标脉冲<当前脉冲→需减小脉冲→正转（up负/dn正）
    #             new_direction = 'forward' if error > 0 else 'backward'  # forward=向目标移动（反转），backward=过冲微调（正转）
    #             speed_ratio = min(1.0, abs(error) / (DECELERATION_FACTOR * TOLERANCE_PULSE))
    #             dynamic_speed = int(speed * speed_ratio)
    #
    #             if new_direction == 'forward':
    #                 up_servo_speed = dynamic_speed  # 反转：up正速度→脉冲增大
    #                 dn_servo_speed = -dynamic_speed  # 反转：dn负速度→脉冲增大
    #             else:
    #                 up_servo_speed = -dynamic_speed  # 正转：up负速度→脉冲减小
    #                 dn_servo_speed = dynamic_speed  # 正转：dn正速度→脉冲减小
    #
    #             write_log(
    #                 f"运动方向：{new_direction}（{'向目标移动/反转' if new_direction == 'forward' else '过冲微调/正转'}） | 减速系数：{speed_ratio:.4f} | up速度：{up_servo_speed} | dn速度：{dn_servo_speed}")
    #
    #             # 更新电机参数（仅方向/速度变化时）
    #             if new_direction != last_direction or up_servo_speed != current_speed or dn_servo_speed != current_speed:
    #                 write_log(f"🔄 更新电机参数：方向={new_direction} | up速度={up_servo_speed} | dn速度={dn_servo_speed}")
    #                 self.set_speeds(up_servo_speed=up_servo_speed, dn_servo_speed=dn_servo_speed)
    #                 last_direction = new_direction
    #
    #             # 稳定计数器（预稳定区减速/制动）
    #             if abs(error) < TOLERANCE_PULSE * 1.5:
    #                 stable_counter += 1
    #                 write_log(f"📌 预稳定区，稳定计数器：{stable_counter}")
    #                 if stable_counter >= 3:
    #                     # 预稳定区减速至20%（同步保持速度符号）
    #                     decel_up_speed = int(up_servo_speed * 0.2)
    #                     decel_dn_speed = int(dn_servo_speed * 0.2)
    #                     self.set_speeds(up_servo_speed=decel_up_speed, dn_servo_speed=decel_dn_speed)
    #                 if stable_counter > 5:
    #                     write_log(f"🛑 连续5次预稳定区，主动制动")
    #                     self.set_speeds(up_servo_speed=0, dn_servo_speed=0)
    #             else:
    #                 stable_counter = 0
    #                 write_log(f"🚫 离开预稳定区，计数器重置")
    #
    #             prev_error = error
    #             time.sleep(0.05)
    #
    #     finally:
    #         # 最终状态汇总
    #         self.set_stops(up_servo_stop=True, dn_servo_stop=True)
    #         final_p = self.up_servo_motor.get_abs_position()
    #         final_error_pulse = target_p - final_p
    #         final_error_mm = final_error_pulse / PULSE_PER_MM
    #         actual_moved_mm = (final_p - initial_p) / PULSE_PER_MM
    #         distance_diff = millimeter - actual_moved_mm
    #
    #         write_log("===== 最终状态汇总 =====")
    #         write_log(f"初始位置：{initial_p} | 最终位置：{final_p} | 目标位置：{target_p}")
    #         write_log(f"最终误差(mm)：{final_error_mm:.4f} | 允许误差：{tolerance_mm}mm")
    #         write_log(f"设定移动：{millimeter}mm | 实际移动：{actual_moved_mm:.4f}mm | 差值：{distance_diff:.4f}mm")
    #
    #     write_log(f"===== 日志结束，文件：{log_filename} =====")
    #     return log_filename

    def move(self, millimeter, speed=100, tolerance_mm=1.5, max_adjustments=9-4):
        millimeter = millimeter * -1.0

        # ========== 常量与参数初始化 ==========
        PULSE_PER_MM = 5720.23 - 77.63
        TOLERANCE_PULSE = tolerance_mm * PULSE_PER_MM
        SPEED_THRESHOLD = 50
        DECELERATION_FACTOR = 5
        MAX_ADJUSTMENTS = max_adjustments

        initial_p = self.up_servo_motor.get_abs_position()
        current_p = initial_p
        # 目标位置计算逻辑（保持不变，验证值已匹配设定距离）
        target_p = current_p + millimeter * PULSE_PER_MM
        adjustment_count = 0
        last_direction = None
        prev_error = float('inf')
        stable_counter = 0

        try:
            while adjustment_count <= MAX_ADJUSTMENTS:
                # 获取实时状态
                current_p = self.up_servo_motor.get_abs_position()
                current_speed = self.up_servo_motor.get_speed()
                # 误差定义：目标-当前，正数=需增大脉冲（反转），负数=需减小脉冲（正转）
                error = target_p - current_p
                # 已移动距离（正数=向目标移动，负数=反向移动）
                moved_mm = (current_p - initial_p) / PULSE_PER_MM

                # 停止条件
                if abs(error) <= TOLERANCE_PULSE and abs(current_speed) <= SPEED_THRESHOLD:
                    self.set_stops(up_servo_stop=True, dn_servo_stop=True)
                    break

                # 误差趋势监测（仅误差增大超5%计数，减小则重置）
                error_increase_ratio = abs(error) / abs(prev_error) if abs(prev_error) != 0 else 1
                if error_increase_ratio > 1.05:
                    adjustment_count += 1
                    if adjustment_count > MAX_ADJUSTMENTS:
                        break
                else:
                    adjustment_count = 0  # 误差减小/稳定，重置计数

                # ========== 核心修正：误差与速度方向的映射逻辑（彻底颠倒）==========
                new_direction = 'forward' if error > 0 else 'backward'  # forward=反转（脉冲增大），backward=正转（脉冲减小）
                speed_ratio = min(1.0, abs(error) / (DECELERATION_FACTOR * TOLERANCE_PULSE))
                dynamic_speed = int(speed * speed_ratio)

                if new_direction == 'forward':
                    up_servo_speed = dynamic_speed  # 反转：up正速度→脉冲增大
                    dn_servo_speed = -dynamic_speed  # 反转：dn负速度→脉冲增大
                else:
                    up_servo_speed = -dynamic_speed  # 正转：up负速度→脉冲减小
                    dn_servo_speed = dynamic_speed  # 正转：dn正速度→脉冲减小

                # 更新电机参数（仅方向/速度变化时）
                if new_direction != last_direction or up_servo_speed != current_speed or dn_servo_speed != current_speed:
                    self.set_speeds(up_servo_speed=up_servo_speed, dn_servo_speed=dn_servo_speed)
                    last_direction = new_direction

                # 稳定计数器（预稳定区减速/制动）
                if abs(error) < TOLERANCE_PULSE * 1.5:
                    stable_counter += 1
                    if stable_counter >= 3:
                        # 预稳定区减速至20%（同步保持速度符号）
                        decel_up_speed = int(up_servo_speed * 0.2)
                        decel_dn_speed = int(dn_servo_speed * 0.2)
                        self.set_speeds(up_servo_speed=decel_up_speed, dn_servo_speed=decel_dn_speed)
                    if stable_counter > 5:
                        self.set_speeds(up_servo_speed=0, dn_servo_speed=0)
                else:
                    stable_counter = 0

                prev_error = error
                time.sleep(0.05)

        finally:
            # 无论如何最终都停机（原始代码就有两次保险停机，这里保留）
            self.set_stops(up_servo_stop=True, dn_servo_stop=True)

        # 原函数返回日志文件名，现日志已删除，可根据需要决定返回什么
        # 如果你的其他代码依赖返回值，建议改为返回实际移动距离或误差
        return None

    def get_angles(self):
        angles = [0 if not self.lft_stepper_motor else self.lft_stepper_motor.get_angle(),
                  0 if not self.mid_stepper_motor else self.mid_stepper_motor.get_angle(),
                  0 if not self.rgt_stepper_motor else self.rgt_stepper_motor.get_angle(),
                  0 if not self.trs_stepper_motor else self.trs_stepper_motor.get_angle(),
                  0 if not self.dn_servo_motor else self.dn_servo_motor.get_abs_position()]
        return angles

    def get_position(self):
        return self.dn_servo_motor.get_abs_position() / ( 5720.23 - 77.63 )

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
# class FastenModule:
#
#     def __init__(self):
#         self.fst_1_up_stepper = None  # 左上
#         self.fst_1_dn_stepper = None  # 左下
#         self.fst_2_up_stepper = None  # 左上
#         self.fst_2_dn_stepper = None  # 左下
#         self.fst_3_up_stepper = None  # 左上
#         self.fst_3_dn_stepper = None  # 左下
#
#     def connect_motors(self, port=None, fst_1_up_addr=None, fst_1_dn_addr=None, fst_2_up_addr=None, fst_2_dn_addr=None,
#                        fst_3_up_addr=None, fst_3_dn_addr=None, ):
#         if port:
#             if fst_1_up_addr:
#                 self.fst_1_up_stepper = StepperMotor('FST-1-UP', port, fst_1_up_addr)
#                 self.fst_1_up_stepper.basic_offset = 6.1
#                 self.fst_1_up_stepper.range = [0, 25]
#             if fst_1_dn_addr:
#                 self.fst_1_dn_stepper = StepperMotor('FST-1-DN', port, fst_1_dn_addr)
#                 self.fst_1_dn_stepper.basic_offset = 6.1
#             if fst_2_up_addr:
#                 self.fst_2_up_stepper = StepperMotor('FST-2-UP', port, fst_2_up_addr)
#                 self.fst_2_up_stepper.basic_offset = 5.0
#             if fst_2_dn_addr:
#                 self.fst_2_dn_stepper = StepperMotor('FST-2-DN', port, fst_2_dn_addr)
#                 self.fst_2_dn_stepper.basic_offset = 5.3
#             if fst_3_up_addr:
#                 self.fst_3_up_stepper = StepperMotor('FST-3-UP', port, fst_3_up_addr)
#                 self.fst_3_up_stepper.basic_offset = 4.7
#             if fst_3_dn_addr:
#                 self.fst_3_dn_stepper = StepperMotor('FST-3-DN', port, fst_3_dn_addr)
#                 self.fst_3_dn_stepper.basic_offset = 6.0
#
#     def set_up_level(self, up_level, p1_enable=True, p2_enable=True, p3_enable=True):
#         if self.fst_1_up_stepper and p1_enable:
#             self.fst_1_up_stepper.set_target_pos(up_level - self.fst_1_up_stepper.basic_offset, rpm=200, abs_mode=1)
#         if self.fst_2_up_stepper and p2_enable:
#             self.fst_2_up_stepper.set_target_pos(up_level - self.fst_2_up_stepper.basic_offset, rpm=200, abs_mode=1)
#         if self.fst_3_up_stepper and p3_enable:
#             self.fst_3_up_stepper.set_target_pos(up_level - self.fst_3_up_stepper.basic_offset, rpm=200, abs_mode=1)
#
#     def set_dn_level(self, dn_level, p1_enable=True, p2_enable=True, p3_enable=True):
#         if self.fst_1_dn_stepper and p1_enable:
#             self.fst_1_dn_stepper.set_target_pos(dn_level - self.fst_1_dn_stepper.basic_offset, rpm=200, abs_mode=1)
#         if self.fst_2_dn_stepper and p2_enable:
#             self.fst_2_dn_stepper.set_target_pos(dn_level - self.fst_2_dn_stepper.basic_offset, rpm=200, abs_mode=1)
#         if self.fst_3_dn_stepper and p3_enable:
#             self.fst_3_dn_stepper.set_target_pos(dn_level - self.fst_3_dn_stepper.basic_offset, rpm=200, abs_mode=1)
#
#     def wait(self):
#         if self.fst_1_up_stepper:
#             self.fst_1_up_stepper.wait()
#         if self.fst_1_dn_stepper:
#             self.fst_1_dn_stepper.wait()
#         if self.fst_2_up_stepper:
#             self.fst_2_up_stepper.wait()
#         if self.fst_2_dn_stepper:
#             self.fst_2_dn_stepper.wait()
#         if self.fst_3_up_stepper:
#             self.fst_3_up_stepper.wait()
#         if self.fst_3_dn_stepper:
#             self.fst_3_dn_stepper.wait()
#
#     def set_positions(self, fst_1_up_pos=None, fst_1_dn_pos=None, fst_2_up_pos=None, fst_2_dn_pos=None,
#                       fst_3_up_pos=None, fst_3_dn_pos=None, rpm=100, wait=False):
#         if self.fst_1_up_stepper and fst_1_up_pos:
#             self.fst_1_up_stepper.set_target_pos(fst_1_up_pos, rpm, 1)
#         if self.fst_1_dn_stepper and fst_1_dn_pos:
#             self.fst_1_dn_stepper.set_target_pos(fst_1_dn_pos, rpm, 1)
#         if self.fst_2_up_stepper and fst_2_up_pos:
#             self.fst_2_up_stepper.set_target_pos(fst_2_up_pos, rpm, 1)
#         if self.fst_2_dn_stepper and fst_2_dn_pos:
#             self.fst_2_dn_stepper.set_target_pos(fst_2_dn_pos, rpm, 1)
#         if self.fst_3_up_stepper and fst_3_up_pos:
#             self.fst_3_up_stepper.set_target_pos(fst_3_up_pos, rpm, 1)
#         if self.fst_3_dn_stepper and fst_3_dn_pos:
#             self.fst_3_dn_stepper.set_target_pos(fst_3_dn_pos, rpm, 1)
#
#         if wait:
#             if self.fst_1_up_stepper and fst_1_up_pos:
#                 self.fst_1_up_stepper.wait()
#             if self.fst_1_dn_stepper and fst_1_dn_pos:
#                 self.fst_1_dn_stepper.wait()
#             if self.fst_2_up_stepper and fst_2_up_pos:
#                 self.fst_2_up_stepper.wait()
#             if self.fst_2_dn_stepper and fst_2_dn_pos:
#                 self.fst_2_dn_stepper.wait()
#             if self.fst_3_up_stepper and fst_3_up_pos:
#                 self.fst_3_up_stepper.wait()
#             if self.fst_3_dn_stepper and fst_3_dn_pos:
#                 self.fst_3_dn_stepper.wait()
#
#     def set_stops(self, fst_1_up_stop=None, fst_1_dn_stop=None, fst_2_up_stop=None, fst_2_dn_stop=None, fst_3_up_stop=None,
#                   fst_3_dn_stop=None):
#         if self.fst_1_up_stepper and fst_1_up_stop:
#             self.fst_1_up_stepper.set_stop()
#         if self.fst_1_dn_stepper and fst_1_dn_stop:
#             self.fst_1_dn_stepper.set_stop()
#         if self.fst_2_up_stepper and fst_2_up_stop:
#             self.fst_2_up_stepper.set_stop()
#         if self.fst_2_dn_stepper and fst_2_dn_stop:
#             self.fst_2_dn_stepper.set_stop()
#         if self.fst_3_up_stepper and fst_3_up_stop:
#             self.fst_3_up_stepper.set_stop()
#         if self.fst_3_dn_stepper and fst_3_dn_stop:
#             self.fst_3_dn_stepper.set_stop()
#
#     def get_angles(self):
#         angles = [0 if not self.fst_1_up_stepper else self.fst_1_up_stepper.get_angle(),
#                   0 if not self.fst_1_dn_stepper else self.fst_1_dn_stepper.get_angle(),
#                   0 if not self.fst_2_up_stepper else self.fst_2_up_stepper.get_angle(),
#                   0 if not self.fst_2_dn_stepper else self.fst_2_dn_stepper.get_angle(),
#                   0 if not self.fst_3_up_stepper else self.fst_3_up_stepper.get_angle(),
#                   0 if not self.fst_3_dn_stepper else self.fst_3_dn_stepper.get_angle()]
#         return angles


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
                self.cut_up_stepper.basic_offset = 5.90
            if cut_dn_stepper_addr:
                self.cut_dn_stepper = StepperMotor('RO-CUT DN STEPPER', port, cut_dn_stepper_addr)
                self.cut_dn_stepper.basic_offset = 5.20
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
                up_stepper_pos = 20 + delta_d / 2.0 - self.cut_up_stepper.basic_offset
                dn_stepper_pos = 20 + delta_d / 2.0 - self.cut_dn_stepper.basic_offset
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

# class VerticalCutModule:
#
#     def __init__(self):
#         self.up_servo_motor = None
#         # self.dn_servo_motor = None
#         self.up_stepper_motor = None
#         self.dn_stepper_motor = None
#
#     # def connect_motors(self, port=None, up_servo_addr=None, dn_servo_addr=None, up_stepper_addr=None,
#     #                    dn_stepper_addr=None):
#     def connect_motors(self, port=None, up_servo_addr=None,  up_stepper_addr=None,
#                            dn_stepper_addr=None):
#         if port:
#             if up_servo_addr:
#                 self.up_servo_motor = ServoMotor('VE-UP SERVO', port, up_servo_addr)
#             # if dn_servo_addr:
#             #     self.dn_servo_motor = ServoMotor('VE-DN SERVO', port, dn_servo_addr)
#             if up_stepper_addr:
#                 self.up_stepper_motor = StepperMotor('VE-UP STEPPER', port, up_stepper_addr)
#                 self.up_stepper_motor.basic_offset = 5.90
#                 self.up_stepper_motor.range = [0.0, 17.0]
#             if dn_stepper_addr:
#                 self.dn_stepper_motor = StepperMotor('VE-DN STEPPER', port, dn_stepper_addr)
#                 self.dn_stepper_motor.basic_offset = 5.30
#                 self.dn_stepper_motor.range = [0.0, 17.0]
#
#     # def set_speeds(self, up_servo_speed=None, dn_servo_speed=None, up_stepper_speed=None, dn_stepper_speed=None):
#     def set_speeds(self, up_servo_speed=None, up_stepper_speed=None, dn_stepper_speed=None):
#         if self.up_servo_motor and up_servo_speed:
#             self.up_servo_motor.set_speed(up_servo_speed)
#         # if self.dn_servo_motor and dn_servo_speed:
#         #     self.dn_servo_motor.set_speed(dn_servo_speed)
#         if self.up_stepper_motor and up_stepper_speed:
#             self.up_stepper_motor.set_speed(up_stepper_speed)
#         if self.dn_stepper_motor and dn_stepper_speed:
#             self.dn_stepper_motor.set_speed(dn_stepper_speed)
#
#     # def set_positions(self, up_servo_pos=None, dn_servo_pos=None, up_stepper_pos=None, dn_stepper_pos=None, rpm=100,
#     #                   wait=False):
#     def set_positions(self, up_servo_pos=None, up_stepper_pos=None, dn_stepper_pos=None, rpm=100,
#                           wait=False):
#         if self.up_stepper_motor and up_stepper_pos:
#             self.up_stepper_motor.set_target_pos(up_stepper_pos, rpm, 1)
#         if self.dn_stepper_motor and dn_stepper_pos:
#             self.dn_stepper_motor.set_target_pos(dn_stepper_pos, rpm, 1)
#
#         if wait:
#             self.up_stepper_motor.wait()
#             self.dn_stepper_motor.wait()
#
#     # def set_stops(self, up_servo_stop=False, dn_servo_stop=False, up_stepper_stop=False, dn_stepper_stop=False):
#     def set_stops(self, up_servo_stop=False,  up_stepper_stop=False, dn_stepper_stop=False):
#         if self.up_servo_motor and up_servo_stop:
#             self.up_servo_motor.set_stop()
#         # if self.dn_servo_motor and dn_servo_stop:
#         #     self.dn_servo_motor.set_stop()
#         if self.up_stepper_motor and up_stepper_stop:
#             self.up_stepper_motor.set_stop()
#         if self.dn_stepper_motor and dn_stepper_stop:
#             self.dn_stepper_motor.set_stop()
#
#     def set_pulse_counts(self, up_stepper_cnt=None, dn_stepper_cnt=None):
#         if self.up_stepper_motor and up_stepper_cnt:
#             self.up_stepper_motor.set_pulse_cnt(up_stepper_cnt)
#         if self.dn_stepper_motor and dn_stepper_cnt:
#             self.dn_stepper_motor.set_pulse_cnt(dn_stepper_cnt)
#
#     def set_knife_distance(self, distance=None, up_stepper_pos=None, dn_stepper_pos=None, rpm=100, wait=False):
#         if self.up_stepper_motor and self.dn_stepper_motor:
#             if distance:
#                 up_stepper_pos = 25.0 - distance / 2.0 - self.up_stepper_motor.basic_offset
#                 dn_stepper_pos = 25.0 - distance / 2.0 - self.dn_stepper_motor.basic_offset
#             self.set_positions(up_stepper_pos=up_stepper_pos, dn_stepper_pos=dn_stepper_pos, rpm=rpm, wait=wait)
#
#     def get_angles(self):
#         angles = [0 if not self.up_stepper_motor else self.up_stepper_motor.get_angle(),
#                   0 if not self.dn_stepper_motor else self.dn_stepper_motor.get_angle()]
#         return angles
#
#     def get_currents(self):
#         currents = [0 if not self.up_stepper_motor else self.up_stepper_motor.get_current(),
#                     0 if not self.dn_stepper_motor else self.dn_stepper_motor.get_current()]
#         return currents
#
#     def get_speeds(self):
#         # speeds = [0 if not self.up_servo_motor else self.up_servo_motor.get_speed(),
#         #           0 if not self.dn_servo_motor else self.dn_servo_motor.get_speed()]
#         speeds = [0 if not self.up_servo_motor else self.up_servo_motor.get_speed(),0]
#         return speeds

class VerticalCutModule:

    def __init__(self):
        self.up_servo_motor = None
        # self.dn_servo_motor = None
        self.up_stepper_motor = None
        self.dn_stepper_motor = None

    # def connect_motors(self, port=None, up_servo_addr=None, dn_servo_addr=None, up_stepper_addr=None,
    #                    dn_stepper_addr=None):
    def connect_motors(self, port=None, up_servo_addr=None,  up_stepper_addr=None,
                           dn_stepper_addr=None):
        if port:
            if up_servo_addr:
                self.up_servo_motor = ServoMotor('VE-UP SERVO', port, up_servo_addr)
            # if dn_servo_addr:
            #     self.dn_servo_motor = ServoMotor('VE-DN SERVO', port, dn_servo_addr)
            if up_stepper_addr:
                self.up_stepper_motor = StepperMotor('VE-UP STEPPER', port, up_stepper_addr)
                self.up_stepper_motor.basic_offset = 5.90
                self.up_stepper_motor.range = [0.0, 20.0]
            if dn_stepper_addr:
                self.dn_stepper_motor = StepperMotor('VE-DN STEPPER', port, dn_stepper_addr)
                self.dn_stepper_motor.basic_offset = 5.30
                self.dn_stepper_motor.range = [0.0, 37.0]

    # def set_speeds(self, up_servo_speed=None, dn_servo_speed=None, up_stepper_speed=None, dn_stepper_speed=None):
    def set_speeds(self, up_servo_speed=None, up_stepper_speed=None, dn_stepper_speed=None):
        if self.up_servo_motor and up_servo_speed:
            self.up_servo_motor.set_speed(up_servo_speed)
        # if self.dn_servo_motor and dn_servo_speed:
        #     self.dn_servo_motor.set_speed(dn_servo_speed)
        if self.up_stepper_motor and up_stepper_speed:
            self.up_stepper_motor.set_speed(up_stepper_speed)
        if self.dn_stepper_motor and dn_stepper_speed:
            self.dn_stepper_motor.set_speed(dn_stepper_speed)

    # def set_positions(self, up_servo_pos=None, dn_servo_pos=None, up_stepper_pos=None, dn_stepper_pos=None, rpm=100,
    #                   wait=False):
    def set_positions(self, up_servo_pos=None, up_stepper_pos=None, dn_stepper_pos=None, rpm=100,
                          wait=False):
        if self.up_stepper_motor and up_stepper_pos:
            self.up_stepper_motor.set_target_pos(up_stepper_pos, rpm, 1)
            time.sleep(0.2)
        if self.dn_stepper_motor and dn_stepper_pos:
            self.dn_stepper_motor.set_target_pos(dn_stepper_pos, rpm, 1)
            time.sleep(0.2)

        if wait:
            self.up_stepper_motor.wait()
            self.dn_stepper_motor.wait()

    # def set_stops(self, up_servo_stop=False, dn_servo_stop=False, up_stepper_stop=False, dn_stepper_stop=False):
    def set_stops(self, up_servo_stop=False,  up_stepper_stop=False, dn_stepper_stop=False):
        if self.up_servo_motor and up_servo_stop:
            self.up_servo_motor.set_stop()
        # if self.dn_servo_motor and dn_servo_stop:
        #     self.dn_servo_motor.set_stop()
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
                up_stepper_pos = 25.0 - distance / 2.0 - self.up_stepper_motor.basic_offset
                dn_stepper_pos = 25.0 - distance / 2.0 - self.dn_stepper_motor.basic_offset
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
        # speeds = [0 if not self.up_servo_motor else self.up_servo_motor.get_speed(),
        #           0 if not self.dn_servo_motor else self.dn_servo_motor.get_speed()]
        speeds = [0 if not self.up_servo_motor else self.up_servo_motor.get_speed(),0]
        return speeds


