"""Interference check of every attachment configuration over its motion range:  python tools/validate.py"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from botlib.robot import Robot   # noqa: E402

INTENDED = [("hex_shaft", "gear_hex"), ("hex_shaft", "bearing"), ("hex_shaft", "scoop_arm"), ("hex_shaft", "wedge_flap"), ("hex_shaft", "grabber_crank"),
            ("hex_shaft", "pulley_hex"), ("axle", "pulley_axle"), ("axle", "spin_hub"), ("motor_left", "wheel"), ("motor_right", "wheel"),
            ("front_motor", "gear_motor"), ("bearing", "tub"), ("caster", "tub"), ("gear_motor", "gear_hex"), ("yoke_pin", "grabber_crank"),
            ("yoke_pin", "grabber_slider")]   # shaft fits, gear mesh (simplified teeth), pins
CASES = [(c, u) for c in ("scoop", "wedge", "grabber") for u in (0.0, 0.5, 1.0)] + [("spinner", u) for u in (0.0, 0.3, 0.6)]

if __name__ == "__main__":
    out = {}
    for cfg, u in CASES:
        r = Robot(cfg, u)
        items = [(p.name, p.mesh) for p in r.parts]
        B = np.array([m.bounds for _, m in items]); hits, n = [], 0
        for i in range(len(items)):
            lo, hi = B[i]
            for j in np.where(np.all(B[i + 1:, 0] < hi - 0.05, axis=1) & np.all(B[i + 1:, 1] > lo + 0.05, axis=1))[0] + i + 1:
                a, b = items[i][0], items[j][0]
                if any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in INTENDED):
                    continue
                n += 1
                x = trimesh.boolean.intersection([items[i][1], items[j][1]], engine="manifold")
                v = abs(x.volume) if len(x.faces) else 0.0
                if v > 1.0:
                    hits.append(dict(a=a, b=b, mm3=round(float(v), 1)))
        out[f"{cfg}_{u:.1f}"] = dict(parts=len(items), pairs_checked=n, interferences=hits)
        print(cfg, u, n, len(hits), hits[:3], flush=True)
    (ROOT / "data" / "interference.json").write_text(json.dumps(out, indent=1))
