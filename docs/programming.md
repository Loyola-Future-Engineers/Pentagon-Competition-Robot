# Programming instructions

```bash
arduino-cli core install esp32:esp32 --additional-urls https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/robot_controller
arduino-cli upload  --fqbn esp32:esp32:esp32 -p /dev/ttyUSB0 firmware/robot_controller
arduino-cli monitor -p /dev/ttyUSB0 -c baudrate=115200
```

No external libraries are needed. `drive.h` holds the logic (iBUS decoding, mixing, slew limit, arming gate) and is
unit-tested on a PC (`pytest tests/test_firmware_logic.py`). The firmware compiles at 23 % flash.

## Transmitter set-up (FlySky FS-i6X)

| Channel | Control | Use |
|---|---|---|
| CH1 | right stick X | steering |
| CH2 | right stick Y | throttle (forward / reverse) |
| CH3 | left stick Y | front mechanism: position (scoop / flap / grabber) or speed (spinner) |
| CH5 | SWA | ARM (up) / KILL (down) |
| CH6 | VRA | speed limit 30-100 % (start classes at 30 %) |
| CH7 | SWB | spinner mode (one-direction speed control) |

* Set the output to iBUS. Failsafe: CH5 to disarm (about 1000 us), all sticks centred. Check it by switching the
  transmitter off: the status LED must start blinking and the robot must stop.
* Arming needs the sticks centred. After any failsafe or E-stop, re-centre the sticks to drive again.

## Tuning constants (in the sketch)

| Constant | Default | Meaning |
|---|---|---|
| `DRIVE_MAX` | 0.85 | voltage cap for the 6 V motors on 2S |
| `ACCEL` | 2.5 /s | drive slew limit |
| `FRONT_LIMIT` | 70 deg | front mechanism travel after homing |
| `FRONT_MAX` | 0.8 | front motor power cap |
| `VBAT_LOW` | 6.6 V | low-battery stop |
