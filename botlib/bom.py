"""BOM (purchased + printed).  Canadian retail ESTIMATES (late 2026); no verified product links."""
from __future__ import annotations

import csv
from pathlib import Path

COLS = ["Part ID", "Component", "Description", "Dimensions (mm)", "Material", "Qty", "Unit cost (CAD)", "Total cost (CAD)",
        "Supplier", "Product link", "Manufacturing / purchasing notes"]
PURCHASED = [
    ("E01", "ESP32 DevKit V1", "3 UARTs (iBUS receiver on UART2), PWM, encoder counter", "28 x 54", "-", 1, 12.0, "electronics retailer", ""),
    ("E02", "FlySky FS-i6X transmitter + FS-iA6B receiver", "2.4 GHz, iBUS output, receiver failsafe configurable", "-", "-", 1, 75.0, "hobby retailer",
     "any iBUS / SBUS system works"),
    ("E03", "DRV8871 motor driver", "3.6 A, 6.5-45 V, current limit by resistor", "25 x 20", "-", 3, 7.0, "electronics retailer", ""),
    ("M01", "JGA25-370 6 V 280 rpm gear motor", "4 mm D-shaft, drive", "25 x 54", "-", 2, 14.0, "electronics retailer", ""),
    ("M02", "N20 1:298 gear motor with encoder", "front mechanism, 3 mm D-shaft", "12 x 10 x 34", "-", 1, 9.0, "electronics retailer", ""),
    ("E04", "2S 1300 mAh LiPo, hard case, XT30", "", "70 x 35 x 18", "LiPo", 1, 22.0, "hobby retailer", "charge in a LiPo bag, attended"),
    ("E05", "Buck converter 5 V 3 A", "ESP32 + receiver", "-", "-", 1, 5.0, "electronics retailer", ""),
    ("E06", "Latching E-stop 22 mm (NC, 2 pole)", "pole 1 cuts motor power; pole 2 sensed", "-", "-", 1, 9.0, "electronics retailer", ""),
    ("E07", "Rocker switch + 5 A blade fuse + XT30 pair", "", "-", "-", 1, 6.0, "electronics retailer", ""),
    ("E08", "Limit microswitches", "scoop down / grabber open homing", "-", "-", 2, 1.0, "electronics retailer", ""),
    ("E09", "Wire, JST connectors, heat-shrink", "", "-", "-", 1, 10.0, "electronics retailer", ""),
    ("H01", "6 mm hex shaft, 90 mm + 2 flanged hex-bore bearings", "front output", "-", "steel", 1, 12.0, "robotics supplier", ""),
    ("H02", "Ball caster 1/2 in", "rear support", "-", "steel", 1, 4.0, "robotics supplier", ""),
    ("H03", "GT2 20 T pulleys (5 mm) x 2 + 6 mm belt loop 120 mm + 5 mm axle + 2 x 625 bearings", "spinner module", "-", "-", 1, 14.0,
     "3D-printer supplier", ""),
    ("H04", "M3 / M4 hardware + heat-set inserts", "M4 thumbscrews for attachments", "-", "steel", 1, 15.0, "hardware", ""),
    ("H05", "EVA foam sheet 10 mm + foam pads", "spinner paddles, grabber jaw pads", "-", "EVA", 1, 6.0, "craft store", ""),
]


def write(rows_printed, out: Path, mass_g):
    out.mkdir(parents=True, exist_ok=True)
    g_pla = g_petg = g_tpu = 0.0
    pr = []
    for k, r in enumerate(rows_printed):
        q = int(r["qty"]); g = float(r["grams"]) * q
        mat = str(r["material"])
        if "TPU" in r["file"]:
            g_tpu += g; rate = 40
        elif mat.startswith("PETG"):
            g_petg += g; rate = 28
        else:
            g_pla += g; rate = 25
        c = g / 1000 * rate
        pr.append([f"P{k + 1:02d}", f"{r['group']}/{r['file']}", "printed", r["bbox_mm"], mat, q, f"{c / max(q, 1):.2f}", f"{c:.2f}", "printed in-house", "",
                   f"~{r['grams']} g each; {r['layer_mm']} mm, {r['walls']} walls, {r['infill_pct']} %; {r['orientation']}; supports: {r['supports']}"])
    tot_p = sum(q * u for (*_, q, u, _s, _n) in PURCHASED)
    tot_f = g_pla / 1000 * 25 + g_petg / 1000 * 28 + g_tpu / 1000 * 40
    with open(out / "bom_purchased.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS)
        for pid, comp, desc, dims, mat, q, u, sup, note in PURCHASED:
            w.writerow([pid, comp, desc, dims, mat, q, f"{u:.2f}", f"{q * u:.2f}", sup, "", note])
    with open(out / "bom_printed.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS); w.writerows(pr)
    md = ["# Bill of materials\n", "Canadian retail **estimates** (late 2026), not quotes. No product links (none verified).\n",
          f"| Group | Cost (CAD) |\n|---|---|\n| Purchased (incl. transmitter about $75) | {tot_p:.0f} |\n"
          f"| Filament (PETG {g_petg:.0f} g, PLA {g_pla:.0f} g, TPU {g_tpu:.0f} g) | {tot_f:.0f} |\n| **Total** | **{tot_p + tot_f:.0f}** |\n",
          f"Chassis mass estimate {mass_g:.0f} g (+ 40-80 g per attachment).\n", "## Purchased\n", "| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
    md += ["| " + " | ".join(str(x) for x in [pid, comp, desc, dims, mat, q, f"{u:.2f}", f"{q * u:.2f}", sup, "", note]) + " |"
           for pid, comp, desc, dims, mat, q, u, sup, note in PURCHASED]
    md += ["", "## Manufactured (printed): chassis + all four attachments\n", "| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
    md += ["| " + " | ".join(str(x) for x in r) + " |" for r in pr]
    md += ["", "Alternatives: N20 1:100 drive motors (lighter, about $12 per pair, about 5.6 N push) for younger classes; 2S 2200 mAh for longer sessions."]
    (out / "README.md").write_text("\n".join(md) + "\n")
    return dict(purchased=tot_p, filament=tot_f, total=tot_p + tot_f)
