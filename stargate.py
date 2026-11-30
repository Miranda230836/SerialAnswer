import serial
import time
SER_PORT="/dev/pts/1"
BAUD=115200
timeout=1.0
ser=serial.Serial
(
port=port,
baudrate=BAUD,
parity='N',
stopbits=1,
bytesize=8,
timeout=timeout
)
