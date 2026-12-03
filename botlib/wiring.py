"""Wiring and power-distribution diagrams (matplotlib block diagrams)."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from .style import TEXT, TEXT2, CRIT

RED, BLK, YEL, BLU, GRN, ORG = "#c0392b", "#222222", "#d4a017", "#2471a3", "#1e8449", "#d35400"


def _box(ax, x, y, w, h, title, lines=(), fc="#f4f6f7"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15", fc=fc, ec="#555", lw=1))
    ax.text(x + w / 2, y + h - 0.25, title, ha="center", va="top", fontsize=9, weight="bold", color=TEXT)
    for i, l in enumerate(lines):
        ax.text(x + 0.15, y + h - 0.65 - 0.32 * i, l, ha="left", va="top", fontsize=7, family="monospace", color=TEXT)


def _wire(ax, pts, c, lw=1.8, label=None, lpos=0.5):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round")
    if label:
        i = max(0, min(len(pts) - 2, int(lpos * (len(pts) - 1))))
        ax.text((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2 + 0.12, label, fontsize=6.5, color=c, ha="center")


def power_diagram(path):
    fig, ax = plt.subplots(figsize=(15, 8.0), dpi=130)
    ax.set_xlim(0, 22); ax.set_ylim(0, 12); ax.axis("off")
    _box(ax, 0.3, 8.8, 3.3, 2.6, "2S LiPo 1300 mAh", ["7.4 V, XT30", "hard case"], "#fdebd0")
    _box(ax, 4.3, 8.8, 3.0, 2.6, "5 A fuse + rocker", ["main power"], "#fadbd8")
    _box(ax, 8.0, 8.8, 3.8, 2.6, "E-STOP (cover)", ["NC pole 1: motor supply", "NC pole 2: GPIO23 sense"], "#fadbd8")
    _box(ax, 12.6, 8.4, 4.4, 3.2, "3 x DRV8871", ["L: GPIO25/26", "R: GPIO27/14", "Front: GPIO32/33", "VM = 7.4 V (cut by E-stop)"], "#eaf2f8")
    _box(ax, 17.8, 8.4, 3.9, 3.2, "Motors", ["2 x JGA25-370 (drive)", "N20 1:298 + encoder", "(front, enc. GPIO34/35)"], "#eaf2f8")
    _box(ax, 4.3, 4.6, 3.0, 2.6, "Buck 5 V 3 A", ["ESP32 + receiver", "(not cut by E-stop)"], "#f4f6f7")
    _box(ax, 8.0, 3.6, 5.0, 4.0, "ESP32 DevKit", ["UART2 RX GPIO16 <- iBUS", "GPIO18 home switch", "GPIO23 E-stop sense", "GPIO36 battery 100k/33k",
                                                  "GPIO2 status LED"], "#f5eef8")
    _box(ax, 14.0, 3.9, 3.8, 3.0, "FS-iA6B receiver", ["iBUS out -> GPIO16", "5 V; failsafe = disarm"], "#e9f7ef")
    _box(ax, 18.4, 3.9, 3.3, 3.0, "FS-i6X transmitter", ["SWA arm / kill", "VRA speed limit", "SWB spinner mode"], "#e9f7ef")
    _wire(ax, [(3.6, 10.1), (4.3, 10.1)], RED, 3, "+7.4 V")
    _wire(ax, [(7.3, 10.1), (8.0, 10.1)], RED, 3)
    _wire(ax, [(11.8, 10.1), (12.6, 10.1)], RED, 3, "VM")
    _wire(ax, [(17.0, 10.1), (17.8, 10.1)], ORG, 2.4, "motor leads")
    _wire(ax, [(5.8, 8.8), (5.8, 7.2)], RED, 2, "+7.4 V")
    _wire(ax, [(7.3, 5.9), (8.0, 5.9)], ORG, 2, "5 V")
    _wire(ax, [(13.0, 5.4), (14.0, 5.4)], BLU, 1.4, "iBUS")
    _wire(ax, [(10.5, 7.6), (13.5, 8.4)], YEL, 1.2, "PWM x 6")
    _wire(ax, [(17.8, 5.4), (18.4, 5.4)], GRN, 1.0, "2.4 GHz")
    ax.text(11, 11.75, "Wiring and power distribution (common ground)", ha="center", fontsize=12, weight="bold", color=TEXT)
    ax.text(0.3, 0.2, "Estimated currents: cruise about 0.3 A, pushing (wheels slipping) about 1.5 A, both drives stalled about 2 x 2.6 A at 7.4 V (5 A fuse).",
            fontsize=8, color=TEXT2)
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def pin_table(path):
    rows = [("GPIO25 / 26", "left drive DRV8871 IN1 / IN2"), ("GPIO27 / 14", "right drive DRV8871 IN1 / IN2"), ("GPIO32 / 33", "front motor DRV8871"),
            ("GPIO34 / 35", "front encoder A / B"), ("GPIO16", "iBUS from the receiver (UART2 RX)"), ("GPIO18", "front home limit switch"),
            ("GPIO23", "E-stop sense (NC to GND)"), ("GPIO36", "battery voltage (100 k / 33 k)"), ("GPIO2", "status LED (solid = armed)")]
    fig, ax = plt.subplots(figsize=(8.5, 3.4), dpi=130)
    ax.axis("off")
    tb = ax.table(cellText=rows, colLabels=["ESP32 pin", "Function"], loc="center", cellLoc="left", colWidths=[0.25, 0.75])
    tb.auto_set_font_size(False); tb.set_fontsize(8.5); tb.scale(1, 1.45)
    for (r, c), cl in tb.get_celld().items():
        cl.set_edgecolor("#dddddd")
        if r == 0:
            cl.set_text_props(weight="bold")
    ax.set_title("Pin assignment (ESP32)", loc="left", fontsize=11, weight="bold")
    fig.savefig(path, facecolor="white", bbox_inches="tight")
    plt.close(fig)
