"""Generate every deliverable for the pentagon robot."""
from __future__ import annotations

import csv
import io
import json
import math
from pathlib import Path

import cadquery as cq
import imageio.v2 as imageio
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import analysis as AN
from . import drawings, export, render
from .cadparts import PRINT
from .geometry import CQ, Part, cq_of, mesh_of
from .robot import Robot
from .style import AXIS, CRIT, SERIES, TEXT, TEXT2, style

ROOT = Path(__file__).resolve().parents[1]
CHASSIS = [("chassis_tub", "tub", {}, "tub", 1), ("top_cover", "cover", {}, "cover", 1), ("side_panel_left", "side_panel", dict(side=1), "panel", 1),
           ("side_panel_right", "side_panel", dict(side=-1), "panel", 1), ("nose_panel_left", "nose_panel", dict(side=1), "panel", 1),
           ("nose_panel_right", "nose_panel", dict(side=-1), "panel", 1), ("rear_bumper", "rear_bumper", {}, "panel", 1),
           ("drive_motor_mount_left", "motor_mount", dict(side=1), "mount", 1), ("drive_motor_mount_right", "motor_mount", dict(side=-1), "mount", 1),
           ("front_motor_mount", "front_motor_mount", {}, "mount", 1), ("gear_30T_motor", "spur_gear", {}, "gear", 1),
           ("gear_30T_hex", "spur_gear", dict(hexbore=True), "gear", 1), ("gear_guard", "gear_guard", {}, "mount", 1), ("wheel_hub", "wheel", {}, "wheel", 2),
           ("tyre_TPU", "tyre", {}, "wheel", 2), ("electronics_tray", "electronics_tray", {}, "tray", 1), ("battery_strap_bar", "battery_strap_bar", {}, "tray", 1),
           ("front_skid", "skid", {}, "mount", 1), ("attachment_adapter_plate", "adapter_plate", {}, "attach", 4)]
MECHS = {
    "scoop": [("scoop_arm", "scoop_arm", {}, 2), ("scoop_tray", "scoop_tray", {}, 1)],
    "wedge": [("wedge_body", "wedge_body", {}, 1), ("wedge_flap", "wedge_flap", {}, 1)],
    "grabber": [("grabber_base", "grabber_base", {}, 1), ("grabber_jaw_left", "grabber_jaw", dict(side=1), 1),
                ("grabber_jaw_right", "grabber_jaw", dict(side=-1), 1), ("grabber_crank", "grabber_crank", {}, 1), ("grabber_slider", "grabber_slider", {}, 1),
                ("grabber_link", "grabber_link", dict(L=20.0), 2)],
    "spinner": [("spinner_frame_a", "spinner_frame", dict(y0=12.0), 1), ("spinner_frame_b", "spinner_frame", dict(y0=-27.0), 1),
                ("spinner_hub", "spinner_hub", {}, 1), ("spinner_guard_cage", "spinner_guard", {}, 1), ("foam_paddle_template", "foam_paddle", {}, 4)],
}
FILL = dict(tub=0.4, cover=0.3, panel=0.35, mount=0.55, gear=1.0, wheel=0.6, tray=0.35, attach=0.45, foam=0.0)


def _dir(*p):
    d = ROOT.joinpath(*p)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _export(name, b, kw, prof, qty, stl, step, rows, group):
    spec = CQ(b, **kw)
    m = mesh_of(spec).copy()
    m.apply_translation([-m.bounds.mean(0)[0], -m.bounds.mean(0)[1], -m.bounds[0][2]])
    m.export(stl / f"{name}.stl")
    cq.exporters.export(cq.Workplane().add(cq_of(spec)), str(step / f"{name}.step"))
    ext = np.sort(m.extents)[::-1]
    ps = PRINT.get(prof, {})
    g = 0.0 if prof == "foam" else abs(m.volume) * (1.21e-3 if "TPU" in name else 1.24e-3) * FILL.get(prof, 0.45)
    rows.append(dict(group=group, file=name, profile=prof, qty=qty, bbox_mm=" x ".join(f"{x:.1f}" for x in ext), watertight=bool(m.is_watertight),
                     fits_250=bool(ext.max() <= 250), fits_245=bool(ext.max() <= 245), grams=round(g, 1), material=ps.get("material", "PLA"),
                     layer_mm=ps.get("layer_mm", 0.2), walls=ps.get("walls", 3), infill_pct=ps.get("infill_pct", 20), orientation=ps.get("orientation", ""),
                     supports=ps.get("supports", "none")))


def export_parts(log):
    rows = []
    stl, step = _dir("cad", "chassis", "stl"), _dir("cad", "chassis", "step")
    for name, b, kw, prof, qty in CHASSIS:
        _export(name, b, kw, prof, qty, stl, step, rows, "chassis")
    for mech, items in MECHS.items():
        stl, step = _dir("cad", "attachments", mech, "stl"), _dir("cad", "attachments", mech, "step")
        for name, b, kw, qty in items:
            _export(name, b, kw, "foam" if b == "foam_paddle" else ("guard" if "guard" in b else "attach"), qty, stl, step, rows, mech)
    log(f"  {len(rows)} part files")
    return rows


def chassis_mass(rows):
    printed = sum(r["grams"] * r["qty"] for r in rows if r["group"] == "chassis")
    items = [("printed chassis parts", printed), ("2 x drive motors JGA25-370", 190.0), ("front motor N20 + gears / shaft / bearings", 40.0),
             ("2S 1300 mAh LiPo", 75.0), ("ESP32, 3 x DRV8871, receiver, buck, wiring", 70.0), ("E-stop, switch, caster, hardware", 80.0)]
    return items, sum(v for _, v in items)


# ------------------------------------------------------------------ charts
def _save(fig, path):
    fig.tight_layout()
    fig.savefig(path, facecolor="white")
    plt.close(fig)


def chart_motors(path, rows):
    keys = [r["motor"] for r in rows]
    mets = [("top speed (m/s)", "v_top"), ("pushing force (N)", "push_N"), ("launch accel (m/s^2)", "a0"), ("cruise current (A)", "I_cruise"),
            ("pushing current (A)", "I_push"), ("cost, pair (CAD)", "cost")]
    fig, axes = plt.subplots(1, 6, figsize=(19, 3.8), dpi=120, sharey=True)
    y = np.arange(len(rows))[::-1]
    for ax, (lab, k) in zip(axes, mets):
        v = [r[k] for r in rows]
        ax.barh(y, v, color=[SERIES[1] if "6 V 280" in kk else SERIES[0] for kk in keys], height=0.6)
        for yi, vi in zip(y, v):
            ax.text(vi * 1.02, yi, f"{vi:.2f}" if vi < 10 else f"{vi:.0f}", va="center", fontsize=7.5)
        ax.set_xlim(0, max(v) * 1.35); style(ax, lab); ax.grid(axis="y", visible=False)
    axes[0].set_yticks(y); axes[0].set_yticklabels(keys, fontsize=8)
    fig.suptitle("Drive motor configurations (selected highlighted).  Pushing force is traction-limited at mu 0.8 for the JGA25 options. Estimates",
                 x=0.01, ha="left", fontsize=10, weight="bold")
    _save(fig, path)


def chart_wheels(path, rows):
    d = [r["d_mm"] for r in rows]
    fig, ax = plt.subplots(figsize=(7.4, 4.2), dpi=140)
    ax.plot(d, [r["v_top"] for r in rows], color=SERIES[0], lw=2, label="top speed (m/s)")
    ax2 = ax.twinx()
    ax2.plot(d, [r["stall_force"] for r in rows], color=SERIES[1], lw=2, ls="--", label="motor stall force (N, right)")
    ax2.plot(d, [r["push_N"] for r in rows], color=SERIES[2], lw=2, label="usable pushing force (traction limit, right)")
    ax.axvline(64, color=AXIS, ls=":"); ax.text(65, 0.3, "selected 64 mm", fontsize=7.5, color=TEXT2)
    ax.set_xlabel("wheel diameter (mm)"); ax.set_ylabel("speed (m/s)"); ax2.set_ylabel("force (N)")
    style(ax, "Wheel diameter: speed vs force (JGA25-370 6 V, 2S, PWM capped 85 %)", "Estimate")
    ax.legend(frameon=False, fontsize=7.5, loc="upper left"); ax2.legend(frameon=False, fontsize=7.5, loc="lower right")
    _save(fig, path)


def chart_runtime(path, rt):
    profs = list(rt)
    bats = [b for b in rt[profs[0]] if b != "I_avg_A"]
    fig, ax = plt.subplots(figsize=(8.5, 4.2), dpi=140)
    x = np.arange(len(profs)); w = 0.25
    for k, b in enumerate(bats):
        v = [rt[p][b] for p in profs]
        ax.bar(x + (k - 1) * w, v, w, color=SERIES[k], label=b)
        for xi, vi in zip(x + (k - 1) * w, v):
            ax.text(xi, vi + 5, f"{vi:.0f}", ha="center", fontsize=7)
    ax.set_xticks(x); ax.set_xticklabels([f"{p}\n({rt[p]['I_avg_A']} A avg)" for p in profs], fontsize=8)
    ax.set_ylabel("runtime (min, 80 % usable)")
    style(ax, "Estimated battery runtime by usage profile", "Duty cycles assumed; motor currents from the DC-motor model")
    ax.legend(frameon=False, fontsize=8)
    _save(fig, path)


def chart_mass(path, items):
    fig, ax = plt.subplots(figsize=(7.6, 3.8), dpi=140)
    y = np.arange(len(items))[::-1]
    ax.barh(y, [v for _, v in items], color=SERIES[0], height=0.6)
    for yi, (_, v) in zip(y, items):
        ax.text(v + 4, yi, f"{v:.0f} g", va="center", fontsize=8)
    ax.set_yticks(y); ax.set_yticklabels([k for k, _ in items], fontsize=8); ax.set_xlabel("mass (g)")
    style(ax, f"Chassis mass estimate: {sum(v for _, v in items):.0f} g without attachment", "Printed parts from CAD volume x infill")
    ax.grid(axis="y", visible=False)
    _save(fig, path)


def dimension_drawing(path):
    from .cadparts import PENT, AXLE_X, WHEEL_D, HEX, Z_FLOOR, H_TUB
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.2), dpi=110)
    P = np.array(PENT + [PENT[0]])
    ax = axs[0]
    ax.plot(P[:, 0], P[:, 1], color=TEXT, lw=2)
    for sy in (-1, 1):
        ax.add_patch(plt.Rectangle((AXLE_X - WHEEL_D / 2, sy * 63.5 if sy > 0 else -83.5), WHEEL_D, 20, color="#333333"))
    ax.plot([HEX["x"]] * 2, [-45, 45], color=SERIES[1], lw=3)
    ax.annotate("", (-100, -105), (95, -105), arrowprops=dict(arrowstyle="<->")); ax.text(-2, -113, "195", ha="center")
    ax.annotate("", (-118, -85), (-118, 85), arrowprops=dict(arrowstyle="<->")); ax.text(-130, 0, "170", rotation=90, va="center")
    ax.annotate("", (95, 52), (95 + 0.1, -52), arrowprops=dict(arrowstyle="-")); ax.text(100, 47, "flat front 80", fontsize=8)
    ax.text(AXLE_X, 0, f"axle x = {AXLE_X:.0f}\nwheels 64 x 20", ha="center", fontsize=8)
    ax.text(HEX["x"] + 3, 30, "hex output\n6 mm AF", fontsize=8, color=SERIES[1])
    ax.set_aspect("equal"); style(ax, "Plan: house-pentagon footprint (mm)")
    ax = axs[1]
    ax.add_patch(plt.Rectangle((-100, Z_FLOOR), 195, H_TUB, fill=False, lw=2))
    ax.add_patch(plt.Circle((AXLE_X, WHEEL_D / 2), WHEEL_D / 2, color="#333333"))
    ax.add_patch(plt.Circle((HEX["x"], HEX["z"]), 16, fill=False, color=SERIES[1]))
    ax.plot([-120, 230], [0, 0], color=AXIS)
    ax.text(-95, Z_FLOOR + H_TUB + 6, f"height {Z_FLOOR + H_TUB + 3:.0f} incl. cover; ground clearance {Z_FLOOR:.0f}", fontsize=8)
    ax.set_aspect("equal"); style(ax, "Side elevation (mm)")
    fig.tight_layout(); fig.savefig(path, facecolor="white"); plt.close(fig)


# ------------------------------------------------------------------ animation
def animation(log):
    frames = []
    seqs = [("scoop", np.r_[np.linspace(0, 1, 8), np.linspace(1, 0, 8)]), ("wedge", np.r_[np.linspace(0, 1, 6), np.linspace(1, 0, 6)]),
            ("grabber", np.r_[np.linspace(0, 1, 8), np.linspace(1, 0, 8)]), ("spinner", np.linspace(0, 1, 12, endpoint=False))]
    bnd = np.concatenate([render.collect(Robot(c, u), 0.0)[0] for c, u in (("scoop", 1.0), ("spinner", 0.0), ("grabber", 0.0), ("wedge", 0.0))])
    for cfg, us in seqs:
        for u in us:
            fig = plt.figure(figsize=(6.4, 5.0), dpi=85)
            ax = fig.add_subplot(111, projection="3d")
            polys, cols = render.collect(Robot(cfg, u), 0.0)
            render.draw(ax, polys, cols, bnd)
            ax.set_box_aspect(tuple(ax.get_box_aspect()), zoom=1.3)
            ax.view_init(25, -35)
            fig.text(0.02, 0.96, f"Interchangeable front mechanism: {cfg}", fontsize=10, weight="bold", va="top")
            fig.subplots_adjust(0, 0, 1, 1)
            buf = io.BytesIO(); fig.savefig(buf, format="png", facecolor="white"); plt.close(fig); buf.seek(0)
            frames.append(imageio.imread(buf))
    imageio.mimsave(_dir("animations") / "front_mechanisms.gif", frames, duration=0.12, loop=0)
    log("  animation")


class _Sheet:
    def __init__(self, title, items):
        self.title = title
        self.parts = [Part(n, f"P{k + 1:02d}", "pla", s, np.eye(4), desc=n.replace("_", " ")) for k, (n, s) in enumerate(items)]


def build_all(log=print):
    dd = _dir("data")
    rows = export_parts(log)
    with open(dd / "printed_parts.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    items, mass_g = chassis_mass(rows)
    m_kg = (mass_g + 60.0) / 1000                    # + typical attachment
    perf = AN.performance(AN.Robot(mass=m_kg))
    mc = AN.motor_comparison(m_kg)
    ws = AN.wheel_sweep(m_kg)
    rt = AN.runtime(m_kg)
    mech = AN.mechanisms()
    (dd / "analysis.json").write_text(json.dumps(dict(mass_g=round(mass_g), mass_with_attachment_kg=round(m_kg, 3), performance=perf, motors=mc,
                                                      runtime_min=rt, mechanisms=mech, mass_items=items), indent=1, default=float))
    ch = _dir("charts")
    chart_motors(ch / "motor_configuration_comparison.png", mc)
    chart_wheels(ch / "wheel_diameter_comparison.png", ws)
    chart_runtime(ch / "battery_runtime.png", rt)
    chart_mass(ch / "chassis_mass.png", items)
    dimension_drawing(_dir("drawings") / "chassis_dimensions.png")
    drawings.pla_sheet(_Sheet("Chassis printed parts", [(n, CQ(b, **kw)) for n, b, kw, _, _ in CHASSIS]), _dir("drawings") / "chassis_parts_dimensions.png")
    drawings.pla_sheet(_Sheet("Front mechanism parts", [(n, CQ(b, **kw)) for items_ in MECHS.values() for n, b, kw, _ in items_]),
                       _dir("drawings") / "attachment_parts_dimensions.png")
    from . import bom
    cost = bom.write(rows, _dir("bom"), mass_g)
    (dd / "cost.json").write_text(json.dumps(cost, indent=1))
    rd, ad, ed, sd = _dir("renders"), _dir("cad", "assemblies"), _dir("cad", "exploded"), _dir("cad", "step", "assemblies")
    for cfg, u in (("scoop", 0.5), ("wedge", 0.5), ("grabber", 0.3), ("spinner", 0.1)):
        r = Robot(cfg, u)
        export.combined(r, 0.0).export(ad / f"robot_{cfg}.stl")
        render.render(r, rd / f"robot_{cfg}.png", 0.0, (25, -35), size=(7, 6), title=f"Pentagon robot with the {cfg} attachment")
        export.combined(r, 0.0, explode=1.0).export(ed / f"robot_{cfg}_exploded.stl")
    r = Robot("scoop", 0.0)
    render.render(r, rd / "exploded.png", 0.0, (28, -40), size=(9, 7), explode=1.0, title="Exploded assembly (scoop)")
    render.render(r, rd / "internals_cover_hidden.png", 0.0, (55, -50), size=(9, 7), title="Internals (cover and panels hidden)", hide={"cover", "panel"})
    export.export_step(r, sd)
    rv = Robot("scoop", 0.0); rv.pose_fn = lambda s: s
    export.viewer(rv, ad / "robot_scoop_viewer.html", frames=(0.0, 0.5, 1.0))
    animation(log)
    return rows, perf, cost, mass_g
