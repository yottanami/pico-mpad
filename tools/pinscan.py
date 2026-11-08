#!/usr/bin/env python3
"""Auto-discover the pico-mpad matrix wiring.

Frees the pins code.py holds, then drives EVERY GPIO in turn and reads every
other GPIO. Pressing a key bridges two pins; the script prints that pair, so
we learn which holes the switch matrix is actually soldered to -- regardless
of what code.py expects. Ctrl-C to stop; the pad reloads to normal on exit.
"""
import os, sys, time, select, termios, fcntl, struct

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyACM0"

LINES = [
    "import board, digitalio, time",
    "try:",
    "    for _x in activators + receivers:",
    "        _x.deinit()",
    "except NameError:",
    "    pass",
    "names=[]",
    "pins=[]",
    "for _n in range(29):",
    "    if _n in (23,24,25,29):",
    "        continue",
    "    _p=getattr(board,'GP%d'%_n,None)",
    "    if _p is None:",
    "        continue",
    "    try:",
    "        _d=digitalio.DigitalInOut(_p)",
    "    except Exception:",
    "        continue",
    "    _d.switch_to_input(pull=digitalio.Pull.DOWN)",
    "    names.append('GP%d'%_n)",
    "    pins.append(_d)",
    "NP=len(pins)",
    "_hot=[names[j] for j in range(NP) if pins[j].value]",
    "print('pins usable: '+str(NP)+'  at-rest HIGH: '+(','.join(_hot) if _hot else 'none'))",
    "print('DISCOVERY ready -- press each key now')",
    "seen=set()",
    "while True:",
    "    for oi in range(NP):",
    "        pins[oi].switch_to_output(value=True)",
    "        for ii in range(NP):",
    "            if ii!=oi and pins[ii].value:",
    "                k=tuple(sorted((names[oi],names[ii])))",
    "                if k not in seen:",
    "                    seen.add(k)",
    "                    print('CONNECT '+k[0]+' <-> '+k[1])",
    "        pins[oi].switch_to_input(pull=digitalio.Pull.DOWN)",
    "    time.sleep(0.003)",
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
os.write(fd, b'\x03')          # Ctrl-C -> stop code.py (-> "press any key")
readall(1.0)
os.write(fd, b'\r')            # any key -> enter REPL
readall(0.6)
os.write(fd, b'\x05')          # Ctrl-E -> paste mode
readall(0.4)
os.write(fd, SCANNER.encode())
os.write(fd, b'\x04')          # Ctrl-D -> execute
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
    os.write(fd, b'\x03'); time.sleep(0.2)
    os.write(fd, b'\x04'); time.sleep(0.5)
    os.close(fd)
    print("\n=== stopped; pad reloaded to normal ===")
