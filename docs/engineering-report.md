# Engineering report: pentagon educational competition robot

**Status:** design, CAD and analysis only. Nothing has been built or tested. Motor figures are typical listing values
(assumed). All performance numbers are analytical estimates.

## 1. Objective

A compact, remotely controlled two-wheel-drive robot with a house-shaped pentagon chassis. A third motor drives
interchangeable, **non-cutting** front mechanisms for classroom demonstrations and controlled challenges. The
priorities are reliability, easy repair, modularity and safe educational use.

## 2. Layout

| Item | Choice | Reason |
|---|---|---|
| Chassis | one PETG tub, 195 x 170 x 50 mm; pentagon with an 80 mm flat front | prints in one piece (within 250 mm), PETG survives knocks; corners reinforced with gusset bosses |
| Wheels | 64 x 20 mm PETG hubs with TPU tyres, fully recessed in side wells | no exposed wheels at the sides; tyres replaceable |
| Drive | 2 x JGA25-370 6 V 280 rpm gear motors on 2S (PWM capped at 85 %) | best push and ramp ability of the options (section 4), cheap, robust metal gearbox |
| Support | 1/2 in ball caster at the rear, PETG skid under the nose | simple, no extra moving parts |
| Front drive | N20 1:298 + encoder, 30 T : 30 T gear pair, 6 mm hex output shaft in flanged bearings | short enough for the narrowing nose; the encoder gives position control; the gear is guarded |
| Attachment interface | hex shaft (driven) + adapter plate with 6 x M4 thumbscrew holes | swap an attachment in under a minute |
| Panels | side, nose and rear panels screwed on (PLA or TPU) | replaceable exterior; TPU panels act as bumpers |
| Controller | ESP32 + FlySky FS-i6X / FS-iA6B (iBUS) | the receiver's own failsafe plus a firmware timeout; hobby radios are reliable and range-tested; the ESP32 has a spare UART |
| Drivers | 3 x DRV8871 | one identical driver per motor; 3.6 A peak; built-in protections |

## 3. Front mechanisms (all non-cutting)

| Attachment | How it works | Travel / limits | Safety |
|---|---|---|---|
| Lifting scoop | arms keyed on the hex shaft lift a 76 mm tray 70 deg | home switch + encoder soft limits; hard stop at the ears | rounded 2 mm lip, slow (100 rpm gearmotor), stall release |
| Pushing wedge | fixed ramp (rounded toe) + hex-driven flap tilting 0-30 deg | encoder limits | no sharp edges (1.2 mm fillets) |
| Articulated grabber | crank -> Scotch yoke -> slider -> two constant-length toggle links -> jaws | jaws +35 deg (open) to -2 deg (closed); solved kinematics | foam pads, about 3 N per jaw, stall release |
| Foam spinner | hex pulley -> GT2 belt (1:1) -> forward axle with 4 EVA foam paddles | one direction, at most 60 rpm | foam paddles, full cage, kinetic energy about 0.6 mJ |

The grabber was iterated twice using the solved kinematics. The first nub position gave almost no jaw motion; the
second closed in the wrong direction. The final geometry closes smoothly and monotonically. The spinner's foam wheel is
belt-driven to a forward axle, because a rotor on the hex shaft itself would sweep through the robot's own nose.

## 4. Drive analysis (analytical)

Assumptions:
* brushed-DC linear torque-speed model;
* tyre friction mu = 0.8;
* rolling resistance Crr = 0.03;
* wheel efficiency 85 %;
* 80 % of the weight on the drive wheels;
* mass from CAD: **0.73 kg chassis, about 0.79 kg with an attachment**.

| Option (pair) | Top speed | Pushing force | Stall force | Launch accel | Cruise / pushing current | Cost |
|---|---|---|---|---|---|---|
| TT 1:48 | 0.67 m/s | 4.5 N (motor limited) | 4.5 N | 5.3 m/s^2 | 0.45 / 3.2 A | $6 |
| N20 1:100 | 1.01 m/s | 5.0 N (traction) | 5.6 N | 6.0 m/s^2 | 0.18 / 1.3 A | $12 |
| **JGA25-370 6 V 280 rpm (selected)** | **0.97 m/s** | **5.0 N (traction)** | **25 N** | **6.0 m/s^2** | **0.24 / 1.1 A** | $28 |
| JGA25-370 12 V on 3S | 0.78 m/s | 5.0 N (traction) | 18 N | 6.0 m/s^2 | 0.18 / 0.6 A | $28 |

* At this light mass the N20 is also traction-limited, by a margin of only about 10 %. The JGA25-370 is chosen for:
  * its metal gearbox and 4 mm shaft, which take the side loads of a direct-mounted wheel and repeated pushing impacts;
  * its large stall-force reserve (25 N against 5 N of traction). The robot slips rather than stalls, which protects
    the gearboxes and drivers.
* The N20 option suits a lighter, younger-class build (BOM alternatives).
* Ramps: up to the traction limit (about 37 deg on clean, dry surfaces).
* Wheel diameter: larger wheels are faster but give less force; 64 mm balances about 1 m/s with traction-limited
  pushing (`charts/wheel_diameter_comparison.png`).
* Runtime on the 2S 1300 mAh pack (80 % usable): about 4.3 h in a mostly-idle classroom demo, 2.5 h in a driving
  challenge, about 1.5 h in a worst-case pushing match (`charts/battery_runtime.png`).

![Motors](../charts/motor_configuration_comparison.png)

## 5. Front mechanism loads (analytical)

| Item | Value |
|---|---|
| Front motor torque at 6.3 V (N20 1:298) | about 0.32 N m at stall |
| Scoop + 150 g payload at 72 mm | 0.17 N m; margin 1.9 |
| Wedge flap | 0.013 N m |
| Grabber jaw force | about 3 N per jaw (foam-padded) |
| Spinner kinetic energy at 60 rpm | about 0.6 mJ (harmless) |

## 6. Safety and control

* **Arming:** the robot moves only when SWA is armed **and** the sticks were centred at arming.
* **Failsafe:** no valid iBUS frame for 100 ms, or the receiver failsafe (set to disarm), stops all motors. The
  operator must re-centre the sticks after any failsafe.
* **E-stop** on the cover: one pole cuts the motor supply in hardware, the second is sensed by the ESP32.
* **Electrical protection:** 5 A fuse; the DRV8871 has current limiting and thermal shutdown; low-battery cut-off at
  6.6 V.
* **Motion limits:**
  * drive slew limit (2.5 full-scale per second), speed-limit knob (30-100 %);
  * the front mechanism homes to a limit switch, has encoder soft limits, and releases on stall (400 ms);
  * the spinner is speed-capped.

## 7. Mass and cost

* Chassis mass is about 0.73 kg without an attachment (277 g printed + motors, battery, electronics;
  `charts/chassis_mass.png`); attachments add 40-80 g.
* Cost is about $260 CAD, including about $75 for the transmitter and receiver (purchased $250 + filament $9;
  `bom/README.md`).

## 8. Limitations

* Nothing built or tested. Motor constants, friction and duty cycles are assumptions.
* Gear teeth are simplified trapezoids in CAD; use a proper involute gear generator before printing, or buy module-1
  30 T gears.
* The grabber force estimate ignores friction in the yoke.
* The spinner belt is short (about 120 mm loop); check the tension after assembly.
