#!/usr/bin/env python3
"""Interactive key-matrix tester for the pico-mpad.

Breaks code.py to the REPL, pastes a scanner that reuses the pins code.py
already created, and streams which (row,col)/index registers as you press
each key. Press every one of the 12 keys. Ctrl-C here to stop; the pad is
reloaded to normal operation on exit.
"""
import os, sys, time, select, termios, fcntl, struct

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyACM0"

# CircuitPython scanner, run in REPL paste mode. Reuses code.py's existing
# `activators`/`receivers` if present (avoids "pin in use"); else builds them.
SCANNER = (
    "try:\r"
    "    _a=activators; _r=receivers\r"
    "except NameError:\r"
    "    import board,digitalio\r"
    "    _ap=[board.GP21,board.GP20,board.GP19]\r"
    "    _rp=[board.GP6,board.GP7,board.GP8,board.GP9]\r"
    "    _r=[]\r"
    "    for _p in _rp:\r"
    "        _d=digitalio.DigitalInOut(_p); _d.switch_to_input(pull=digitalio.Pull.DOWN); _r.append(_d)\r"
    "    _a=[]\r"
    "    for _p in _ap:\r"
    "        _d=digitalio.DigitalInOut(_p); _d.direction=digitalio.Direction.OUTPUT; _a.append(_d)\r"
    "import time as _t\r"
    "_NA=len(_a); _NR=len(_r); _N=_NA*_NR\r"
    "_prev=[False]*_N\r"
    "print('MATRIX TEST ready -- press each of the 12 keys')\r"
    "while True:\r"
    "    for _ai in range(_NA):\r"
    "        _a[_ai].value=True\r"
    "        for _ri in range(_NR):\r"
    "            _v=_r[_ri].value\r"
    "            _i=_ai*_NR+_ri\r"
    "            if _v!=_prev[_i]:\r"
    "                print(('PRESS   ' if _v else 'release ')+'idx '+str(_i)+'  (row '+str(_ai)+' col '+str(_ri)+')')\r"
    "                _prev[_i]=_v\r"
    "        _a[_ai].value=False\r"
    "    _t.sleep(0.004)\r"
)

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
os.write(fd, b'\x03')          # Ctrl-C -> stop code.py (-> "press any key" screen)
readall(1.0)
os.write(fd, b'\r')            # any key -> enter the REPL (>>> prompt)
readall(0.6)
os.write(fd, b'\x05')          # Ctrl-E -> NOW enter paste mode (=== prompt)
readall(0.4)
os.write(fd, SCANNER.encode())
os.write(fd, b'\x04')          # Ctrl-D -> execute pasted scanner
print("=== press each key now (Ctrl-C to stop) ===", flush=True)
try:
    while True:
        data = readall(0.3)
        if data:
            sys.stdout.write(data.decode('utf-8', 'replace'))
            sys.stdout.flush()
except KeyboardInterrupt:
    pass
finally:
    os.write(fd, b'\x03')      # stop scanner loop
    time.sleep(0.2)
    os.write(fd, b'\x04')      # reload -> back to normal code.py
    time.sleep(0.5)
    os.close(fd)
    print("\n=== stopped; pad reloaded to normal ===")
