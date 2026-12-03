import serial, struct, time
ser = serial.Serial("/dev/pts/0", 115200, timeout=1)
seq = 0
def crc16(data):
    c = 0xFFFF
    for b in data:
        c ^= b << 8
        for _ in range(8):
            if c &0X8000:
                 c=((c << 1 )^0X1021)&0xFFFF
            else:
                 c=(c << 1)&0xFFFF 
    return c

