import sys
import time

import serial

port = serial.Serial("COM7", 115200, timeout=0.5)
port.dtr = False
port.rts = True
time.sleep(0.1)
port.rts = False
end = time.time() + float(sys.argv[1] if len(sys.argv) > 1 else 25)
while time.time() < end:
    line = port.readline()
    if line:
        print(line.decode("utf-8", errors="replace").rstrip(), flush=True)
port.close()
