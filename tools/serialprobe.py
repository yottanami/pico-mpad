#!/usr/bin/env python3
"""Robust CircuitPython serial probe: toggle DTR, interrupt, soft-reboot, capture."""
import os, sys, time, select, termios, fcntl, struct

PORT = sys.argv[1] if len(sys.argv) > 1 else "/dev/ttyACM0"
fd = os.open(PORT, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)

# raw termios @115200
attrs = termios.tcgetattr(fd)
iflag, oflag, cflag, lflag, ispeed, ospeed, cc = attrs
iflag = 0
oflag = 0
lflag = 0
cflag = termios.CS8 | termios.CLOCAL | termios.CREAD
try:
    ispeed = ospeed = termios.B115200
except AttributeError:
    pass
termios.tcsetattr(fd, termios.TCSANOW, [iflag, oflag, cflag, lflag, ispeed, ospeed, cc])

TIOCM_DTR = 0x002

def set_dtr(on):
    bits = struct.pack('I', TIOCM_DTR)
    fcntl.ioctl(fd, termios.TIOCMBIS if on else termios.TIOCMBIC, bits)

def drain(seconds, tag):
    out = b''
    end = time.time() + seconds
    while time.time() < end:
        r, _, _ = select.select([fd], [], [], 0.2)
        if r:
            try:
                chunk = os.read(fd, 4096)
            except BlockingIOError:
                chunk = b''
            if chunk:
                out += chunk
    print(f"[{tag}] {len(out)} bytes:")
    sys.stdout.write(out.decode('utf-8', 'replace'))
    sys.stdout.write("\n---\n")
    sys.stdout.flush()
    return out

# Toggle DTR: drop then raise so CircuitPython re-detects the console
set_dtr(False); time.sleep(0.3)
set_dtr(True);  time.sleep(0.3)

drain(1.5, "passive after DTR")
os.write(fd, b'\r\x03\r')      # Enter, Ctrl-C (break to REPL), Enter
drain(2.0, "after Ctrl-C")
os.write(fd, b'\x04')          # Ctrl-D: reload + re-run code.py
drain(2.5, "after Ctrl-D")
os.close(fd)
