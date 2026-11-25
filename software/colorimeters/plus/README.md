# Open Colorimeter Plus: backup and serial logger

Set up on 2026-11-24. No measurements were recorded during setup.

## Device

- IO Rodeo Open Colorimeter Plus, firmware 0.1.1.
- Adafruit PyBadge, CircuitPython 9.1.1, board UID DF5DC37C43343353202020513D220CFF.
- Two TSL2591 light sensors on an I2C switch chip: 90° sensor on switch channel 1, 180° sensor on channel 0.
- Each sensor gives two counts: full spectrum and IR.
- USB drive: `/Volumes/CIRCUITPY`. Serial port: `/dev/cu.usbmodem*` (the number can change).

Modes on the device:

- **Raw Count**: full-spectrum counts from both sensors.
- **Irradiance**: µW/cm² from both sensors, from a fixed factory conversion.
- **Relative Units** (startup mode): 90° irradiance × 1000 ÷ the stored Norm reading. Press **Norm** to store the Norm reading, which is the median of 10 readings from the 180° sensor. Until you press Norm, the screen shows `___.__`.

The device has no blank, no LED setting and no calibration file.

## Backup

- Location: `software/colorimeters/plus/firmware/original/`
- Contents: all 57 files from CIRCUITPY, copied before any change.
- Checksums: `software/colorimeters/plus/firmware/original.sha256` (SHA-256, all 57 match).

To check the backup:

```
cd software/colorimeters/plus/firmware/original && shasum -a 256 -c ../original.sha256
```

## Files changed

Two files changed: `src/light_sensor.py` and `src/colorimeter.py`.
`configuration.json`, gain and integration time are unchanged:

| Sensor | Gain | Integration time |
|---|---|---|
| 90° | max | 600ms |
| 180° | med | 300ms |

The change does three things:

- The app reads each sensor once per screen update. The screen and the serial line use the same counts.
- The app prints one CSV line over serial for each new sensor reading. The screen and buttons work as before.
- Lines are at least one integration time apart (600 ms now), so each line holds new counts.

The app also prints `hi` when it changes screens. That line is in the original firmware. The logger ignores it.

Serial format. One `HEADER` line at startup, then one `DATA` line per reading:

```
HEADER,device_time_s,mode,gain_90,itime_90,gain_180,itime_180,full_90,ir_90,full_180,ir_180,max_counts_90,max_counts_180,value_90,value_180,units,norm_180
```

- `device_time_s`: seconds since the device started. The logger adds the computer's time.
- `full_*`, `ir_*`: raw counts. `max_counts_*` is the saturation limit: 36863 at 100ms, 65535 otherwise.
- `value_90`, `value_180`: the value on screen. Relative Units has only `value_90`. Empty before Norm is pressed.
- `norm_180`: the stored Norm reading. Empty until Norm is pressed.

Copies: `firmware/patched/src/` (patched files) and `firmware/firmware.diff`.

Diff:

```diff
--- backup: src/light_sensor.py (IO Rodeo v0.1.1)
+++ device: src/light_sensor.py (patched 2026-11-24)
@@ -21,6 +21,9 @@
 
     def __init__(self, i2c):
 
+        # One register read per loop, shared by display + serial CSV (None = read live)
+        self._raw_cache = None
+
         # Set up light sensor
         try:
             self._device = adafruit_tsl2591.TSL2591(i2c)
@@ -30,7 +33,21 @@
         self.integration_time = self.DEFAULT_INTEGRATION_TIME 
         self.channel = 0
 
+    def latch(self):
+        # Read (full, ir) counts once; value/values/irradiance use them until unlatch()
+        self._raw_cache = self._device.raw_luminosity
+        return self._raw_cache
+
+    def unlatch(self):
+        self._raw_cache = None
+
     @property
+    def raw(self):
+        if self._raw_cache is not None:
+            return self._raw_cache
+        return self._device.raw_luminosity
+
+    @property
     def max_counts(self):
         if self.integration_time == adafruit_tsl2591.INTEGRATIONTIME_100MS:
             return self.TSL2591_MAX_COUNT_100MS 
@@ -39,7 +56,7 @@
 
     @property
     def value(self):
-        value = self._device.raw_luminosity[self.channel]
+        value = self.raw[self.channel]
         if value >= self.max_counts:
             raise LightSensorOverflow('light sensor reading > max_counts')
         #print(value)
@@ -47,7 +64,7 @@
 
     @property
     def values(self):
-        values = self._device.raw_luminosity
+        values = self.raw
         for v in values:
             if v >= self.max_counts:
                 raise LightSensorOverflow('light sensor reading > max_counts')
@@ -59,7 +76,7 @@
 
     @property
     def irradiance(self):
-        raw_value = self._device.raw_luminosity[0]/(self.again*self.atime)
+        raw_value = self.raw[0]/(self.again*self.atime)
         return raw_value*self.IRRADIANCE_COEFF
 
     @property
--- backup: src/colorimeter.py (IO Rodeo v0.1.1)
+++ device: src/colorimeter.py (patched 2026-11-24)
@@ -35,6 +35,9 @@
             ]
             
     def __init__(self):
+
+        # Serial CSV output: time of last DATA line (None = print header first)
+        self._csv_last = None
 
         # Screens
         self.measurement_screen = None
@@ -265,8 +268,67 @@
             return
         if event.key_number == constants.BUTTON['menu']: 
             self.mode = Mode.MENU
+
+    def print_csv_header(self):
+        print('HEADER,device_time_s,mode,gain_90,itime_90,gain_180,itime_180,' +
+              'full_90,ir_90,full_180,ir_180,max_counts_90,max_counts_180,' +
+              'value_90,value_180,units,norm_180')
+
+    def csv_value(self, value):
+        if value is None or value == '___.__':
+            return ''
+        if isinstance(value, float):
+            return '%.6g' % value
+        return str(value)
 
+    def maybe_print_csv(self):
+        # One DATA line per new sensor reading: wait at least the longest
+        # integration time between lines so each line holds fresh counts.
+        # Read-only: never changes settings.
+        now = time.monotonic()
+        s90 = self.light_sensor_90
+        s180 = self.light_sensor_180
+        period = max(s90.atime, s180.atime) / 1000.0
+        if self._csv_last is not None and (now - self._csv_last) < period:
+            return
+        self._csv_last = now
+        try:
+            full_90, ir_90 = s90.raw
+            full_180, ir_180 = s180.raw
+            try:
+                value = self.measurement.value
+            except Exception as error:
+                value = 'ERR ' + str(error)
+            if isinstance(value, tuple):
+                value_90, value_180 = value
+            else:
+                value_90, value_180 = value, None
+            norm = getattr(self.measurement, 'norm_sample_180', None)
+            fields = [
+                'DATA',
+                '%.3f' % now,
+                str(self.measurement.name),
+                str(constants.GAIN_TO_STR.get(s90.gain, s90.gain)),
+                str(constants.INTEGRATION_TIME_TO_STR.get(s90.integration_time, s90.integration_time)),
+                str(constants.GAIN_TO_STR.get(s180.gain, s180.gain)),
+                str(constants.INTEGRATION_TIME_TO_STR.get(s180.integration_time, s180.integration_time)),
+                str(full_90),
+                str(ir_90),
+                str(full_180),
+                str(ir_180),
+                str(s90.max_counts),
+                str(s180.max_counts),
+                self.csv_value(value_90),
+                self.csv_value(value_180),
+                str(self.measurement.units or ''),
+                self.csv_value(None if norm is None else float(norm)),
+                ]
+            print(','.join(fields))
+        except Exception as error:
+            print('CSVERR,' + str(error))
+
     def run(self):
+        self.print_csv_header()
         while True:
 
             # Deal with any button presses
@@ -274,8 +336,15 @@
 
             # Update display based on the current operating mode
             if self.mode == Mode.MEASURE:
-                self.measurement_screen.update(self.measurement, self.battery_monitor)
-                self.measurement_screen.show()
+                try:
+                    self.light_sensor_90.latch()
+                    self.light_sensor_180.latch()
+                    self.measurement_screen.update(self.measurement, self.battery_monitor)
+                    self.measurement_screen.show()
+                    self.maybe_print_csv()
+                finally:
+                    self.light_sensor_90.unlatch()
+                    self.light_sensor_180.unlatch()
 
             elif self.mode == Mode.MENU:
                 self.menu_screen.show()
```

## Start the logger

1. Connect the colorimeter by USB. Wait for the measure screen.
2. Close any other program that has the serial port open.
3. Run:

```
python3 software/colorimeters/plus/plus_logger.py
```

4. Put in a 0.2 mL tube. Type an ID and press Enter. Use IDs to mark blanks (for example `blank1`) and samples (for example `B4`).
5. Type `q` to quit.

After Enter, the logger collects the next 3 readings (about 2 s) and writes one row. The row has the mean and SD of each count, and of the screen value when it is a number.
Other fields come from the last reading. Rows go to `~/openlab/colorimeter-plus/data/YYYY-MM-DD-colorimeter-plus.csv`.

The logger warns when:

- a count is at or above 90% of the sensor maximum,
- gain or integration time differs from the first row of the session,
- mode, gain or integration time changes during the 3 readings,
- the screen shows OVFL or an error.

Options: `--count 5` (readings per row), `--port /dev/cu.usbmodemXXXX`, `--out-dir PATH`.
If both colorimeters are plugged in, pass `--port`. The logger tells you if the port is the UV colorimeter.

The logger opens the port read-only and never sends data to the device. It needs only the Python standard library.

## Restore the backup

Restore only the two changed files. This is enough to undo the change:

```
cp software/colorimeters/plus/firmware/original/src/light_sensor.py software/colorimeters/plus/firmware/original/src/colorimeter.py /Volumes/CIRCUITPY/src/ && sync
```

Restore the full drive:

```
rsync -a --exclude .fseventsd software/colorimeters/plus/firmware/original/ /Volumes/CIRCUITPY/
```

The device restarts the app after each copy. Watch the screen for an error message.
