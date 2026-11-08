#!/usr/bin/env python3
"""Live GP20<->GP21 short checker. Do NOT press any key while it runs.
Prints SHORTED/clear and updates as you rework the solder joint. Ctrl-C to stop."""
import os, sys, time, select, termios, fcntl, struct

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyACM0"
LINES = [
    "import board, digitalio, time",
    "try:",
    "    for _x in activators + receivers:",
    "        _x.deinit()",
    "except NameError:",
    "    pass",
    "a=digitalio.DigitalInOut(board.GP20)",
    "b=digitalio.DigitalInOut(board.GP21)",
    "b.switch_to_input(pull=digitalio.Pull.DOWN)",
    "prev=None",
    "print('SHORT CHECK: watching GP20<->GP21 (do NOT press a key)')",
    "while True:",
    "    a.switch_to_output(value=True)",
    "    v=b.value",
    "    a.switch_to_input(pull=digitalio.Pull.DOWN)",
    "    if v!=prev:",
    "        print('GP20-GP21: '+('SHORTED' if v else 'clear'))",
    "        prev=v",
    "    time.sleep(0.05)",
]
SCANNER = "\r".join(LINES) + "\r"

fd = os.open(PORT, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
a = termios.tcgetattr(fd)
a[0] = 0; a[1] = 0; a[3] = 0
a[2] = termios.CS8 | termios.CLOCAL | termios.CREAD
try:
    a[4] = a[5] = termios.B115200
except AttributeError:
    pass
termios.tcsetattr(fd, termios.TCSANOW, a)

def dtr(on):
    fcntl.ioctl(fd, termios.TIOCMBIS if on else termios.TIOCMBIC, struct.pack('I', 0x002))

def readall(seconds):
    out = b''
    end = time.time() + seconds
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.1)
        if r:
            try: out += os.read(fd, 4096)
            except BlockingIOError: pass
    return out

dtr(False); time.sleep(0.2); dtr(True); time.sleep(0.2)
os.write(fd, b'\x03'); readall(1.0)
os.write(fd, b'\r');   readall(0.6)
os.write(fd, b'\x05'); readall(0.4)
os.write(fd, SCANNER.encode())
os.write(fd, b'\x04')
print("=== watching (Ctrl-C to stop) ===", flush=True)
try:
    while True:
        data = readall(0.3)
        if data:
            sys.stdout.write(data.decode('utf-8', 'replace')); sys.stdout.flush()
except KeyboardInterrupt:
    pass
finally:
    os.write(fd, b'\x03'); time.sleep(0.2)
    os.write(fd, b'\x04'); time.sleep(0.5)
    os.close(fd)
    print("\n=== stopped; pad reloaded to normal ===")
