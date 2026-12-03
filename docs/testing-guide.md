# Testing procedures

None of these tests has been performed for this repository. Record the results in `data/measured/`.

## Bench (wheels off the ground, attachment fitted)

| # | Test | Pass |
|---|---|---|
| 1 | Power on, disarmed | no motor moves; LED blinks |
| 2 | Arm with throttle NOT centred | refuses to drive until centred |
| 3 | Transmitter off (failsafe) | motors stop within 0.1 s; LED blinks |
| 4 | E-stop pressed | motor supply cut (measure VM = 0 V); firmware stops |
| 5 | Steering / throttle directions | forward = forward; right stick right = turn right (swap motor leads if not) |
| 6 | Speed knob | 30 % to 100 % changes the top speed |
| 7 | Front homing | mechanism drives to the home switch at power-up, then follows CH3 within limits |
| 8 | Stall release | hold the scoop: the motor releases within 0.5 s |
| 9 | Spinner | one direction only; at most 60 rpm (count with a phone video) |

## Floor (controlled area, no bystanders within 2 m)

| # | Test | Compare with |
|---|---|---|
| 10 | Top speed over 3 m (timed, 3 runs) | about 0.97 m/s estimate |
| 11 | Pushing force (luggage scale against a wall) | about 5 N (traction-limited) estimate |
| 12 | Ramp climb (board at increasing angle) | traction limit about 37 deg on clean surfaces |
| 13 | Runtime (challenge-style driving until low-battery stop) | about 2.5 h estimate |
| 14 | Each attachment: 20 cycles with the test objects | no binding, limits respected |

## Software (run here)

`pytest -q` runs:
* the firmware logic (iBUS, mixing, gate, slew);
* the part validity checks;
* the grabber kinematics;
* the drive and mechanism analysis;
* the interference record (4 attachments x 3 poses).
