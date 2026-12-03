"""Robot assembly with interchangeable front mechanisms.  config: 'scoop' | 'wedge' | 'grabber' | 'spinner'.
pose u in [0, 1]: scoop lift 0..70 deg, wedge flap 0..30 deg, grabber open..closed, spinner wheel angle 0..360 deg."""
from __future__ import annotations

import math

import numpy as np

from . import cadparts as C
from .geometry import CQ, Cyl, Part, T_align_x, T_rot, T_translate

ZC = C.WHEEL_D / 2


def Ry(d):
    return T_rot("y", d)


def Rz(d):
    return T_rot("z", d)


def rod(p1, p2, d):
    p1, p2 = np.asarray(p1, float), np.asarray(p2, float)
    T = T_align_x(p1, p2)
    T[:3, 0] *= max(np.linalg.norm(p2 - p1), 1e-3)
    return Cyl(d, 1.0, 10), T


# ---- grabber kinematics (Scotch yoke + toggle links), solved numerically
GR = dict(pivot_x=140.0, pivot_y=14.0, z=12.0, crank=18.0, link=None, g0=28.0, g1=10.0)   # u=0 open (slider forward)


def _nub(psi, side):
    a = math.radians(side * psi)
    lx, ly = 0.0, side * -8.0
    return np.array([GR["pivot_x"] + lx * math.cos(a) - ly * math.sin(a), side * GR["pivot_y"] + lx * math.sin(a) + ly * math.cos(a)])


def grabber_state(u):
    """u 0 = open .. 1 = closed.  Returns crank angle (deg from straight down), slider pin x, jaw angle psi (deg)."""
    g = GR["g0"] + (GR["g1"] - GR["g0"]) * u
    pin_x = C.HEX["x"] + GR["crank"] * math.sin(math.radians(g))
    sx = pin_x + 10.0                                   # slider front pin is 10 mm ahead of the yoke slot
    if GR["link"] is None:                              # link length set so that u = 0 gives the jaw fully open (35 deg)
        GR["link"] = float(np.linalg.norm(_nub(35.0, 1) - np.array([C.HEX["x"] + GR["crank"] * math.sin(math.radians(GR["g0"])) + 10.0, 0.0])))
    lo, hi = -30.0, 60.0
    f = lambda psi: np.linalg.norm(_nub(psi, 1) - np.array([sx, 0.0])) - GR["link"]
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(lo) * f(mid) > 0 else (lo, mid)
    return g, sx, (lo + hi) / 2


class Robot:
    def __init__(self, config="scoop", u=0.0):
        self.config = config
        self.title = f"Pentagon robot, {config} attachment"
        self.slug = config
        self.id = 0
        self.pose_fn = None
        self.parts = self._build(u)
        self._assign()

    def _build(self, u):
        P = []
        add = P.append

        def cq(name, b, kind, T, desc, cat, grp, step, **kw):
            add(Part(name, "", kind, CQ(b, **kw), T, desc=desc, category=cat, group=grp, step=step))

        I = np.eye(4)
        cq("tub", "tub", "pla", I, "Chassis tub (pentagon)", "chassis", "chassis", 1)
        cq("cover", "cover", "cover", I, "Removable top cover", "cover", "chassis", 9)
        for s, lab in ((1, "left"), (-1, "right")):
            cq(f"side_panel_{lab}", "side_panel", "panel", I, "Replaceable side panel", "panel", "chassis", 8, side=s)
            cq(f"nose_panel_{lab}", "nose_panel", "panel", I, "Replaceable nose panel", "panel", "chassis", 8, side=s)
        cq("rear_bumper", "rear_bumper", "panel", I, "Rear bumper panel", "panel", "chassis", 8)
        cq("skid", "skid", "pla", I, "Front skid (PETG / PTFE tape)", "chassis", "chassis", 2)
        add(Part("caster", "", "hardware", CQ("ball_caster"), T_translate(-85.0, 0, 0), desc="Ball caster 1/2 in", category="drive", group="chassis", step=2))
        # drive
        y_face = C.WELL_WALL_Y - 1.5
        for s, lab in ((1, "left"), (-1, "right")):
            mir = (lambda b, **kw: CQ("mirrored", src=b, **kw)) if s < 0 else (lambda b, **kw: CQ(b, **kw))
            add(Part(f"motor_mount_{lab}", "", "pla", CQ("motor_mount", side=s), I, desc="Drive motor clamp", category="drive", group="chassis", step=3))
            Tm = T_translate(C.AXLE_X, s * y_face, ZC) @ (Rz(180) if s > 0 else I)
            add(Part(f"motor_{lab}", "", "commercial", CQ("jga25"), Tm, desc="JGA25-370 6 V 280 rpm gear motor", category="drive", group="chassis", step=3))
            Tw = T_translate(C.AXLE_X, s * (C.WELL_WALL_Y + 2.0), ZC)
            add(Part(f"wheel_{lab}", "", "pla", mir("wheel"), Tw, desc="Wheel hub 64 mm", category="wheel", group="chassis", step=4))
            add(Part(f"tyre_{lab}", "", "tyre", mir("tyre"), Tw, desc="TPU tyre", category="wheel", group="chassis", step=4))
        # front drive
        fm = C.FRONT_MOTOR
        add(Part("front_motor_mount", "", "pla", CQ("front_motor_mount"), I, desc="Front motor clamp", category="front", group="chassis", step=5))
        add(Part("front_motor", "", "commercial", CQ("n20"), T_translate(fm["x"], 16.5, fm["z"]) @ Rz(180), desc="N20 1:298 gear motor + encoder",
                 category="front", group="chassis", step=5))
        rot = 360.0 * u if self.config == "spinner" else 0.0
        add(Part("gear_motor", "", "gear", CQ("spur_gear"), T_translate(fm["x"], 19.0, fm["z"]) @ Ry(-rot), desc="30 T gear (motor)", category="front",
                 group="chassis", step=5))
        add(Part("gear_hex", "", "gear", CQ("spur_gear", hexbore=True), T_translate(C.HEX["x"], 19.0, C.HEX["z"]) @ Ry(rot + 6.0), desc="30 T gear (hex shaft)",
                 category="front", group="chassis", step=5))
        add(Part("hex_shaft", "", "hardware", CQ("hex_shaft"), T_translate(C.HEX["x"], 0, C.HEX["z"]), desc="6 mm hex output shaft 90 mm",
                 category="front", group="chassis", step=5))
        for s in (1, -1):
            add(Part(f"bearing_{'l' if s > 0 else 'r'}", "", "hardware", CQ("bearing625"), T_translate(C.HEX["x"], s * C.EARS_Y - 2.5, C.HEX["z"]),
                     desc="Flanged hex-bore bearing (OD 16)", category="front", group="chassis", step=5))
        cq("gear_guard", "gear_guard", "pla", I, "Gear guard", "front", "chassis", 6)
        # electronics + battery
        Tt = T_translate(25.0, 0, C.Z_FLOOR + 3.0 + 6.0)
        cq("tray", "electronics_tray", "pla", Tt, "Electronics tray", "electronics", "chassis", 7)
        for nm, (x, y), L, W, d in (("esp32", (25, 25), 55, 28, "ESP32 DevKit"), ("drv_l", (3, -20), 20, 25, "DRV8871 driver (left)"),
                                    ("drv_r", (25, -20), 20, 25, "DRV8871 driver (right)"), ("drv_f", (47, -20), 20, 25, "DRV8871 driver (front)"),
                                    ("receiver", (25, -45), 40, 22, "FlySky FS-iA6B receiver (iBUS)")):
            add(Part(nm, "", "electronics", CQ("board", L=float(L), W=float(W)), Tt @ T_translate(x - 25, y, 2.5 + 5.0 + 0.8), desc=d,
                     category="electronics", group="chassis", step=7))
        add(Part("battery", "", "commercial", CQ("lipo2s"), T_translate(-79.5, 0, C.Z_FLOOR + 3 + 9.0) @ Rz(90), desc="2S 1300 mAh LiPo (hard case)",
                 category="battery", group="chassis", step=7))
        cq("strap_bar", "battery_strap_bar", "pla", T_translate(-79.5, 0, C.Z_FLOOR + 3 + 18 + 2.0), "Battery strap bar", "battery", "chassis", 7)
        zt = C.Z_FLOOR + C.H_TUB + 3.0
        add(Part("estop", "", "commercial", CQ("estop22"), T_translate(-70, 45, zt), desc="22 mm latching E-stop", category="cover", group="chassis",
                 step=9, color=(0.85, 0.1, 0.1)))
        add(Part("switch", "", "commercial", CQ("rocker"), T_translate(-70, -45, zt), desc="Power switch", category="cover", group="chassis", step=9))
        # ---- front mechanism
        cq("adapter", "adapter_plate", "attach", I, "Attachment adapter plate", "attach", "attach", 10)
        H = T_translate(C.HEX["x"], 0, C.HEX["z"])
        if self.config == "scoop":
            a = 70.0 * u
            phi = -61.0 - a
            for s, lab in ((1, "left"), (-1, "right")):
                cq(f"scoop_arm_{lab}", "scoop_arm", "attach", T_translate(C.HEX["x"], s * 41.5, C.HEX["z"]) @ Ry(phi), "Scoop arm", "attach", "attach", 11, side=1)
            cq("scoop_tray", "scoop_tray", "attach", H @ Ry(phi) @ T_translate(0, 0, -72.0) @ Ry(61.0) @ T_translate(-8.0, 0, -8.0), "Scoop tray",
               "attach", "attach", 11)
        elif self.config == "wedge":
            cq("wedge_body", "wedge_body", "attach", T_translate(100.0, 0, 1.0), "Pushing wedge", "attach", "attach", 11)
            cq("wedge_flap", "wedge_flap", "attach", H @ Ry(-30.0 * u), "Wedge flap (hex driven)", "attach", "attach", 11)
        elif self.config == "grabber":
            g, sx, psi = grabber_state(u)
            cq("grabber_base", "grabber_base", "attach", T_translate(100.0, 0, GR["z"]), "Grabber base", "attach", "attach", 11)
            cq("grabber_crank", "grabber_crank", "attach", H @ Ry(180.0 - g), "Grabber crank (Scotch yoke)", "attach", "attach", 11)
            cq("grabber_slider", "grabber_slider", "attach", T_translate(sx - 5.0, 0, GR["z"] + 4.0), "Grabber slider", "attach", "attach", 11)
            pin = (H @ Ry(180.0 - g) @ np.array([0, 0, GR["crank"], 1.0]))[:3]
            spec, T = rod(pin + np.array([0, -3.0, 0]), pin + np.array([0, 11.5, 0]), 3.0)
            add(Part("yoke_pin", "", "hardware", spec, T, desc="Crank pin M3 (in the yoke slot)", category="attach", group="attach", step=11))
            for s, lab in ((1, "left"), (-1, "right")):
                cq(f"jaw_{lab}", "grabber_jaw", "attach", T_translate(GR["pivot_x"], s * GR["pivot_y"], GR["z"] + 8.0) @ Rz(s * psi), "Grabber jaw",
                   "attach", "attach", 11, side=s)
                n = _nub(psi, s)
                d = n - np.array([sx, 0.0])
                ang = math.degrees(math.atan2(d[1], d[0]))
                cq(f"link_{lab}", "grabber_link", "attach", T_translate(sx, 0, GR["z"] + 12.0 + 1.5 + (3.2 if s < 0 else 0.0)) @ Rz(ang), "Grabber link",
                   "attach", "attach", 11, L=round(GR["link"], 2))
        elif self.config == "spinner":
            for y0, lab in ((12.0, "a"), (-27.0, "b")):
                cq(f"spin_frame_{lab}", "spinner_frame", "attach", I, "Spinner frame plate", "attach", "attach", 11, y0=y0)
            cq("spin_guard", "spinner_guard", "guard", I, "Spinner cage", "attach", "attach", 12)
            A = T_translate(C.SPIN_AXLE_X, 0, C.HEX["z"])
            add(Part("axle", "", "hardware", CQ("axle5", L=42.0), A @ T_translate(0, -6.0, 0), desc="5 mm axle", category="attach", group="attach", step=11))
            for nm, T in (("pulley_hex", H), ("pulley_axle", A)):
                add(Part(nm, "", "hardware", CQ("gt2_pulley20", bore=5.0), T @ T_translate(0, -18.0, 0) @ Ry(-rot), desc="GT2 20 T pulley",
                         category="attach", group="attach", step=11))
            for k, sz in enumerate((1, -1)):
                add(Part(f"belt{k}", "", "belt", CQ("belt_run", L=C.SPIN_AXLE_X - C.HEX["x"] - 4.0),
                         T_translate((C.SPIN_AXLE_X + C.HEX["x"]) / 2, -18.0, C.HEX["z"] + sz * 7.1), desc="GT2 belt (1:1)", category="attach",
                         group="attach", step=11))
            cq("spin_hub", "spinner_hub", "attach", A @ Ry(-rot), "Foam-wheel hub", "attach", "attach", 11)
            for k in range(4):
                add(Part(f"foam{k}", "", "foam", CQ("foam_paddle"), A @ Ry(-rot - 90.0 * k), desc="EVA foam paddle", category="attach", group="attach", step=12))
        for p in P:
            p.explode = self._explode(p)
        return P

    def _explode(self, p):
        c = p.mesh.center_mass
        sy = 1.0 if c[1] >= 0 else -1.0
        e = {"cover": (0, 0, 90), "panel": (0, 0, 0), "electronics": (0, 0, 50), "battery": (0, 0, 60), "wheel": (0, sy * 50, 0),
             "drive": (0, sy * 25, 0), "attach": (70, 0, 0), "front": (25, 0, 15)}.get(p.category, (0, 0, 0))
        if p.category == "panel":
            e = (40 * np.sign(c[0]) if abs(c[0]) > 90 else 0, sy * 40 if abs(c[1]) > 50 else 0, 0)
        return e

    def _assign(self):
        pre = {"pla": "P", "cover": "P", "panel": "P", "attach": "P", "guard": "P", "gear": "P", "commercial": "C", "electronics": "E",
               "hardware": "H", "tyre": "T", "foam": "F", "belt": "B"}
        seen, n = {}, {}
        for p in self.parts:
            k = (pre[p.kind], p.spec)
            if k not in seen:
                n[k[0]] = n.get(k[0], 0) + 1
                seen[k] = f"{k[0]}{n[k[0]]:02d}"
            p.pid = seen[k]

    def parts_at(self, s):
        if self.pose_fn is None:
            return [(p, np.eye(4)) for p in self.parts]
        new = {p.name: p for p in self._build(self.pose_fn(s))}
        out = []
        for p in self.parts:
            q = new.get(p.name)
            out.append((p, q.T @ np.linalg.inv(p.T)) if q is not None and q.spec == p.spec else (q or p, np.eye(4)))
        return out
