#!/usr/bin/env python3
"""Open Colorimeter Plus serial logger (two TSL2591 sensors, 90 and 180 degrees).

Reads the DATA lines that the patched firmware prints once per new sensor
reading (about every 0.6 s with the current settings). Other serial output,
such as the app's "hi" debug line, is ignored.

Before each reading it asks for a sample ID. Use IDs to mark blanks
(for example "blank1") and samples (for example "B4"). After you press Enter
it collects the next N new readings (default 3) and appends ONE row to:

    <out-dir>/<YYYY-MM-DD>-colorimeter-plus.csv

The row holds the mean and sample SD of the full-spectrum and IR counts of both
sensors, and of the on-screen value(s) when they are numbers. The other fields
come from the last of the N readings.

Warnings:
  - a count is at or near the sensor maximum (>= 90% of max_counts),
  - gain or integration time differs from the first row of this session,
  - mode, gain or integration time changed during the N readings,
  - the on-screen value shows OVFL or an error.

Standard library only. The port is opened READ-ONLY: the logger never sends
bytes to the device (a keypress on the serial console can stop the app).

Usage:
    python3 plus_logger.py                      # auto-detect /dev/cu.usbmodem*
    python3 plus_logger.py --port /dev/cu.usbmodemXXXX --count 5
"""
import argparse
import csv
import datetime as dt
import glob
import os
import select
import statistics
import sys
import termios
import threading
import time
import tty

DEVICE_FIELDS = [
    "device_time_s", "mode", "gain_90", "itime_90", "gain_180", "itime_180",
    "full_90", "ir_90", "full_180", "ir_180", "max_counts_90", "max_counts_180",
    "value_90", "value_180", "units", "norm_180",
]
UV_FIELD_COUNT = 12  # DATA fields from the UV colorimeter firmware (wrong device)
COUNT_FIELDS = ["full_90", "ir_90", "full_180", "ir_180"]
VALUE_FIELDS = ["value_90", "value_180"]
SETTING_FIELDS = ["gain_90", "itime_90", "gain_180", "itime_180"]
NEAR_MAX = 0.90  # warn at >= 90% of max_counts

CSV_FIELDS = (
    ["host_timestamp", "sample_id", "n_readings", "device_time_s", "mode"]
    + SETTING_FIELDS
    + [f"{c}_{s}" for c in COUNT_FIELDS for s in ("mean", "sd")]
    + ["max_counts_90", "max_counts_180"]
    + [f"{v}_{s}" for v in VALUE_FIELDS for s in ("mean", "sd")]
    + ["units", "norm_180"]
)
DEFAULT_OUT = os.path.expanduser("~/openlab/colorimeter-plus/data")


class SerialReader(threading.Thread):
    """Background reader: keeps every DATA line with a sequence number."""

    def __init__(self, port):
        super().__init__(daemon=True)
        self.fd = os.open(port, os.O_RDONLY | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            tty.setraw(self.fd, termios.TCSANOW)
        except termios.error:
            pass  # pty or non-tty in tests
        self.cond = threading.Condition()
        self.lines = []  # list of (seq, fields)
        self.seq = 0
        self.alive = True
        self.warned_wrong_device = False

    def run(self):
        buf = b""
        while self.alive:
            r, _, _ = select.select([self.fd], [], [], 0.5)
            if not r:
                continue
            try:
                chunk = os.read(self.fd, 4096)
            except BlockingIOError:
                continue
            except OSError as err:
                print(f"\n[serial error: {err}]", file=sys.stderr)
                self.alive = False
                break
            if not chunk:
                time.sleep(0.1)
                continue
            buf += chunk
            while b"\n" in buf:
                raw, buf = buf.split(b"\n", 1)
                self.handle(raw.decode("utf-8", "replace").strip("\r"))
        with self.cond:
            self.cond.notify_all()

    def handle(self, line):
        if line.startswith("DATA,"):
            fields = line.split(",")[1:]
            if len(fields) != len(DEVICE_FIELDS):
                if len(fields) == UV_FIELD_COUNT and not self.warned_wrong_device:
                    print("\n[This port is the UV colorimeter. Use uv_logger.py.]",
                          file=sys.stderr)
                    self.warned_wrong_device = True
                elif len(fields) != UV_FIELD_COUNT:
                    print(f"\n[skipped malformed line: {line!r}]", file=sys.stderr)
                return
            with self.cond:
                self.seq += 1
                self.lines.append((self.seq, fields))
                del self.lines[:-200]
                self.cond.notify_all()
        elif "Traceback" in line or "Error" in line or line.startswith("CSVERR"):
            print(f"\n[DEVICE] {line}", file=sys.stderr)
        elif line.startswith("HEADER,"):
            print("\n[device app (re)started]", file=sys.stderr)
        # anything else (for example the app's "hi" debug print) is ignored

    def next_readings(self, after_seq, count, timeout):
        """Return `count` readings with seq > after_seq, or fewer on timeout."""
        deadline = time.time() + timeout
        with self.cond:
            while self.alive:
                new = [f for s, f in self.lines if s > after_seq]
                if len(new) >= count:
                    return new[:count]
                left = deadline - time.time()
                if left <= 0:
                    return new
                self.cond.wait(left)
            return [f for s, f in self.lines if s > after_seq][:count]


def mean_sd(values):
    """Mean and sample SD of numeric strings. (None, None) if any is not a number."""
    try:
        nums = [float(v) for v in values]
    except ValueError:
        return None, None
    return statistics.mean(nums), (statistics.stdev(nums) if len(nums) > 1 else 0.0)


def summarize(sid, stamp, rows, session_settings):
    """Build one CSV row from N device readings. Returns (csv_row, warnings)."""
    recs = [dict(zip(DEVICE_FIELDS, r)) for r in rows]
    last = recs[-1]
    warnings = []
    out = {
        "host_timestamp": stamp, "sample_id": sid, "n_readings": len(recs),
        "device_time_s": last["device_time_s"], "mode": last["mode"],
        "max_counts_90": last["max_counts_90"], "max_counts_180": last["max_counts_180"],
        "units": last["units"], "norm_180": last["norm_180"],
    }
    for f in SETTING_FIELDS:
        out[f] = last[f]

    for f in COUNT_FIELDS:
        m, sd = mean_sd([r[f] for r in recs])
        out[f + "_mean"] = "" if m is None else "%.1f" % m
        out[f + "_sd"] = "" if sd is None else "%.1f" % sd
        if m is None:
            warnings.append(f"{f}: a reading has no count.")
        sensor = f.split("_")[1]
        for r in recs:
            try:
                c, mx = float(r[f]), float(r["max_counts_" + sensor])
            except ValueError:
                continue
            if c >= NEAR_MAX * mx:
                warnings.append(f"{f} = {r[f]} is at or near the sensor maximum ({r['max_counts_' + sensor]}).")
                break

    for f in VALUE_FIELDS:
        vals = [r[f] for r in recs]
        if all(v == "" for v in vals):
            out[f + "_mean"] = out[f + "_sd"] = ""
            continue
        if any(v.startswith(("OVFL", "ERR")) for v in vals):
            warnings.append(f"{f} shows {next(v for v in vals if v.startswith(('OVFL', 'ERR')))} on screen.")
        m, sd = mean_sd(vals)
        out[f + "_mean"] = "" if m is None else "%.6g" % m
        out[f + "_sd"] = "" if sd is None else "%.3g" % sd

    for f in ["mode"] + SETTING_FIELDS:
        if len({r[f] for r in recs}) > 1:
            warnings.append(f"{f} changed during the {len(recs)} readings.")
    now_settings = tuple(last[f] for f in SETTING_FIELDS)
    if session_settings is not None and now_settings != session_settings:
        diffs = [f"{f} {a}->{b}" for f, a, b in zip(SETTING_FIELDS, session_settings, now_settings) if a != b]
        warnings.append("gain/integration differ from the first row of this session: " + ", ".join(diffs))
    return [out[f] for f in CSV_FIELDS], warnings, now_settings


def find_port():
    ports = sorted(glob.glob("/dev/cu.usbmodem*"))
    if not ports:
        sys.exit("No /dev/cu.usbmodem* port found. Is the colorimeter plugged in?")
    if len(ports) > 1:
        sys.exit(f"Several ports found {ports}; pass --port.")
    return ports[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", help="serial port (default: auto-detect)")
    ap.add_argument("--out-dir", default=DEFAULT_OUT, help=f"default {DEFAULT_OUT}")
    ap.add_argument("--count", type=int, default=3,
                    help="consecutive readings averaged per sample (default 3)")
    ap.add_argument("--timeout", type=float, default=15.0,
                    help="seconds to wait for readings (default 15)")
    args = ap.parse_args()
    if args.count < 2:
        sys.exit("--count must be 2 or more to compute an SD.")

    port = args.port or find_port()
    os.makedirs(args.out_dir, exist_ok=True)
    out = os.path.join(args.out_dir, f"{dt.date.today().isoformat()}-colorimeter-plus.csv")
    new_file = not os.path.exists(out) or os.path.getsize(out) == 0
    if not new_file:
        with open(out, newline="") as fh:
            header = next(csv.reader(fh), None)
        if header != CSV_FIELDS:
            sys.exit(f"{out} has a different column layout. "
                     "Use --out-dir to write to another folder.")

    reader = SerialReader(port)
    reader.start()
    print(f"Port:   {port} (read-only)")
    print(f"Output: {out}")
    print("Type a sample ID (e.g. blank1 or B4) and press Enter when the tube is in place.")
    print("Type q to quit.\n")

    session_settings = None
    with open(out, "a", newline="") as fh:
        w = csv.writer(fh)
        if new_file:
            w.writerow(CSV_FIELDS)
            fh.flush()
        while True:
            try:
                sid = input("Sample ID> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if sid.lower() in ("q", "quit", "exit"):
                break
            if not sid:
                continue
            if "," in sid:
                print("  Sample ID cannot contain a comma.")
                continue
            if not reader.alive:
                print("  Serial port closed. Reconnect the device and restart the logger.")
                break
            with reader.cond:
                mark = reader.seq
            print(f"  collecting {args.count} readings...", flush=True)
            rows = reader.next_readings(mark, args.count, args.timeout)
            if len(rows) < args.count:
                print(f"  Only {len(rows)} of {args.count} readings within "
                      f"{args.timeout:.0f} s. Is the device on the measure screen? "
                      "Nothing recorded.")
                continue
            stamp = dt.datetime.now().astimezone().isoformat(timespec="seconds")
            row, warnings, settings = summarize(sid, stamp, rows, session_settings)
            if session_settings is None:
                session_settings = settings
            w.writerow(row)
            fh.flush()
            os.fsync(fh.fileno())
            d = dict(zip(CSV_FIELDS, row))
            vals = ""
            if d["value_90_mean"]:
                vals = f"  screen={d['value_90_mean']}"
                if d["value_180_mean"]:
                    vals += f"/{d['value_180_mean']}"
                if d["units"]:
                    vals += f" {d['units']}"
            print(f"  recorded {sid} (n={d['n_readings']}, {d['mode']}): "
                  f"90deg full={d['full_90_mean']}±{d['full_90_sd']} ir={d['ir_90_mean']}  "
                  f"180deg full={d['full_180_mean']}±{d['full_180_sd']} ir={d['ir_180_mean']}{vals}")
            for msg in warnings:
                print(f"  WARNING: {msg}")

    reader.alive = False
    print(f"Saved to {out}")


if __name__ == "__main__":
    main()
