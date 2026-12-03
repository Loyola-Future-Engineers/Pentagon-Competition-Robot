# Pentagon Competition Robot: modular, non-cutting educational robot

A compact two-wheel-drive robot with a house-shaped pentagon chassis and a third motor for **interchangeable front
mechanisms**: lifting scoop, pushing wedge, articulated grabber, and a caged foam spinner. It is controlled with a hobby
2.4 GHz radio, with a hardware E-stop and a signal-loss failsafe. It is built for classrooms and controlled challenges.

> Status: design and analysis. Not yet built or tested. Performance numbers are analytical estimates using typical
> motor data.

![Front mechanisms](animations/front_mechanisms.gif)

| Scoop | Wedge | Grabber | Foam spinner |
|---|---|---|---|
| ![](renders/robot_scoop.png) | ![](renders/robot_wedge.png) | ![](renders/robot_grabber.png) | ![](renders/robot_spinner.png) |

## Specifications (estimates)

| Item | Value |
|---|---|
| Footprint | 195 x 170 mm pentagon (80 mm flat front), 61 mm tall; 210 mm long including the front ears |
| Mass | about 0.73 kg (chassis) + 40-80 g per attachment |
| Drive | 2 x JGA25-370 6 V 280 rpm, 64 mm wheels, 2S LiPo |
| Top speed | about 0.97 m/s |
| Pushing force | about 5 N (traction-limited; motors could give 25 N) |
| Runtime (2S 1300 mAh) | about 4.3 h demo, 2.5 h challenge, 1.5 h pushing match |
| Front mechanism | N20 1:298 + encoder; 6 mm hex output; homing, soft limits, stall release |
| Cost | about $260 CAD (including about $75 for the transmitter and receiver) |

## Design highlights

* **Chassis:**
  * single-piece PETG tub with reinforced corners, recessed wheel wells and cable-channel ribs;
  * removable cover and replaceable side, nose and rear panels (TPU panels act as bumpers);
  * separate battery and electronics bays.
* **Attachment interface:** a driven hex shaft plus 6 x M4 thumbscrew holes. Swap an attachment in about a minute.
  Each attachment has its own CAD folder.
* **Grabber:** crank -> Scotch yoke -> slider -> two constant-length toggle links -> jaws. The jaw angle is solved, not
  animated: +35 deg open to -2 deg closed.
* **Safety:**
  * the robot arms only with the sticks centred;
  * 100 ms signal-loss stop, plus the receiver failsafe set to disarm;
  * E-stop cuts the motor power;
  * 5 A fuse, low-battery stop, slew and speed limits;
  * no blades or sharp edges anywhere.

## Repository map

| Path | Contents |
|---|---|
| `botlib/` | CadQuery parts, assembly (`robot.py`), analysis, charts, BOM, build |
| `cad/chassis/{stl,step}` | chassis parts (tub, cover, panels, mounts, gears, wheels, tray ...) |
| `cad/attachments/<scoop,wedge,grabber,spinner>/{stl,step}` | one folder per front mechanism |
| `cad/assemblies`, `cad/exploded`, `cad/step/assemblies` | assembled / exploded models per attachment, STEP, viewer |
| `renders/`, `animations/`, `drawings/` | renders, attachment animation, dimensioned drawings |
| `charts/`, `data/` | motor / wheel / runtime / mass comparisons; analysis data |
| `firmware/robot_controller/` | ESP32 sketch + host-tested `drive.h` |
| `electronics/`, `bom/`, `docs/` | wiring and pins; BOM; report, assembly, programming, printing, testing, safety |

## Build and test

```bash
pip install -r requirements.txt
python tools/build.py      # about 3 min
python tools/validate.py   # interference: 4 attachments x 3 poses
pytest -q
arduino-cli compile --fqbn esp32:esp32:esp32 firmware/robot_controller
```

## Charts

| | |
|---|---|
| ![](charts/motor_configuration_comparison.png) | ![](charts/wheel_diameter_comparison.png) |
| ![](charts/battery_runtime.png) | ![](charts/chassis_mass.png) |

## Documentation

[Engineering report](docs/engineering-report.md) · [Assembly](docs/assembly-guide.md) · [Programming](docs/programming.md) ·
[Printing](docs/printing.md) · [Testing](docs/testing-guide.md) · [Safety](docs/safety.md) · [BOM](bom/README.md) ·
[Electronics](electronics/README.md)

## Limitations

* Nothing built or tested; motor constants, friction and duty cycles are assumed.
* The CAD gears use simplified tooth profiles. Use an involute generator or buy module-1 30 T gears.
* The grabber force estimate ignores yoke friction.

## License

MIT
