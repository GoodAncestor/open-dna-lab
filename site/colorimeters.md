---
title: The two colorimeters
sub: What each IO Rodeo unit measures, how they differ, and how readings get logged
badge: Instruments
status: set up 2026-11-24. Both units now print each reading over USB serial. Settings and calibrations are unchanged. No validation readings have been recorded yet.
updated: 2026-11-24
toc: true
hero_stats:
  - val: 2
    lbl: IO Rodeo units, each on an Adafruit PyBadge
  - val: 0
    lbl: calibrations written before the validation run
  - val: 3 / 0.6 s
    lbl: UV lines per second / Plus seconds per line
footer:
  org: Good Ancestor Foundation
  line: Open lab — equipment, protocols, and software we use in our work.
---

# The two colorimeters

Two [IO Rodeo](https://iorodeo.com/pages/open-colorimeter) units sit on this bench. Both run CircuitPython on an Adafruit PyBadge. They answer different questions. The UV unit measures how much light a sample absorbs. The Plus measures light that passes straight through and light the sample scatters or emits to the side.

## UV Open Colorimeter

Shines UV light through a cuvette onto one AS7331 sensor set at 180°. It compares the sample against a blank and reports absorbance, or a concentration from a stored calibration.

| Setting | Value |
|---|---|
| Firmware | 0.2.0 on CircuitPython 8.2.10 |
| Starts in | Absorbance, channel UVC |
| Gain and integration time | 1024x, 32 ms |
| Blank | **Blank** button: median of 50 readings |
| Stored calibrations | Protein: mg/mL = 1.560 × A. dsDNA: ng/µL = 51.09 × A. |
| Serial output | about 3 lines per second, each a new reading |

## Open Colorimeter Plus

One light source and two TSL2591 sensors around a 0.2 mL tube. The 180° sensor sees light that passes straight through. The 90° sensor sees light the sample scatters or emits sideways, which is what makes it usable as a fluorometer with a filter.

| Setting | Value |
|---|---|
| Firmware | 0.1.1 on CircuitPython 9.1.1 |
| Starts in | Relative Units |
| Gain and integration time | 90°: max, 600 ms. 180°: medium, 300 ms. |
| Reference | **Norm** button: median of 10 readings from the 180° sensor |
| Stored calibrations | none on the device |
| Serial output | one line per 600 ms, so each line holds new counts |

## How they differ

| | UV Open Colorimeter | Open Colorimeter Plus |
|---|---|---|
| Screen modes | Absorbance, Transmittance, Raw Sensor, and one mode per calibration | Raw Count (both sensors), Irradiance in µW/cm² (both), Relative Units (90° only) |
| Reference reading | Blank: counts with the blank cuvette in. Absorbance = −log₁₀(sample ÷ blank). | Norm: 180° irradiance. Relative Units = 90° irradiance × 1000 ÷ Norm. No blank. |
| Counts per reading | One channel (UVC now) for sample and blank | Full spectrum and IR from each sensor |
| Sample holder | Cuvette | 0.2 mL tube |
| Saturation | 65,535 counts | 65,535 counts (36,863 at 100 ms) |
| Firmware files changed for serial output | `src/colorimeter.py` | `src/colorimeter.py`, `src/light_sensor.py` |

## What calibration means on each

**No calibration happens before the validation run.** The run's own standards are the calibration, and nothing is written to `calibrations.json` until the run passes. The [colorimetry protocol](/colorimetry) describes the standards.

### UV: a curve stored on the device

A calibration is a fit from absorbance to concentration, saved in `calibrations.json`. The screen then shows concentration directly.

1. Blank with buffer. Press Blank.
2. Log the validation run's standards with IDs that hold their known values, for example `STD-0.50`.
3. Fit absorbance against the known values.
4. Write the fit to `calibrations.json` only after the validation run passes.

### Plus: a curve fitted afterwards

The firmware has no calibration file. Irradiance uses a fixed factory factor. Calibration means logging the standards, then fitting the raw counts or the 90°/180° ratio against the known values.

1. Pick gain and integration time with a bright sample. No count should reach the saturation limit.
2. Log a blank tube, for example `blank1`.
3. Log each standard tube with an ID that holds its known value.
4. Fit afterwards from the CSV. The device does not change.

## Logging readings

Before 2026-11-24 neither unit printed its readings. Both now print each reading over USB serial, and a small logger on the lab computer turns that stream into a CSV. You plug in one unit, wait for the measure screen, put in the cuvette or tube, type a sample ID and press Enter. The logger averages the next readings (5 on the UV, 3 on the Plus) and writes one row with the mean and standard deviation. Every row carries the computer's date and time, because the device clock only counts seconds since power-on.

The loggers warn on the things that silently spoil a run:

- **UV:** standard deviation over 2% of the mean, no blank taken, overflow, settings changed mid-row. Samples near zero absorbance often trip the 2% warning; for those, judge by the absorbance standard deviation itself.
- **Plus:** any count over 90% of saturation, gain or integration time different from the session's first row, OVFL, settings changed mid-row.

The logger scripts are not in this repository yet.

Each unit's full drive was copied, with SHA-256 checksums, before any change was made, so the original firmware can be restored.
