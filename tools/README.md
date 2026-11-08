# pico-mpad diagnostic tools

Host-side scripts for debugging the macropad. They talk to the CircuitPython
board over its USB serial console (default `/dev/ttyACM0`; pass another path as
the first argument). You need read access to the serial port (be in the
`dialout` group) and, for `padwatch.py`, read access to the evdev node (root or
the `input` group).

Nothing to install: plain Python 3 with the standard library only. The serial
scripts drop into the CircuitPython REPL, run a scanner in paste mode, stream
the result, and reload `code.py` to normal operation on exit (Ctrl-C).

| Script | What it does |
| --- | --- |
| `padwatch.py` | Reads the Linux evdev node and prints the F13-F24 key events the pad sends. Confirms keys reach the host. Run as root: `sudo python3 tools/padwatch.py /dev/input/eventN`. Find N in `/proc/bus/input/devices` ("Raspberry Pi Pico Keyboard"). |
| `serialprobe.py` | Interrupts and soft-reboots the board, captures the serial output. Use to see whether `code.py` is running or crashing (prints any traceback). |
| `pinscan.py` | Auto-discovers the matrix wiring: drives every GPIO and reads every other one, so each keypress prints the two pins it actually bridges. Reveals wrong/dead solder joints regardless of what `code.py` expects. Internal pins (GP23/24/25/29) are skipped. |
| `matrixtest.py` | Tests the matrix against the pins `code.py` expects (GP21/GP20/GP19 rows, GP6-9 cols), printing the row/col/index per press. Use after wiring is confirmed. |
| `shortcheck.py` | Live checker for a GP20<->GP21 solder bridge (edit the pins inside for other pairs). Prints SHORTED/clear and updates as you rework the joint. Do not press a key while it runs. |

## Typical flow when a key does nothing

1. `padwatch.py` - are F13-F24 events reaching the host at all?
2. If not, `serialprobe.py` - is `code.py` even running?
3. If it runs but no keys register, `pinscan.py` - press every key and see which
   pins each bridges. Missing keys or unexpected pins mean a wiring/solder fault.
4. `shortcheck.py` - confirm/repair a suspected bridge with live feedback.

## Pin reference (from `src/code.py`)

- Rows (activators, driven output): GP21 (top), GP20 (middle), GP19 (bottom)
  = physical pins 27, 26, 25. GND pins 28 and 23 flank them.
- Columns (receivers, input pull-down): GP6, GP7, GP8, GP9 = physical pins 9-12.
