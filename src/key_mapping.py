from adafruit_hid.keycode import Keycode as kc
from adafruit_hid.consumer_control_code import ConsumerControlCode as cc


STRING = 1
KEY = 2
CONTROL_CODE = 3

# The macropad just emits F13..F24. No normal keyboard has these keys, so they
# never collide with typing; all meaning is attached on the host side, where
# EXWM binds each one globally (see the noteditor `macropad` plugin). This keeps
# the firmware dumb and the mapping editable without reflashing the Pico.
#
# Physical layout (3 rows x 4 columns), row-major, matching the matrix scan in
# code.py (button = activator_row * 4 + receiver_col):
#
#   F13 Scene:Front    F14 Scene:Desktop     F15 Scene:Desktop-R  F16 Scene:Top
#   F17 REC toggle      F18 Tele Play/Pause   F19 Slide Prev       F20 Slide Next
#   F21 Tele Back       F22 Tele Forward      F23 Tele Slower      F24 Tele Faster
keys = [
    # ROW 1 - OBS scenes
    (KEY, [kc.F13]),   # R1C1  OBS scene "Front"
    (KEY, [kc.F14]),   # R1C2  OBS scene "Desktop"
    (KEY, [kc.F15]),   # R1C3  OBS scene "Desktop right"
    (KEY, [kc.F16]),   # R1C4  OBS scene "Top"
    # ROW 2 - record + teleprompter play/pause + slides
    (KEY, [kc.F17]),   # R2C1  OBS recording start/stop (toggle)
    (KEY, [kc.F18]),   # R2C2  Teleprompter play/pause
    (KEY, [kc.F19]),   # R2C3  Slide previous
    (KEY, [kc.F20]),   # R2C4  Slide next
    # ROW 3 - teleprompter transport + speed
    (KEY, [kc.F21]),   # R3C1  Teleprompter scroll back
    (KEY, [kc.F22]),   # R3C2  Teleprompter scroll forward
    (KEY, [kc.F23]),   # R3C3  Teleprompter slower
    (KEY, [kc.F24]),   # R3C4  Teleprompter faster
]
