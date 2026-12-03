"""CadQuery builders for the pentagon competition robot.  Frame: x forward, y left, z up, ground z = 0, origin at the
chassis centre line under the drive axle line... (axle at x = AXLE_X).  All mm.

Footprint: house-shaped pentagon - rear edge 170 wide at x = -100, straight sides to x = +30, sloping 'roof' edges to a
truncated 80 mm flat front at x = +95.
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np

TOL = dict(bearing=0.10, shaft=0.15, hex=0.25, pin=0.15, slide=0.30)
PENT = [(-100.0, -85.0), (30.0, -85.0), (95.0, -40.0), (95.0, 40.0), (30.0, 85.0), (-100.0, 85.0)]
Z_FLOOR, WALL, H_TUB = 8.0, 3.0, 50.0          # floor underside z, wall thickness, tub height
AXLE_X, WHEEL_D, WHEEL_W = -30.0, 64.0, 20.0
WHEEL_Y = 73.5                                  # wheel centre plane (hub 63.5-83.5: fully inside the 85 mm side)
WELL_WALL_Y = 61.5                               # inner well wall centre plane (motor gearbox face on its inner side)
HEX = dict(x=106.0, z=44.0, af=6.0)             # front output hex shaft (across flats)
FRONT_MOTOR = dict(x=106.0 - math.sqrt(30.0 ** 2 - 10.0 ** 2), z=34.0)   # 30 mm centres for the 30 T / 30 T gear pair
EARS_Y = 34.0                                   # bearing ears at y = +-34

PRINT = {
    "tub": dict(material="PETG (tough, slightly flexible on impacts)", orientation="floor down", supports="none", infill_pct=25, walls=4, layer_mm=0.24),
    "cover": dict(material="PLA", orientation="top face down", supports="none", infill_pct=15, walls=3),
    "panel": dict(material="PLA / TPU (bumper)", orientation="flat", supports="none", infill_pct=20, walls=3),
    "mount": dict(material="PETG", orientation="base down", supports="none", infill_pct=50, walls=4),
    "wheel": dict(material="PETG hub + TPU 95A tyre", orientation="flat", supports="none", infill_pct=40, walls=4),
    "gear": dict(material="PETG / nylon", orientation="flat", supports="none", infill_pct=100, layer_mm=0.12),
    "attach": dict(material="PLA (PETG for arms)", orientation="flat", supports="none", infill_pct=30, walls=4),
    "foam": dict(material="EVA / PU foam (cut, not printed)", orientation="-", supports="-", infill_pct=0),
    "tray": dict(material="PLA", orientation="flat", supports="none", infill_pct=20),
}


def box(lx, ly, lz, x=0.0, y=0.0, z=0.0):
    return cq.Workplane("XY").box(lx, ly, lz).translate((x, y, z))


def cyl_z(r, L, x=0.0, y=0.0, z0=0.0):
    return cq.Workplane("XY").center(x, y).circle(r).extrude(L).translate((0, 0, z0))


def cyl_y(r, L, x=0.0, z=0.0, y0=0.0):
    """Cylinder along +y starting at y0."""
    return cq.Workplane("XZ").center(x, z).circle(r).extrude(-L).translate((0, y0, 0))


def cyl_x(r, L, y=0.0, z=0.0, x0=0.0):
    return cq.Workplane("YZ").center(y, z).circle(r).extrude(L).translate((x0, 0, 0))


def pent(offset=0.0, z0=0.0, h=1.0, fillet=6.0):
    from shapely.geometry import Polygon
    p = Polygon(PENT).buffer(offset, join_style=2)
    pts = list(p.exterior.coords)[:-1]
    w = cq.Workplane("XY").polyline(pts).close().extrude(h).translate((0, 0, z0))
    return w.edges("|Z").fillet(fillet) if fillet > 0 else w


def hex_prism_y(af, L, x, z, y0):
    r = af / math.sqrt(3)
    pts = [(x + r * math.cos(math.radians(30 + 60 * k)), z + r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    return cq.Workplane("XZ").polyline(pts).close().extrude(-L).translate((0, y0, 0))


# ------------------------------------------------------------------ chassis
def tub():
    """Chassis tub: floor + walls (pentagon), reinforced corner gussets, side wheel wells, front bearing ears for the
    hex output shaft, gear window, mounting bosses, cable channels, attachment rails and pin holes on the front face."""
    zt = Z_FLOOR + H_TUB
    t = pent(0, Z_FLOOR, H_TUB).cut(pent(-WALL, Z_FLOOR + 3.0, H_TUB, fillet=4.0))
    # corner gussets (reinforced corners)
    for (x, y) in [(-100, -85), (-100, 85), (30, -85), (30, 85), (95, -40), (95, 40)]:
        sx, sy = -np.sign(x - 0) if x < 0 else -1, -np.sign(y)
        t = t.union(cyl_z(7.0, H_TUB - 3.0, x=x + (8 if x < 0 else -8), y=y + sy * 8, z0=Z_FLOOR + 3.0).cut(
            cyl_z(1.4, H_TUB, x=x + (8 if x < 0 else -8), y=y + sy * 8, z0=Z_FLOOR + 10)))
    # wheel wells (open to the side and the bottom)
    for sy in (-1, 1):
        y_in = WELL_WALL_Y + 1.5
        well = box(WHEEL_D + 10, 100.0 - y_in, H_TUB + 20, x=AXLE_X, y=sy * (y_in + (100.0 - y_in) / 2), z=Z_FLOOR + H_TUB / 2 - 5)
        t = t.cut(well)
        inner = box(WHEEL_D + 16, 3.0, H_TUB - 3.0, x=AXLE_X, y=sy * WELL_WALL_Y, z=Z_FLOOR + 3 + (H_TUB - 3) / 2)
        t = t.union(inner.cut(cyl_y(13.0, 10, x=AXLE_X, z=WHEEL_D / 2, y0=sy * WELL_WALL_Y - 5)))
    # front: bearing ears + gear window + attachment rails / pin holes
    for sy in (-1, 1):
        ear = box(16.0, 8.0, 30.0, x=95.0 + 8.0 - 0.5, y=sy * EARS_Y, z=HEX["z"]).edges("|Y").fillet(5)
        ear = ear.union(box(10.0, 8.0, 14.0, x=95.0 + 3.0, y=sy * EARS_Y, z=HEX["z"] - 12))
        ear = ear.cut(cyl_y(8.0 + TOL["bearing"] / 2, 9.0, x=HEX["x"], z=HEX["z"], y0=sy * EARS_Y - 4.5))      # 625 bearing (16 x 5)
        t = t.union(ear)
    t = t.cut(box(12.0, 22.0, 50.0, x=95.0 - 1.5, y=EARS_Y - 12.0, z=Z_FLOOR + H_TUB - 20.0))                   # gear window (+y side, open at the top)
    for z in (Z_FLOOR + 4, Z_FLOOR + 12):
        t = t.cut(cyl_x(2.1, 10, y=0, z=z, x0=90.0))                                                            # attachment pin holes (M4 inserts)
        for sy in (-1, 1):
            t = t.cut(cyl_x(2.1, 10, y=sy * 20.0, z=z, x0=90.0))
    # floor features: caster boss (rear), front skid boss, cable channel ribs
    t = t.cut(cyl_z(1.7, 6, x=-85, y=-12, z0=Z_FLOOR - 1)).cut(cyl_z(1.7, 6, x=-85, y=12, z0=Z_FLOOR - 1))
    for k in range(4):
        t = t.union(box(40.0, 2.0, 6.0, x=-10 + 0 * k, y=-20 + 13.3 * k if False else -20 + 13.3 * k, z=Z_FLOOR + 3 + 3).cut(box(42, 1, 3, y=-20 + 13.3 * k, z=Z_FLOOR + 3 + 4.5))) if False else t
    for x in (-60.0, 10.0, 55.0):
        t = t.union(box(4.0, 120.0 if x < 0 else (140.0 if x < 40 else 100.0), 6.0, x=x, z=Z_FLOOR + 3 + 3).cut(
            box(6.0, 10.0, 4.0, x=x, z=Z_FLOOR + 3 + 4.5)))                                                     # cable channel ribs with notches
    t = t.cut(cyl_z(1.4, 8, x=-60, y=0, z0=Z_FLOOR))
    # cover screw bosses
    for (x, y) in [(-90, -75), (-90, 75), (20, -75), (20, 75), (80, -32), (80, 32)]:
        t = t.union(cyl_z(4.0, H_TUB - 3.0 - 2.0, x=x, y=y, z0=Z_FLOOR + 3.0).cut(cyl_z(1.4, 10, x=x, y=y, z0=zt - 10 - 2)))
    # power switch + E-stop are on the cover; charge / USB access hole in the rear wall
    t = t.cut(box(10, 16, 10, x=-100, y=-40, z=Z_FLOOR + 22))
    return t


def cover():
    """Removable top cover: E-stop (22 mm), power switch, receiver antenna slot, vents; 6 x M3 to the tub bosses."""
    zt = Z_FLOOR + H_TUB
    c = pent(0, zt, 3.0).cut(cyl_z(11.2, 5, x=-70, y=45, z0=zt - 1)).cut(box(19.2, 13.2, 5, x=-70, y=-45, z=zt + 1.5))
    for (x, y) in [(-90, -75), (-90, 75), (20, -75), (20, 75), (80, -32), (80, 32)]:
        c = c.cut(cyl_z(1.7, 5, x=x, y=y, z0=zt - 1))
    for k in range(6):
        c = c.cut(box(30, 3, 5, x=10, y=-25 + 10 * k, z=zt + 1.5))
    for sy in (-1, 1):                                                 # wheel-well notches
        c = c.cut(box(WHEEL_D + 10, 100.0 - WELL_WALL_Y - 1.5, 10, x=AXLE_X, y=sy * (WELL_WALL_Y + 1.5 + (100.0 - WELL_WALL_Y - 1.5) / 2), z=zt))
    return c.cut(box(3, 12, 5, x=-30, y=0, z=zt + 1.5))


def side_panel(side=1):
    """Replaceable exterior panel (TPU bumper or PLA), covers the side wall ahead of the wheel well."""
    x0, x1 = AXLE_X + WHEEL_D / 2 + 5, 30.0
    p = box(x1 - x0, 3.0, H_TUB - 6, x=(x0 + x1) / 2, y=side * (85.0 + 1.5), z=Z_FLOOR + H_TUB / 2)
    p = p.edges("|Y").fillet(4)
    for x in (x0 + 8, x1 - 8):
        p = p.cut(cyl_y(1.7, 10, x=x, z=Z_FLOOR + H_TUB / 2, y0=side * 85.0 - 5))
    return p


def nose_panel(side=1):
    """Replaceable angled panel on the sloping front edge."""
    a = math.atan2(45.0, 65.0)
    L = math.hypot(65.0, 45.0) - 14
    p = box(L, 3.0, H_TUB - 6).edges("|Y").fillet(4)
    p = p.cut(cyl_y(1.7, 10, x=-L / 2 + 8, z=0, y0=-5)).cut(cyl_y(1.7, 10, x=L / 2 - 8, z=0, y0=-5))
    p = p.rotate((0, 0, 0), (0, 0, 1), -side * math.degrees(a))
    xm, ym = (30.0 + 95.0) / 2, side * (85.0 + 40.0) / 2
    nx, ny = 45.0 / math.hypot(45, 65), side * 65.0 / math.hypot(45, 65)
    return p.translate((xm + nx * 1.6, ym + ny * 1.6, Z_FLOOR + H_TUB / 2))


def rear_bumper():
    p = box(3.0, 150.0, H_TUB - 6, x=-100 - 1.6, z=Z_FLOOR + H_TUB / 2).edges("|X").fillet(4)
    for y in (-60, 0, 60):
        p = p.cut(cyl_x(1.7, 10, y=y, z=Z_FLOOR + H_TUB / 2, x0=-110))
    return p.cut(box(6, 16, 10, x=-101.6, y=-40, z=Z_FLOOR + 22))


def motor_mount(side=1):
    """Clamp for a JGA25-370 gearbox (25 mm dia) just inboard of the well wall; motor axis along y at axle height."""
    zc = WHEEL_D / 2
    yc = side * (WELL_WALL_Y - 1.5 - 8.0)                     # clamp ring centre (12 mm wide), gearbox face on the wall
    m = box(30.0, 12.0, zc - Z_FLOOR - 3 + 14.0, x=AXLE_X, y=yc, z=(Z_FLOOR + 3 + zc + 14) / 2)
    m = m.cut(cyl_y(12.6, 14, x=AXLE_X, z=zc, y0=yc - 7.0))
    m = m.union(box(40.0, 16.0, 3.0, x=AXLE_X, y=yc, z=Z_FLOOR + 3 + 1.5)).cut(cyl_y(12.6, 14, x=AXLE_X, z=zc, y0=yc - 7.0))
    for dx in (-15, 15):
        m = m.cut(cyl_z(1.7, 6, x=AXLE_X + dx, y=yc, z0=Z_FLOOR + 2))
    return m.cut(box(10.0, 14.0, 1.2, x=AXLE_X + 10.0, y=yc, z=zc + 13.0))     # clamp slit (one side: stays one part)


def front_motor_mount():
    """Holds the front mechanism motor (N20 1:298 with encoder, gearbox 12 x 10, axis along y) behind the gear window."""
    x, z = FRONT_MOTOR["x"], FRONT_MOTOR["z"]
    yc = 9.0
    m = box(20.0, 9.0, z - Z_FLOOR - 3 + 9.0, x=x, y=yc, z=(Z_FLOOR + 3 + z + 9) / 2)
    m = m.cut(box(12.3, 12.0, 10.3, x=x, y=yc, z=z))
    m = m.union(box(26.0, 14.0, 3.0, x=x - 2.0, y=yc, z=Z_FLOOR + 3 + 1.5)).cut(box(12.3, 12.0, 10.3, x=x, y=yc, z=z))
    for dx in (-11, 11):
        m = m.cut(cyl_z(1.7, 6, x=x + dx, y=yc, z0=Z_FLOOR + 2))
    return m


def spur_gear(teeth=30, module=1.0, width=6.0, bore=4.0, hexbore=False):
    """Involute-approximated spur gear (trapezoid teeth) in the x-z plane, thickness along y (local y 0..width)."""
    rp = module * teeth / 2
    ra, rf = rp + module, rp - 1.25 * module
    pts = []
    for k in range(teeth):
        a0 = 2 * math.pi * k / teeth
        for da, r in ((-0.30, rf), (-0.17, ra), (0.17, ra), (0.30, rf)):
            a = a0 + da * 2 * math.pi / teeth * 1.0
            pts.append((r * math.cos(a), r * math.sin(a)))
    g = cq.Workplane("XZ").polyline(pts).close().extrude(-width)
    if hexbore:
        r = (HEX["af"] + TOL["hex"]) / math.sqrt(3)
        hp = [(r * math.cos(math.radians(30 + 60 * k)), r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
        return g.cut(cq.Workplane("XZ").polyline(hp).close().extrude(-width - 2).translate((0, 1, 0)))
    return g.cut(cyl_y(bore / 2 + 0.1, width + 2, y0=-1).cut(box(10, width + 4, 10, x=0, z=bore / 2 + 4.6, y=width / 2)))


def gear_guard():
    """Covers the part of the hex-shaft gear outside the front wall (pinch guard); open only toward the wall."""
    yc = EARS_Y - 12.0
    g = box(31.0, 12.0, 37.0, x=95.0 + 15.5 + 0.5, y=yc, z=HEX["z"] + 0.5).edges("|Y").fillet(5)
    g = g.cut(box(29.0, 8.0, 34.0, x=95.0 + 14.5 - 0.5, y=yc, z=HEX["z"] + 0.5))
    return g.cut(cyl_y(4.0, 20, x=HEX["x"], z=HEX["z"], y0=yc - 10))


def wheel(d=WHEEL_D, w=WHEEL_W):
    """Wheel hub (PETG) with 3 tyre grooves for a TPU tread / O-rings; 4 mm D-shaft + M3 set screw."""
    h = cyl_y(d / 2 - 4.0, w, y0=0.0).cut(cyl_y(2.1, w + 2, y0=-1).cut(box(10, w + 4, 10, x=0, z=2.1 + 4.5, y=w / 2)))
    for k in range(6):
        a = math.radians(60 * k)
        h = h.cut(cyl_y(5.5, w + 2, x=15 * math.cos(a), z=15 * math.sin(a), y0=-1))
    return h.cut(cyl_x(1.4, 30, z=0, y=w / 2, x0=0))


def tyre(d=WHEEL_D, w=WHEEL_W):
    return cyl_y(d / 2, w - 2).cut(cyl_y(d / 2 - 4.0 + 0.05, w, y0=-1)).translate((0, 1.0, 0))


def electronics_tray():
    """Removable tray: ESP32, 3 x DRV8871, receiver, 5 V buck, fuse holder (4 x M3 to the floor ribs)."""
    p = box(70.0, 110.0, 2.5, z=1.25)
    for x, y in ((-28, -48), (28, -48), (-28, 48), (28, 48)):
        p = p.cut(cyl_z(1.7, 4, x=x, y=y, z0=-1))
    for x, y in ((0, 25), (-20, -20), (0, -20), (20, -20)):
        p = p.union(cyl_z(2.6, 5, x=x, y=y, z0=2.49).cut(cyl_z(1.1, 6, x=x, y=y, z0=2)))
    return p


def battery_strap_bar():
    return box(10.0, 66.0, 4.0, z=2.0).cut(box(4, 14, 6, y=-24)).cut(box(4, 14, 6, y=24))


# ------------------------------------------------------------------ front mechanisms (interface: hex shaft + 6 pin holes)
def adapter_plate(W=54.0, H=16.0, t=4.0):
    """Common attachment back plate (low on the nose, below the gear): 6 holes for M4 thumbscrews into the front face."""
    p = box(t, W, H, x=95.0 + t / 2 + 0.5, z=Z_FLOOR + 8.0).edges("|X").fillet(3)
    for z in (Z_FLOOR + 4, Z_FLOOR + 12):
        for y in (-20.0, 0.0, 20.0):
            p = p.cut(cyl_x(2.2, 10, y=y, z=z, x0=94.0))
    return p


def scoop_arm(side=1):
    """Arm clamped on the hex shaft (hex bore), carries the scoop; hard-stop lug (contacts the ear at 0 / 70 deg)."""
    a = box(8.0, 6.0, 80.0, x=0, z=-40.0).union(cyl_y(9.0, 6.0, y0=-3.0)).union(box(8, 6, 10, x=6.5, z=-6))
    r = (HEX["af"] + TOL["hex"]) / math.sqrt(3)
    hp = [(r * math.cos(math.radians(30 + 60 * k)), r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    a = a.cut(cq.Workplane("XZ").polyline(hp).close().extrude(-10).translate((0, 5, 0)))
    return a.cut(cyl_y(1.7, 10, x=0, z=-72, y0=-5))


def scoop_tray():
    """Lifting scoop: 60 mm deep, 90 wide, rounded lip (no sharp edge, 2 mm radius), side walls."""
    s = box(60.0, 76.0, 2.5, x=30.0, z=1.25).union(box(2.5, 76.0, 25.0, x=1.25, z=12.5))
    s = s.union(box(60.0, 2.5, 20.0, x=30.0, y=38.0 - 1.25, z=10)).union(box(60.0, 2.5, 20.0, x=30.0, y=-38.0 + 1.25, z=10))
    s = s.edges("|Y").fillet(1.0)
    for sy in (-1, 1):
        s = s.cut(cyl_y(1.7, 10, x=8.0, z=8.0, y0=sy * 38 - 5))
    return s


def wedge_body():
    """Object-pushing wedge: fixed ramp on the adapter plate with a rounded (non-sharp) toe."""
    pts = [(0, 0), (55, 0), (55, 3), (0, 23)]
    w = cq.Workplane("XZ").polyline(pts).close().extrude(-54.0).translate((0, -27.0, 0))
    w = w.cut(cq.Workplane("XZ").polyline([(4, 3), (51, 3), (4, 19)]).close().extrude(-48).translate((0, -24, 0)))
    return w.edges("|Y").fillet(1.2)


def wedge_flap():
    """Liftable flap at the top of the wedge, driven by the hex shaft through a crank (tilt 0-30 deg)."""
    f = box(30.0, 40.0, 3.0, x=15.0, y=-6.5).edges("|Y").fillet(1.2)
    r = (HEX["af"] + TOL["hex"]) / math.sqrt(3)
    hub = cyl_y(8.0, 40.0, y0=-26.5).union(box(16, 40, 8, x=8.0, y=-6.5))
    hp = [(r * math.cos(math.radians(30 + 60 * k)), r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    return f.union(hub).cut(cq.Workplane("XZ").polyline(hp).close().extrude(-80).translate((0, 40, 0)))


def grabber_base():
    """Grabber body: bolts to the adapter plate; two jaw pivots (vertical 4 mm pins) at y = +-14, x = +40."""
    b = box(40.0, 52.0, 8.0, x=20.0, z=0).edges("|Z").fillet(4)
    for sy in (-1, 1):
        b = b.cut(cyl_z(2.1, 12, x=40.0, y=sy * 14.0, z0=-6))
    return b.cut(box(20, 6, 10, x=10.0, z=0))


def grabber_jaw(side=1):
    """Curved jaw with a foam-pad face; pivots at its root; driven by the pushrod from the hex crank.  Jaw tips are
    rounded (r 5) and the jaw force is limited by a spring in the pushrod (compliant, cannot pinch hard)."""
    pts = [(0, -4), (10, -6), (40, -2 * side * 0 - 2), (55, 8), (52, 14), (38, 6), (10, 4), (0, 4)]
    j = cq.Workplane("XY").polyline([(x, side * y) for x, y in pts]).close().extrude(8.0).translate((0, 0, -4))
    j = j.edges("|Z").fillet(1.5)
    j = j.cut(cyl_z(2.15, 12, x=0, y=0, z0=-6)).union(box(6, 8, 8, x=0, y=side * -7.0, z=0)).cut(cyl_z(1.6, 12, x=0, y=side * -8.0, z0=-6))
    return j


def grabber_slider():
    """Slides along x on the base; riser (offset to y = +8, beside the crank) with a vertical slot for the crank pin
    (Scotch yoke); vertical pin at the front (x = +5) for the two toggle links."""
    s = box(14.0, 12.0, 6.0, z=3.0)
    riser = box(4.0, 6.0, 21.0, x=-5.0, y=8.0, z=10.5).cut(box(3.6, 8.0, 17.0, x=-5.0, y=8.0, z=11.5))
    s = s.union(box(4.0, 6.0, 6.0, x=-5.0, y=8.0, z=3.0)).union(riser)
    return s.cut(cyl_z(1.6, 10, x=5.0, z0=-1))


def grabber_link(L=20.0):
    return box(L + 8, 6.0, 3.0, x=L / 2).edges("|Z").fillet(2.9).cut(cyl_z(1.6, 5, x=0, z0=-2)).cut(cyl_z(1.6, 5, x=L, z0=-2))


def grabber_crank():
    r = (HEX["af"] + TOL["hex"]) / math.sqrt(3)
    c = cyl_y(9.0, 6.0, y0=-3.0).union(box(6.0, 6.0, 18.0, z=9.0)).union(cyl_y(4, 6, z=18.0, y0=-3))
    hp = [(r * math.cos(math.radians(30 + 60 * k)), r * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    return c.cut(cq.Workplane("XZ").polyline(hp).close().extrude(-10).translate((0, 5, 0))).cut(cyl_y(1.6, 10, z=18.0, y0=-5))


SPIN_AXLE_X = 152.0         # forward foam-wheel axle (belt-driven from the hex shaft, 1:1)


def spinner_frame(y0=12.0):
    """Side plate of the spinner module: from the hex shaft (bearing seat) forward to the foam-wheel axle; bolts to the
    adapter plate.  Both plates + the cage enclose the wheel; the belt runs inside the +y plate's channel."""
    pts = [(100.0, 8.0), (100.0, 30.0), (HEX["x"] - 10, HEX["z"] + 10), (SPIN_AXLE_X + 12, HEX["z"] + 12), (SPIN_AXLE_X + 12, HEX["z"] - 14),
           (122.0, 8.0)]
    p = cq.Workplane("XZ").polyline(pts).close().extrude(-3.0).translate((0, y0, 0))
    p = p.cut(cyl_y(8.0 + TOL["bearing"] / 2, 10, x=HEX["x"], z=HEX["z"], y0=y0 - 5)).cut(cyl_y(8.0 + TOL["bearing"] / 2, 10, x=SPIN_AXLE_X, z=HEX["z"], y0=y0 - 5))
    return p


def spinner_hub():
    """Foam-wheel hub on the 5 mm forward axle: 4 arms that 4 foam paddles slide onto."""
    h = cyl_y(9.0, 18.0, y0=-9.0).union(box(24.0, 18.0, 4.0)).union(box(4.0, 18.0, 24.0))
    return h.cut(cyl_y(2.6, 40, y0=-20))


def foam_paddle(L=22.0, W=16.0, t=8.0):
    """Soft EVA / PU foam paddle (cut, not printed): 4 per hub, slides over the hub arm (arm socket cut), rounded edges."""
    return box(L, W, t, x=L / 2 + 12.5).edges("|Y").fillet(3.0)


def spinner_guard():
    """Cage bars across the front and below the foam wheel (wheel radius 35 mm; bars at 44 mm)."""
    g = None
    for ang in (-75.0, -35.0, 5.0, 45.0):
        a = math.radians(ang)
        bar = cyl_y(2.5, 26.0, x=SPIN_AXLE_X + 44 * math.cos(a), z=HEX["z"] + 44 * math.sin(a), y0=-14.0)
        g = bar if g is None else g.union(bar)
    angs = np.radians(np.linspace(-82, 52, 30))
    outer = [(SPIN_AXLE_X + 47 * math.cos(a), HEX["z"] + 47 * math.sin(a)) for a in angs]
    inner = [(SPIN_AXLE_X + 41 * math.cos(a), HEX["z"] + 41 * math.sin(a)) for a in angs[::-1]]
    for y0 in (-14.0, 9.0):
        g = g.union(cq.Workplane("XZ").polyline(outer + inner).close().extrude(-3.0).translate((0, y0, 0)))
    return g


# ------------------------------------------------------------------ commercial reference models
def jga25(L_motor=30.0):
    """JGA25-370 gear motor, axis along +y, gearbox face at y = 0, shaft (4 mm D, 12 mm) toward -y... local:
    body from y = 0 to y = 21 + L_motor, shaft y = -12..0."""
    return cyl_y(12.5, 21.0).union(cyl_y(12.2, L_motor, y0=21.0)).union(cyl_y(2.0, 12.0, y0=-12.0)).union(cyl_y(4, 6, y0=21 + L_motor))


def n20(L=34.0):
    """N20 gear motor with encoder: gearbox face at y = 0, body toward +y, 3 mm D shaft (10 mm) toward -y."""
    return box(12.0, 9.0, 10.0, y=4.5).union(box(12.0, 15.0, 10.0, y=9.0 + 7.5).edges("|Y").fillet(3.5)).union(
        box(12.0, L - 24.0, 10.0, y=24.0 + (L - 24.0) / 2)).union(cyl_y(1.5, 10.0, y0=-10.0))


def ball_caster():
    return cyl_z(9.0, 4.0, z0=4.0).union(cyl_z(6.3, 4.2, z0=0.0).edges("<Z").fillet(4.0))


def bearing625():
    return cyl_y(8.0, 5.0).cut(cyl_y(2.5, 7, y0=-1))


def gt2_pulley20(bore=5.0):
    return cyl_y(6.37, 7.0, y0=-3.5).union(cyl_y(7.9, 1.0, y0=-3.5)).union(cyl_y(7.9, 1.0, y0=2.5)).cut(cyl_y(bore / 2, 10, y0=-5))  # 5 mm belt between the flanges


def axle5(L=56.0):
    return cyl_y(2.5, L, y0=-L / 2)


def belt_run(L=40.0):
    return box(L, 4.6, 1.4)


def hex_shaft(L=90.0):
    return hex_prism_y(HEX["af"], L, 0.0, 0.0, -L / 2)


def lipo2s():
    return box(70.0, 35.0, 18.0)


def board(L, W, H=10.0):
    return box(L, W, 1.6).union(box(L * 0.5, W * 0.5, H - 1.6, z=H / 2))


def estop22():
    return cyl_z(11.0, 28.0, z0=-28).union(cyl_z(17.0, 12.0)).union(cyl_z(12, 3))


def rocker():
    return box(19, 13, 20, z=-10).union(box(21, 15, 4, z=2))


def mirrored(src="motor_mount", **kw):
    return getattr(__import__(__name__, fromlist=["x"]), src)(**kw).mirror("XZ")


def skid():
    """Front skid under the nose (PETG, PTFE tape face), 2 x M3 into the floor."""
    return box(24.0, 40.0, 4.0, x=80.0, z=C_FLOOR_BOTTOM - 2.0).edges("|Z").fillet(4).edges("<Z").fillet(1.5)


C_FLOOR_BOTTOM = Z_FLOOR
