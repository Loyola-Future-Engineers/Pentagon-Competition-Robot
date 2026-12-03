"""Drive, traction, current, runtime and mechanism analysis (analytical; motor data are typical listing values,
ASSUMED - not measured).  Brushed DC model: torque T = T_stall (1 - w / w_noload) at the supplied voltage (scaled
linearly with V), current I = I_noload + (I_stall - I_noload) T / T_stall."""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

import numpy as np

G = 9.81
MU = 0.8          # TPU tread on a smooth floor (ASSUMED)
CRR = 0.03        # rolling resistance incl. caster / skid (ASSUMED)
ETA = 0.85        # wheel / bearing efficiency


@dataclass(frozen=True)
class Motor:
    name: str
    V_rated: float
    rpm_noload: float
    T_stall: float      # N m at the output shaft, rated voltage
    I_stall: float      # A
    I_noload: float
    mass_g: float
    cost: float


MOTORS = {
    "TT 1:48 (yellow)": Motor("TT 1:48 (yellow)", 6.0, 200, 0.08, 1.5, 0.15, 30, 3.0),
    "N20 1:100": Motor("N20 1:100", 6.0, 300, 0.10, 0.7, 0.06, 10, 6.0),
    "JGA25-370 6 V 280 rpm": Motor("JGA25-370 6 V 280 rpm", 6.0, 280, 0.45, 2.2, 0.10, 95, 14.0),
    "JGA25-370 12 V 300 rpm (3S)": Motor("JGA25-370 12 V 300 rpm (3S)", 12.0, 300, 0.43, 1.2, 0.08, 95, 14.0),
}
SELECTED = "JGA25-370 6 V 280 rpm"
FRONT = Motor("N20 1:298 (front)", 6.0, 100, 0.30, 0.7, 0.05, 12, 9.0)


@dataclass(frozen=True)
class Robot:
    mass: float = 1.15            # kg (from CAD: build fills this in)
    wheel_d: float = 0.064
    V_batt: float = 7.4           # 2S nominal
    pwm_max: float = 0.85         # firmware cap: 0.85 x 7.4 V = 6.3 V at the motor
    drive_frac: float = 0.80      # weight on the drive wheels (CG ahead of the caster)
    motor: Motor = MOTORS[SELECTED]


def motor_at(m: Motor, V):
    k = V / m.V_rated
    return m.rpm_noload * k, m.T_stall * k, m.I_stall * k


def performance(r: Robot):
    V = r.V_batt * r.pwm_max
    rpm, Ts, Is = motor_at(r.motor, V)
    rw = r.wheel_d / 2
    F_roll = CRR * r.mass * G
    F_trac = MU * r.mass * G * r.drive_frac
    # top speed: 2 motors' force = rolling resistance
    T_need = F_roll * rw / 2 / ETA
    w0 = rpm * 2 * math.pi / 60
    w = w0 * (1 - T_need / Ts)
    v_top = w * rw
    F_stall = 2 * Ts * ETA / rw
    F_max = min(F_stall, F_trac)
    a0 = (F_max - F_roll) / r.mass
    I_cruise = 2 * (r.motor.I_noload + (Is - r.motor.I_noload) * T_need / Ts)
    I_push = 2 * (r.motor.I_noload + (Is - r.motor.I_noload) * min(1.0, (F_trac * rw / 2 / ETA) / Ts))
    ramp = math.degrees(math.asin(min(1.0, max(0.0, (F_max / (r.mass * G)) - CRR))))
    return dict(v_top=v_top, F_stall=F_stall, F_trac=F_trac, traction_limited=F_stall > F_trac, a0=a0, I_cruise=I_cruise,
                I_push=I_push, ramp_deg=ramp, T_wheel_needed_1g=(r.mass * (1.0 + CRR * G)) * rw / 2 / ETA)


def motor_comparison(mass):
    rows = []
    for k, m in MOTORS.items():
        V = 11.1 if "3S" in k else 7.4
        p = performance(Robot(mass=mass, motor=m, V_batt=V))
        rows.append(dict(motor=k, v_top=p["v_top"], push_N=min(p["F_stall"], p["F_trac"]), stall_force=p["F_stall"], a0=p["a0"],
                         I_cruise=p["I_cruise"], I_push=p["I_push"], ramp=p["ramp_deg"], mass_g=2 * m.mass_g, cost=2 * m.cost))
    return rows


def wheel_sweep(mass):
    out = []
    for d in np.linspace(0.040, 0.090, 26):
        p = performance(Robot(mass=mass, wheel_d=d))
        out.append(dict(d_mm=d * 1000, v_top=p["v_top"], push_N=min(p["F_stall"], p["F_trac"]), stall_force=p["F_stall"], a0=p["a0"]))
    return out


BATTERIES = {"2S 1300 mAh LiPo (selected)": (7.4, 1.3), "2S 2200 mAh LiPo": (7.4, 2.2), "2S 18650 (2 x 3000 mAh)": (7.4, 3.0),
             "4 x AA NiMH 2000 mAh": (4.8, 2.0)}
PROFILES = {  # duty fractions: (cruise, pushing / stalled, front motor active, idle)
    "classroom demo (mostly idle)": (0.25, 0.02, 0.05, 0.68),
    "challenge run (driving)": (0.6, 0.08, 0.15, 0.17),
    "pushing match (worst)": (0.5, 0.35, 0.1, 0.05),
}
ELECTRONICS_A = 0.15     # ESP32 + receiver + drivers quiescent at the battery (via buck)


def runtime(mass):
    p = performance(Robot(mass=mass))
    I_front = FRONT.I_noload + (FRONT.I_stall - FRONT.I_noload) * 0.3
    out = {}
    for prof, (c, push, f, idle) in PROFILES.items():
        I = c * p["I_cruise"] + push * p["I_push"] + f * I_front + ELECTRONICS_A
        out[prof] = {b: round(Ah * 0.8 / I * 60, 0) for b, (V, Ah) in BATTERIES.items() if V > 6}
        out[prof]["I_avg_A"] = round(I, 2)
    return out


def mechanisms():
    """Front mechanism loads (worst case) vs the front motor (N20 1:298 through the 1:1 gear pair)."""
    Ts = FRONT.T_stall * (6.3 / FRONT.V_rated)
    scoop = (0.060 + 0.150) * G * 0.072 + 0.02              # scoop + 150 g payload at 72 mm + friction
    flap = 0.020 * G * 0.015 + 0.01
    spinner_I = 4 * 0.004 * (0.0235 ** 2) + 0.00002          # 4 foam paddles (4 g at 23.5 mm) + hub
    w = 60 * 2 * math.pi / 60
    ke = 0.5 * spinner_I * w ** 2
    grip = Ts * 0.6 / 0.018 * 0.5                            # crank force at 60 % torque through an 18 mm crank, split to 2 jaws
    return dict(front_stall_Nm=Ts, scoop_Nm=scoop, scoop_margin=Ts / scoop, flap_Nm=flap, spinner_ke_mJ=ke * 1000, spinner_rpm_max=60,
                grabber_jaw_N_per_jaw_est=grip * 0.6)
