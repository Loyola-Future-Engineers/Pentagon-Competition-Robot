# Assembly guide (numbered)

STL / STEP files: `cad/chassis/` and `cad/attachments/<scoop|wedge|grabber|spinner>/`. See the exploded view
(`renders/exploded.png`) and the internals (`renders/internals_cover_hidden.png`).

![Exploded](../renders/exploded.png)

## Chassis

1. Print the tub in PETG. Melt M3 inserts into the 6 cover bosses and the corner gussets, and M4 inserts into the 6
   front attachment holes.
2. Screw the ball caster under the rear (2 x M3) and the PETG skid under the nose (PTFE tape on its face).
3. Drive motors: push each JGA25 gearbox through its clamp until the gearbox face meets the well wall, shaft through the
   wall hole. Tighten the clamp screw and bolt the clamp to the floor (2 x M3).
4. Wheels: press the TPU tyre onto the hub. Slide the hub onto the 4 mm D-shaft and tighten the radial M3 set screw on
   the flat.
5. Front drive: fit the N20 in its clamp and press the 30 T gear onto its shaft. Slide the 6 mm hex shaft through the
   flanged bearings in the ears and through the 30 T hex-bore gear (on the +y side, inside the guard area). Check the
   mesh has slight backlash, then fit the gear guard.
6. Fit the front home microswitch where the scoop arm / crank touches it at the lower end of travel.

## Electronics

7. Mount the ESP32, 3 x DRV8871, the receiver and the 5 V buck on the electronics tray, and screw the tray onto the floor
   ribs (cables run in the rib notches: cable channels).
8. Battery: 2S LiPo in the rear bay under the strap bar (velcro strap through the bar slots). Fit the XT30, fuse and
   rocker switch.
9. Wire per `electronics/wiring/wiring_power_distribution.png`. The E-stop on the cover breaks the motor supply (pole 1)
   and is sensed on GPIO23 (pole 2).
10. Bind the receiver. Set the transmitter **failsafe: SWA = disarmed, throttle centred**. Upload the firmware
    (programming guide).
11. Fit the cover (6 x M3) and the replaceable side, nose and rear panels.

## Attachments (each: about 1 minute)

12. **Scoop:** slide both arms onto the hex shaft ends (outside the ears), then screw the tray between them. Bolt the
    adapter plate on with 6 x M4 thumbscrews.
13. **Wedge:** screw the wedge body to the adapter plate. Slide the flap hub onto the hex shaft.
14. **Grabber:** base on the adapter plate; jaws on 4 mm pins; slider on the base; crank on the hex shaft; M3 crank pin
    through the slider slot; links between the slider pin and the jaw nubs; foam pads on the jaws.
15. **Spinner:** two frame plates on the adapter plate (bearings at the hex shaft and the forward axle); pulley on the
    hex shaft and on the 5 mm axle; belt; hub + 4 foam paddles; cage.
16. Select the matching mode on the transmitter (SWB on for the spinner) and test per the testing guide.
