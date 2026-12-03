# Electronics

![Wiring](wiring/wiring_power_distribution.png)
![Pins](wiring/pin_table.png)

| Function | Part |
|---|---|
| Controller | ESP32 DevKit V1 (spare UART for iBUS, PWM, encoder interrupt) |
| Radio | FlySky FS-i6X + FS-iA6B (iBUS), receiver failsafe set to disarm |
| Drivers | 3 x DRV8871 (3.6 A peak, current limit, thermal shutdown) |
| Motors | 2 x JGA25-370 6 V 280 rpm (drive), N20 1:298 + encoder (front) |
| Power | 2S 1300 mAh LiPo, 5 A fuse, rocker switch, 5 V 3 A buck for the logic |
| Safety | latching E-stop (NC, 2 pole): motor supply cut + GPIO23 sense |
| Sensors | front home microswitch, front encoder, battery divider |

Current estimates: cruise about 0.24 A, pushing (wheels slipping) about 1.1 A, both drive motors stalled about 5 A
briefly. The 5 A fuse covers that case.
