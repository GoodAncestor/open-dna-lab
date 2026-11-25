# Colorimeter serial loggers

Two IO Rodeo instruments on this bench, each on an Adafruit PyBadge running CircuitPython:

| Folder | Instrument | Sensors | Sample holder | Logger |
|---|---|---|---|---|
| `uv/` | UV Open Colorimeter | one AS7331 (UVA, UVB, UVC) at 180° | cuvette | `uv_logger.py`, 5 readings per row |
| `plus/` | Open Colorimeter Plus | two TSL2591, at 90° and 180° | 0.2 mL tube | `plus_logger.py`, 3 readings per row |

The stock firmware shows readings on the screen only. A small patch makes each unit also print one CSV line per reading over USB serial.
The screen, buttons, settings and calibrations are unchanged.

Each folder holds:

- `firmware/original/`: the full CIRCUITPY drive as it came, with SHA-256 checksums in `firmware/original.sha256`.
- `firmware/patched/src/`: the changed files, and the diff beside them.
- `README.md`: serial format, how to run the logger, and how to restore the original firmware.

The vendor code is MIT-licensed:

- IO Rodeo's app: `firmware/original/LICENSE.txt` in each folder.
- Adafruit's CircuitPython libraries: `uv/firmware/original/lib/adafruit_LICENSE.txt`. The Plus drive came without this file, so a copy is in `plus/firmware/adafruit_LICENSE.txt`.

## Calibration

Do not calibrate before the validation run. The run's own standards are the calibration.
Nothing is written to `calibrations.json` until the run passes.

The protocol is in [`site/colorimetry-protocol.md`](../../site/colorimetry-protocol.md).

## Run a logger

Run it from the repository root. The loggers need only the Python standard library.

```
python3 software/colorimeters/uv/uv_logger.py
python3 software/colorimeters/plus/plus_logger.py
```

With both units plugged in, add `--port /dev/cu.usbmodemXXXX`. Each logger writes CSV files outside the repository, under `~/openlab/<unit>/data/`.
