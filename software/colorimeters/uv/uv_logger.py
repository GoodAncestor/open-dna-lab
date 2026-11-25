#!/usr/bin/env python3
"""UV Open Colorimeter serial logger.

Reads the DATA lines that the patched firmware prints on every screen update.
Before each reading it asks for a sample ID. After you press Enter it collects
the next N new readings (default 5) and appends ONE row per sample to:

    <out-dir>/<YYYY-MM-DD>-uv-colorimeter.csv

The row holds the mean and sample SD of absorbance and raw sample counts.
All other fields come from the last of the N readings, except `overflow`,
which is 1 if any of the N readings overflowed. It warns if an SD is more than
2% of its mean.

Standard library only. The port is opened READ-ONLY: the logger never sends
bytes to the device (a keypress on the serial console can stop the app).

Usage:
    python3 uv_logger.py                      # auto-detect /dev/cu.usbmodem*
    python3 uv_logger.py --port /dev/cu.usbmodemXXXX --count 10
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
    "device_time_s", "mode", "channel", "gain", "integration_time", "blanked",
    "raw_blank_counts", "raw_sample_counts", "absorbance", "concentration",
    "units", "overflow",
]
CSV_FIELDS = [
    "host_timestamp", "sample_id", "n_readings", "device_time_s", "mode", "channel",
    "gain", "integration_time", "blanked", "raw_blank_counts",
    "raw_sample_counts_mean", "raw_sample_counts_sd", "absorbance_mean", "absorbance_sd",
    "concentration", "units", "overflow",
]
# Fields that must be the same in all N readings for the mean to be valid.
SAME_FIELDS = ["mode", "channel", "gain", "integration_time", "blanked", "raw_blank_counts"]
SD_LIMIT = 0.02  # warn if SD > 2% of mean
DEFAULT_OUT = os.path.expanduser("~/openlab/uv-colorimeter/data")


def mean_sd(values):
    """Mean and sample SD of numeric strings. Returns (None, None) if any is not numeric."""
    try:
        nums = [float(v) for v in values]
    except ValueError:
        return None, None
    return statistics.mean(nums), (statistics.stdev(nums) if len(nums) > 1 else 0.0)


def summarize(sid, stamp, rows):
    """Build one CSV row from N device readings. Returns (csv_row, warnings)."""
    recs = [dict(zip(DEVICE_FIELDS, r)) for r in rows]
    last = recs[-1]
    warnings = []
    stats = {}
    for name, fmt in (("raw_sample_counts", "%.1f"), ("absorbance", "%.5f")):
        m, sd = mean_sd([r[name] for r in recs])
        if m is None:
            stats[name] = ("", "")
            warnings.append(f"{name}: a reading has no value, mean and SD not computed.")
            continue
        stats[name] = (fmt % m, fmt % sd)
        if m > 0 and sd > SD_LIMIT * m:
            warnings.append(f"{name} SD is {100 * sd / m:.1f}% of the mean (limit 2%).")
        elif m == 0 and sd > 0:
            warnings.append(f"{name} mean is 0, so SD as % of mean is undefined.")
    for name in SAME_FIELDS:
        if len({r[name] for r in recs}) > 1:
            warnings.append(f"{name} changed during the {len(recs)} readings.")
    overflow = "1" if any(r["overflow"] == "1" for r in recs) else "0"
    if overflow == "1":
        warnings.append("sensor overflow in at least one reading.")
    if last["blanked"] == "0":
        warnings.append("device NOT blanked (press Blank with the blank cuvette).")
    row = [
        stamp, sid, len(recs), last["device_time_s"], last["mode"], last["channel"],
        last["gain"], last["integration_time"], last["blanked"], last["raw_blank_counts"],
        stats["raw_sample_counts"][0], stats["raw_sample_counts"][1],
        stats["absorbance"][0], stats["absorbance"][1],
        last["concentration"], last["units"], overflow,
    ]
    return row, warnings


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
    ap.add_argument("--count", type=int, default=5,
                    help="consecutive readings averaged per sample (default 5)")
    ap.add_argument("--timeout", type=float, default=10.0,
                    help="seconds to wait for readings (default 10)")
    args = ap.parse_args()

    port = args.port or find_port()
    os.makedirs(args.out_dir, exist_ok=True)
    out = os.path.join(args.out_dir, f"{dt.date.today().isoformat()}-uv-colorimeter.csv")
    new_file = not os.path.exists(out) or os.path.getsize(out) == 0
    if not new_file:
        with open(out, newline="") as fh:
            header = next(csv.reader(fh), None)
        if header != CSV_FIELDS:
            sys.exit(f"{out} has a different column layout. "
                     "Use --out-dir to write to another folder.")
    if args.count < 2:
        sys.exit("--count must be 2 or more to compute an SD.")

    reader = SerialReader(port)
    reader.start()
    print(f"Port:   {port} (read-only)")
    print(f"Output: {out}")
    print("Type a sample ID (e.g. U2) and press Enter when the cuvette is in place.")
    print("Type q to quit.\n")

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
            row, warnings = summarize(sid, stamp, rows)
            w.writerow(row)
            fh.flush()
            os.fsync(fh.fileno())
            d = dict(zip(CSV_FIELDS, row))
            conc = f"  conc={d['concentration']} {d['units']}" if d["concentration"] else ""
            print(f"  recorded {sid} (n={d['n_readings']}): mode={d['mode']} ch={d['channel']} "
                  f"A={d['absorbance_mean']}±{d['absorbance_sd']} "
                  f"sample={d['raw_sample_counts_mean']}±{d['raw_sample_counts_sd']} "
                  f"blank={d['raw_blank_counts']}{conc}")
            for msg in warnings:
                print(f"  WARNING: {msg}")

    reader.alive = False
    print(f"Saved to {out}")


if __name__ == "__main__":
    main()
