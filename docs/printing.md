# Printing specifications

| Part | Material | Layer | Walls | Infill | Orientation | Supports |
|---|---|---|---|---|---|---|
| Chassis tub | PETG | 0.24 | 4 | 25 % | floor down | none |
| Top cover | PLA (any colour) | 0.2 | 3 | 15 % | top face down | none |
| Side / nose / rear panels | PLA or TPU 95A (bumper) | 0.2 | 3 | 20 % | flat | none |
| Motor clamps, gear guard, skid | PETG | 0.2 | 4 | 50 % | base down | none |
| 30 T gears | PETG or nylon (or buy module-1 gears) | 0.12 | - | 100 % | flat | none |
| Wheel hubs / tyres | PETG / TPU 95A | 0.2 | 4 | 40 % | flat | none |
| Attachments | PLA (arms, crank, links in PETG) | 0.2 | 4 | 30 % | flat | none |
| Spinner paddles | **EVA foam, cut with scissors** (STL = template) | - | - | - | - | - |

Every part fits a 250 mm cube (largest: tub 210 mm). Per-part grams are in `data/printed_parts.csv`. In total: about
280 g for the chassis and about 60 g per attachment.

Tolerances (`TOL` in `botlib/cadparts.py`):
* hex bores 6.25 mm for the 6 mm AF shaft;
* bearing seats +0.1 mm;
* pin holes +0.15 mm;
* D-shaft bores +0.1 mm with an M3 set screw.

Print one gear and one hex bore first to check the fits.
