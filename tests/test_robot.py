import json
from pathlib import Path

import numpy as np
import pytest

from botlib import analysis as AN
from botlib.build import CHASSIS, MECHS
from botlib.geometry import CQ, mesh_of
from botlib.robot import grabber_state

ROOT = Path(__file__).resolve().parents[1]
ALL = [(n, b, kw) for n, b, kw, _, _ in CHASSIS] + [(n, b, kw) for items in MECHS.values() for n, b, kw, _ in items]


@pytest.mark.parametrize("n,b,kw", ALL, ids=[a[0] for a in ALL])
def test_part_valid(n, b, kw):
    m = mesh_of(CQ(b, **kw))
    assert m.is_watertight and m.extents.max() <= 250.0


def test_grabber_monotonic_closes():
    psi = [grabber_state(u)[2] for u in np.linspace(0, 1, 11)]
    assert psi[0] == pytest.approx(35.0, abs=0.5) and -5 < psi[-1] < 3
    assert all(b < a for a, b in zip(psi, psi[1:]))


def test_drive_performance():
    p = AN.performance(AN.Robot())
    assert 0.6 < p["v_top"] < 1.3
    assert p["traction_limited"]


def test_spinner_low_energy():
    assert AN.mechanisms()["spinner_ke_mJ"] < 5.0


def test_scoop_margin():
    assert AN.mechanisms()["scoop_margin"] > 1.5


def test_interference_record():
    f = ROOT / "data" / "interference.json"
    if not f.exists():
        pytest.skip("run tools/validate.py")
    for k, r in json.loads(f.read_text()).items():
        assert r["interferences"] == [], k
