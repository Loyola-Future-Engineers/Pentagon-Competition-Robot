# Bill of materials

Canadian retail **estimates** (late 2026), not quotes. No product links (none verified).

| Group | Cost (CAD) |
|---|---|
| Purchased (incl. transmitter about $75) | 250 |
| Filament (PETG 194 g, PLA 127 g, TPU 19 g) | 9 |
| **Total** | **259** |

Chassis mass estimate 732 g (+ 40-80 g per attachment).

## Purchased

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| E01 | ESP32 DevKit V1 | 3 UARTs (iBUS receiver on UART2), PWM, encoder counter | 28 × 54 | - | 1 | 12.00 | 12.00 | electronics retailer | | |
| E02 | FlySky FS-i6X transmitter + FS-iA6B receiver | 2.4 GHz, iBUS output, receiver failsafe configurable | - | - | 1 | 75.00 | 75.00 | hobby retailer | | any iBUS / SBUS system works |
| E03 | DRV8871 motor driver | 3.6 A, 6.5-45 V, current limit by resistor | 25 × 20 | - | 3 | 7.00 | 21.00 | electronics retailer | | |
| M01 | JGA25-370 6 V 280 rpm gear motor | 4 mm D-shaft, drive | 25 × 54 | - | 2 | 14.00 | 28.00 | electronics retailer | | |
| M02 | N20 1:298 gear motor with encoder | front mechanism, 3 mm D-shaft | 12 × 10 × 34 | - | 1 | 9.00 | 9.00 | electronics retailer | | |
| E04 | 2S 1300 mAh LiPo, hard case, XT30 | | 70 × 35 × 18 | LiPo | 1 | 22.00 | 22.00 | hobby retailer | | charge in a LiPo bag, attended |
| E05 | Buck converter 5 V 3 A | ESP32 + receiver | - | - | 1 | 5.00 | 5.00 | electronics retailer | | |
| E06 | Latching E-stop 22 mm (NC, 2 pole) | pole 1 cuts motor power; pole 2 sensed | - | - | 1 | 9.00 | 9.00 | electronics retailer | | |
| E07 | Rocker switch + 5 A blade fuse + XT30 pair | | - | - | 1 | 6.00 | 6.00 | electronics retailer | | |
| E08 | Limit microswitches | scoop down / grabber open homing | - | - | 2 | 1.00 | 2.00 | electronics retailer | | |
| E09 | Wire, JST connectors, heat-shrink | | - | - | 1 | 10.00 | 10.00 | electronics retailer | | |
| H01 | 6 mm hex shaft, 90 mm + 2 flanged hex-bore bearings | front output | - | steel | 1 | 12.00 | 12.00 | robotics supplier | | |
| H02 | Ball caster 1/2 in | rear support | - | steel | 1 | 4.00 | 4.00 | robotics supplier | | |
| H03 | GT2 20 T pulleys (5 mm) x 2 + 6 mm belt loop 120 mm + 5 mm axle + 2 × 625 bearings | spinner module | - | - | 1 | 14.00 | 14.00 | 3D-printer supplier | | |
| H04 | M3 / M4 hardware + heat-set inserts | M4 thumbscrews for attachments | - | steel | 1 | 15.00 | 15.00 | hardware | | |
| H05 | EVA foam sheet 10 mm + foam pads | spinner paddles, grabber jaw pads | - | EVA | 1 | 6.00 | 6.00 | craft store | | |

## Manufactured (printed): chassis + all four attachments

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| P01 | chassis/chassis_tub | printed | 210.5 × 170.0 × 51.0 | PETG (tough, slightly flexible on impacts) | 1 | 3.04 | 3.04 | printed in-house | | about 108.6 g each; 0.24 mm, 4 walls, 25 %; floor down; supports: none |
| P02 | chassis/top_cover | printed | 195.0 × 170.0 × 3.0 | PLA | 1 | 0.72 | 0.72 | printed in-house | | about 28.7 g each; 0.2 mm, 3 walls, 15 %; top face down; supports: none |
| P03 | chassis/side_panel_left | printed | 44.0 × 23.0 × 3.0 | PLA / TPU (bumper) | 1 | 0.03 | 0.03 | printed in-house | | about 1.3 g each; 0.2 mm, 3 walls, 20 %; flat; supports: none |
| P04 | chassis/side_panel_right | printed | 44.0 × 23.0 × 3.0 | PLA / TPU (bumper) | 1 | 0.03 | 0.03 | printed in-house | | about 1.3 g each; 0.2 mm, 3 walls, 20 %; flat; supports: none |
| P05 | chassis/nose_panel_left | printed | 55.2 × 44.0 × 39.5 | PLA / TPU (bumper) | 1 | 0.09 | 0.09 | printed in-house | | about 3.7 g each; 0.2 mm, 3 walls, 20 %; flat; supports: none |
| P06 | chassis/nose_panel_right | printed | 55.2 × 44.0 × 39.5 | PLA / TPU (bumper) | 1 | 0.09 | 0.09 | printed in-house | | about 3.7 g each; 0.2 mm, 3 walls, 20 %; flat; supports: none |
| P07 | chassis/rear_bumper | printed | 150.0 × 44.0 × 3.0 | PLA / TPU (bumper) | 1 | 0.21 | 0.21 | printed in-house | | about 8.3 g each; 0.2 mm, 3 walls, 20 %; flat; supports: none |
| P08 | chassis/drive_motor_mount_left | printed | 40.0 × 35.0 × 16.0 | PETG | 1 | 0.14 | 0.14 | printed in-house | | about 5.0 g each; 0.2 mm, 4 walls, 50 %; base down; supports: none |
| P09 | chassis/drive_motor_mount_right | printed | 40.0 × 35.0 × 16.0 | PETG | 1 | 0.14 | 0.14 | printed in-house | | about 5.0 g each; 0.2 mm, 4 walls, 50 %; base down; supports: none |
| P10 | chassis/front_motor_mount | printed | 32.0 × 26.0 × 14.0 | PETG | 1 | 0.10 | 0.10 | printed in-house | | about 3.5 g each; 0.2 mm, 4 walls, 50 %; base down; supports: none |
| P11 | chassis/gear_30T_motor | printed | 32.0 × 31.9 × 6.0 | PETG / nylon | 1 | 0.14 | 0.14 | printed in-house | | about 5.0 g each; 0.12 mm, 3 walls, 100 %; flat; supports: none |
| P12 | chassis/gear_30T_hex | printed | 32.0 × 31.9 × 6.0 | PETG / nylon | 1 | 0.14 | 0.14 | printed in-house | | about 4.9 g each; 0.12 mm, 3 walls, 100 %; flat; supports: none |
| P13 | chassis/gear_guard | printed | 37.0 × 31.0 × 12.0 | PETG | 1 | 0.11 | 0.11 | printed in-house | | about 3.9 g each; 0.2 mm, 4 walls, 50 %; base down; supports: none |
| P14 | chassis/wheel_hub | printed | 56.0 × 55.8 × 20.0 | PETG hub + TPU 95A tyre | 2 | 0.78 | 1.56 | printed in-house | | about 27.8 g each; 0.2 mm, 4 walls, 40 %; flat; supports: none |
| P15 | chassis/tyre_TPU | printed | 64.0 × 63.8 × 18.0 | PETG hub + TPU 95A tyre | 2 | 0.39 | 0.78 | printed in-house | | about 9.7 g each; 0.2 mm, 4 walls, 40 %; flat; supports: none |
| P16 | chassis/electronics_tray | printed | 110.0 × 70.0 × 7.5 | PLA | 1 | 0.21 | 0.21 | printed in-house | | about 8.5 g each; 0.2 mm, 3 walls, 20 %; flat; supports: none |
| P17 | chassis/battery_strap_bar | printed | 66.0 × 10.0 × 4.0 | PLA | 1 | 0.03 | 0.03 | printed in-house | | about 1.0 g each; 0.2 mm, 3 walls, 20 %; flat; supports: none |
| P18 | chassis/front_skid | printed | 40.0 × 24.0 × 4.0 | PETG | 1 | 0.07 | 0.07 | printed in-house | | about 2.5 g each; 0.2 mm, 4 walls, 50 %; base down; supports: none |
| P19 | chassis/attachment_adapter_plate | printed | 54.0 × 16.0 × 4.0 | PLA (PETG for arms) | 4 | 0.04 | 0.17 | printed in-house | | about 1.7 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P20 | scoop/scoop_arm | printed | 89.0 × 19.5 × 6.0 | PLA (PETG for arms) | 2 | 0.07 | 0.14 | printed in-house | | about 2.9 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P21 | scoop/scoop_tray | printed | 76.0 × 60.0 × 25.0 | PLA (PETG for arms) | 1 | 0.29 | 0.29 | printed in-house | | about 11.5 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P22 | wedge/wedge_body | printed | 55.0 × 54.0 × 22.5 | PLA (PETG for arms) | 1 | 0.29 | 0.29 | printed in-house | | about 11.6 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P23 | wedge/wedge_flap | printed | 40.0 × 38.0 × 16.0 | PLA (PETG for arms) | 1 | 0.17 | 0.17 | printed in-house | | about 6.9 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P24 | grabber/grabber_base | printed | 52.0 × 40.0 × 8.0 | PLA (PETG for arms) | 1 | 0.21 | 0.21 | printed in-house | | about 8.6 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P25 | grabber/grabber_jaw_left | printed | 57.6 × 24.4 × 8.0 | PLA (PETG for arms) | 1 | 0.06 | 0.06 | printed in-house | | about 2.3 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P26 | grabber/grabber_jaw_right | printed | 57.6 × 24.4 × 8.0 | PLA (PETG for arms) | 1 | 0.06 | 0.06 | printed in-house | | about 2.3 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P27 | grabber/grabber_crank | printed | 31.0 × 18.0 × 6.0 | PLA (PETG for arms) | 1 | 0.03 | 0.03 | printed in-house | | about 1.1 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P28 | grabber/grabber_slider | printed | 21.0 × 17.0 × 14.0 | PLA (PETG for arms) | 1 | 0.01 | 0.01 | printed in-house | | about 0.6 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P29 | grabber/grabber_link | printed | 28.0 × 6.0 × 3.0 | PLA (PETG for arms) | 2 | 0.01 | 0.01 | printed in-house | | about 0.2 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P30 | spinner/spinner_frame_a | printed | 68.0 × 48.0 × 3.0 | PLA (PETG for arms) | 1 | 0.09 | 0.09 | printed in-house | | about 3.7 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P31 | spinner/spinner_frame_b | printed | 68.0 × 48.0 × 3.0 | PLA (PETG for arms) | 1 | 0.09 | 0.09 | printed in-house | | about 3.7 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P32 | spinner/spinner_hub | printed | 24.0 × 24.0 × 18.0 | PLA (PETG for arms) | 1 | 0.07 | 0.07 | printed in-house | | about 2.8 g each; 0.2 mm, 4 walls, 30 %; flat; supports: none |
| P33 | spinner/spinner_guard_cage | printed | 83.6 × 41.3 × 26.0 | PLA | 1 | 0.07 | 0.07 | printed in-house | | about 2.9 g each; 0.2 mm, 3 walls, 20 %; ; supports: none |
| P34 | spinner/foam_paddle_template | printed | 22.0 × 16.0 × 8.0 | EVA / PU foam (cut, not printed) | 4 | 0.00 | 0.00 | printed in-house | | about 0.0 g each; 0.2 mm, 3 walls, 0 %; -; supports: - |

Alternatives: N20 1:100 drive motors (lighter, about $12 per pair, about 5.6 N push) for younger classes; 2S 2200 mAh for longer sessions.
