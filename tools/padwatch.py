#!/usr/bin/env python3
"""Watch /dev/input/event1 and print macropad key events. Ctrl-C to stop."""
import struct, sys

DEV = sys.argv[1] if len(sys.argv) > 1 else "/dev/input/event1"
EV_KEY = 1
NAMES = {183: "F13", 184: "F14", 185: "F15", 186: "F16",
         187: "F17", 188: "F18", 189: "F19", 190: "F20",
         191: "F21", 192: "F22", 193: "F23", 194: "F24"}
ACTION = {0: "release", 1: "PRESS", 2: "repeat"}
FMT = "llHHi"
SZ = struct.calcsize(FMT)

print(f"Watching {DEV} -- press the macropad buttons (Ctrl-C to stop)...", flush=True)
with open(DEV, "rb") as f:
    while True:
        data = f.read(SZ)
        if len(data) < SZ:
            break
        _, _, etype, code, value = struct.unpack(FMT, data)
        if etype == EV_KEY:
            key = NAMES.get(code, f"keycode {code}")
            print(f"  {ACTION.get(value, value):8} {key}", flush=True)
