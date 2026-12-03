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
def call(cmd, payload=b"", expect_len=0):
      global seq
      for _ in range(3):
        seq = (seq + 1) % 256
        raw = bytes([3, cmd, seq, len(payload)]) + payload
        ser.write(b"\xA5\x5A" + raw + struct.pack("<H", crc16(raw)))
        time.sleep(0.1)
        data = ser.read(ser.in_waiting)
        idx = data.find(b"\xA5\x5A")
        if idx != -1 and len(data) >= idx + 8 + expect_len:
            pkt = data[idx : idx + 8 + expect_len]
            if struct.unpack("<H", pkt[-2:])[0] == crc16(pkt[2:-2]):
                return pkt[6:-2]
    return None
p = call(0x01, expect_len=20)
if not p: raise Exception("读铭牌失败")
star, a1, a2, a3, speed, thresh = struct.unpack("<HffffH", p)
def scan(center, ch):
    best, best_ang = 0, center

    for i in range(-15, 16):
        ang = round(center + i * 1.0, 1)
        call(0x20, struct.pack("<f", ang), 9)
        time.sleep(0.5)
        p = call(0x02, expect_len=18)
        if p and p[16] == 0:
            light = struct.unpack("<H", p[10+(ch-1)*2 : 12+(ch-1)*2])[0]
            if light > best: best, best_ang = light, ang
     call(0x20, struct.pack("<f", best_ang), 9)
     time.sleep(0.5)
     
     p = call(0x02, expect_len=18)
     if p and p[16] == 0:
            sample = struct.unpack("<H", p[0:2])[0]
            light = struct.unpack("<H", p[10+(ch-1)*2 : 12+(ch-1)*2])[0]
        time.sleep(0.1)
     while True:
        p = call(0x30, b"\x01" + struct.pack("<HBfH", sample, ch, best_ang, light), 3)
        if p:
            print(f"通道{ch} 存档成功：光强={light} @ {best_ang:.1f}°")
            break
        time.sleep(0.2)
scan(a1, 1); scan(a2, 2); scan(a3, 3)
p = call(0x03, expect_len=14)
l1, l2, l3 = struct.unpack("<HHH", p[6:12])
if min(l1, l2, l3) >= thresh:
    if call(0x40, expect_len=3)[1] == 0:
        print("开门成功")
else:
    print("光强不达标，开门失败")
