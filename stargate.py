import serial
import time
SER_PORT="/dev/pts/0"
BAUD=115200
timeout=1.0
ser=serial.Serial(
port=SER_PORT,
baudrate=BAUD,
parity='N',
stopbits=1,
bytesize=8,
timeout=timeout
)
ser.write(b"\xA5\x5A\x03\x01\x00\x00\x2C\x28")
time.sleep(0.4)
res=ser.read(64)
print("收到数据：",res.hex())
