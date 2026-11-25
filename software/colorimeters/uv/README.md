# UV Open Colorimeter: backup and serial logger

Set up on 2026-11-24 for the validation run. No measurements were recorded during setup.

## Device

- IO Rodeo UV Open Colorimeter, firmware 0.2.0.
- Adafruit PyBadge, CircuitPython 8.2.10, board UID 63AB6E68433433532020205135340CFF.
- USB drive: `/Volumes/CIRCUITPY`. Serial port: `/dev/cu.usbmodemXXXX`.

## Backup

- Location: `software/colorimeters/uv/firmware/original/`
- Contents: all 48 files from CIRCUITPY, copied before any change.
- Checksums: `software/colorimeters/uv/firmware/original.sha256` (SHA-256, all 48 files match).

To check the backup:

```
cd software/colorimeters/uv/firmware/original && shasum -a 256 -c ../original.sha256
```

## Files changed

One file changed: `src/colorimeter.py`. Gain, integration time, channel, startup mode,
`configuration.json` and `calibrations.json` are unchanged.

The change does two things:

- The app reads the sensor once per screen update. The screen and the serial line use that same reading.
- On each screen update in measure mode, the app prints one CSV line over serial. The screen and buttons work as before.

Serial format. One `HEADER` line at startup, then one `DATA` line per reading (about 3 per second):

```
HEADER,device_time_s,mode,channel,gain,integration_time,blanked,raw_blank_counts,raw_sample_counts,absorbance,concentration,units,overflow
```

- `device_time_s`: seconds since the device started. The device has no clock. The logger adds the computer's time.
- `blanked`: 1 after you press Blank. 0 means the blank counts come from the automatic startup blank.
- `absorbance`: -log10(sample/blank), set to 0 if negative, as the app does.
- `concentration` and `units`: filled only in a calibration mode (Protein, dsDNA). Empty in Absorbance, Transmittance and Raw Sensor modes.

Copies: `firmware/patched/src/colorimeter.py` (patched file) and `firmware/colorimeter.py.diff`.

Diff:

```diff
--- backup: src/colorimeter.py (IO Rodeo v0.2.0)
+++ device: src/colorimeter.py (patched 2026-11-24)
@@ -53,6 +53,7 @@
         self.is_blanked = False
         self.blank_values = ulab.numpy.ones((constants.NUM_CHANNEL,)) 
         self.channel = None
+        self._raw_cache = None  # one sensor read per loop, shared by display + serial CSV
 
         self.pad = keypad.ShiftRegisterKeys( 
                 clock=board.BUTTON_CLOCK, 
@@ -227,7 +228,8 @@
 
     @property
     def raw_sensor_value(self):
-        value = self.light_sensor.raw_values[self.channel]
+        raw = self._raw_cache if self._raw_cache is not None else self.light_sensor.raw_values
+        value = raw[self.channel]
         if value >= self.light_sensor.max_counts:
             raise LightSensorOverflow('light sensor reading > max_counts')
         return value
@@ -385,9 +387,52 @@
         #    elif self.menu_button_pressed(buttons):
         #        self.mode = Mode.MENU
 
+
+    def print_csv_header(self):
+        print('HEADER,device_time_s,mode,channel,gain,integration_time,blanked,' +
+              'raw_blank_counts,raw_sample_counts,absorbance,concentration,units,overflow')
 
+    def print_csv_reading(self, value, overflow):
+        # One CSV line per displayed reading. Read-only: never changes settings.
+        try:
+            chan = self.channel
+            blank = float(self.blank_values[chan])
+            sample = self._raw_cache[chan] if self._raw_cache is not None else ''
+            absorb = ''
+            if sample != '' and blank > 0 and sample > 0:
+                absorb = -ulab.numpy.log10(float(sample)/blank)
+                absorb = absorb if absorb > 0.0 else 0.0
+                absorb = '%.5f' % absorb
+            conc = ''
+            units = ''
+            if not overflow and self.measurement_name not in self.DEFAULT_MEASUREMENTS:
+                conc = str(value)
+                units = self.measurement_units or ''
+            gain = constants.GAIN_TO_STR.get(self.light_sensor.gain, self.light_sensor.gain)
+            itime = constants.INTEGRATION_TIME_TO_STR.get(
+                    self.light_sensor.integration_time, self.light_sensor.integration_time)
+            fields = [
+                'DATA',
+                '%.3f' % time.monotonic(),
+                str(self.measurement_name),
+                str(constants.CHANNEL_TO_STR.get(chan, chan)),
+                str(gain),
+                str(itime),
+                str(int(self.is_blanked)),
+                '%.1f' % blank,
+                str(sample),
+                str(absorb),
+                str(conc),
+                str(units),
+                str(int(overflow)),
+                ]
+            print(','.join(fields))
+        except Exception as error:
+            print('CSVERR,' + str(error))
+
     def run(self):
 
+        self.print_csv_header()
         while True:
             # Deal with any button presses
             self.handle_button_press()
@@ -396,15 +441,23 @@
             if self.mode == Mode.MEASURE:
 
                 # Get measurement and result to measurment screen
+                value = None
+                overflow = False
                 try:
+                    self._raw_cache = self.light_sensor.raw_values
+                    value = self.measurement_value
                     self.measure_screen.set_measurement(
                             self.measurement_name, 
                             self.measurement_units, 
-                            self.measurement_value,
+                            value,
                             self.configuration.precision
                             )
                 except LightSensorOverflow:
+                    overflow = True
                     self.measure_screen.set_overflow(self.measurement_name)
+                if self.mode == Mode.MEASURE:
+                    self.print_csv_reading(value, overflow)
+                self._raw_cache = None
 
                 # Display whether or not we have blanking data. Not relevant
                 # when device is displaying raw sensor data
```

## Start the logger

1. Connect the colorimeter by USB. Wait for the measure screen.
2. Close any other program that has the serial port open.
3. Run:

```
python3 software/colorimeters/uv/uv_logger.py
```

4. Put in the blank cuvette and press Blank on the device.
5. Put in a sample cuvette. Type the sample ID (for example `U2`) and press Enter.
6. Type `q` to quit.

After Enter, the logger collects the next 5 readings and writes one row. The row has the mean and SD of absorbance and of raw sample counts.
Other fields come from the last reading, except `overflow`, which is 1 if any reading overflowed.
Rows go to `~/openlab/uv-colorimeter/data/YYYY-MM-DD-uv-colorimeter.csv`, one file per day.

Options:

- `--count 10` averages 10 readings per sample ID. The minimum is 2.
- `--port /dev/cu.usbmodemXXXX` sets the port when there is more than one.
- `--out-dir PATH` writes the CSV to a different folder.

The logger opens the port read-only and never sends data to the device. It needs only the Python standard library.
It warns when:

- an SD is more than 2% of its mean (expect this often for blanks and other samples near zero absorbance),
- the device is not blanked,
- a reading overflows,
- mode, channel, gain, integration time or blank changes during the 5 readings.

If both colorimeters are plugged in, pass `--port`.

## Restore the backup

Restore only the changed file. This is enough to undo the change:

```
cp software/colorimeters/uv/firmware/original/src/colorimeter.py /Volumes/CIRCUITPY/src/colorimeter.py && sync
```

Restore the full drive:

```
rsync -a --exclude .fseventsd software/colorimeters/uv/firmware/original/ /Volumes/CIRCUITPY/
```

The device restarts the app after each copy. Watch the screen for an error message.
