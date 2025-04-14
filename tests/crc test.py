import crcmod


# data = bytes.fromhex('01 10 00 0C 00 02 04 27 10 00 00')
#
# print(data, type(data))
#
# crc = crcmod.predefined.mkPredefinedCrcFun('modbus')
#
# check = crc(data)
# data += check.to_bytes(2, 'little')
#
# print(data)
# print(ord(':'))
#
# command = bytes([0x06, 0x00, 0x00, 0x00, 0x01])
# print(command)
#
# print((1500).to_bytes(2, 'big'))


#  ----------------------------------------------------------------------------
def modbus_write_pulse_count(pulse_count):
    # Convert the pulse count to a 32-bit signed integer
    if pulse_count < 0:
        pulse_count = 0xFFFFFFFF + pulse_count + 1

    command = bytes([0x10, 0x00, 0x0C, 0x00, 0x02, 0x04])

    command += (pulse_count & 0xFFFF).to_bytes(2, 'big') + (pulse_count >> 16).to_bytes(2, 'big')
    print(command)

    # Split the 32-bit integer into 4 bytes
    pu24_31 = (pulse_count >> 24) & 0xFF
    pu16_23 = (pulse_count >> 16) & 0xFF
    pu8_15 = (pulse_count >> 8) & 0xFF
    pu0_7 = pulse_count & 0xFF

    # print(hex(pu8_15), hex(pu0_7), hex(pu24_31), hex(pu16_23))

modbus_write_pulse_count(4000)
modbus_write_pulse_count(-4000)