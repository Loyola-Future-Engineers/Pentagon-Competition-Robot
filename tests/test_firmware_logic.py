"""Host-compile firmware/robot_controller/drive.h and test iBUS decoding, mixing and the safety gate."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = r'''
#include <cstdio>
#include <cstring>
#include "drive.h"
using namespace robot;
static void frame(uint8_t *f, const uint16_t *ch) {
  memset(f, 0, 32); f[0] = 0x20; f[1] = 0x40;
  for (int i = 0; i < 14; i++) { uint16_t v = i < N_CH ? ch[i] : 1500; f[2 + 2*i] = v & 0xFF; f[3 + 2*i] = v >> 8; }
  uint16_t s = 0xFFFF; for (int i = 0; i < 30; i++) s -= f[i]; f[30] = s & 0xFF; f[31] = s >> 8;
}
int main() {
  uint8_t f[32]; uint16_t in[N_CH] = {1500, 2000, 1500, 1500, 2000, 2000, 1000, 1500, 1500, 1500}, out[N_CH];
  frame(f, in); int okd = ibusDecode(f, out); printf("%d %u\n", okd, out[1]);
  f[10] ^= 1; printf("%d\n", ibusDecode(f, out));
  Cmd c = mix(in); printf("%.3f %.3f %d\n", c.left, c.right, c.armed);
  uint16_t turn[N_CH] = {2000, 1500, 1500, 1500, 2000, 2000, 1000, 1500, 1500, 1500};
  c = mix(turn); printf("%.3f %.3f\n", c.left, c.right);
  Gate g; printf("%d ", g.allow(true, false, 10, 0.8f, 0.0f));   // armed with throttle up -> refused
  printf("%d ", g.allow(true, false, 10, 0.0f, 0.0f));            // centred -> latched
  printf("%d ", g.allow(true, false, 10, 0.8f, 0.0f));            // now allowed
  printf("%d ", g.allow(true, false, 150, 0.8f, 0.0f));           // frame timeout -> stop
  printf("%d ", g.allow(true, false, 10, 0.8f, 0.0f));            // must re-centre after failsafe
  printf("%d\n", g.allow(true, true, 10, 0.0f, 0.0f));            // E-stop
  printf("%.3f\n", slew(0.0f, 1.0f, 0.1f));
}
'''


@pytest.fixture(scope="module")
def out(tmp_path_factory):
    if not shutil.which("g++"):
        pytest.skip("no g++")
    d = tmp_path_factory.mktemp("fw")
    (d / "t.cpp").write_text(SRC)
    subprocess.run(["g++", "-I", str(ROOT / "firmware" / "robot_controller"), str(d / "t.cpp"), "-o", str(d / "t"), "-lm"], check=True)
    return subprocess.run([str(d / "t")], capture_output=True, text=True, check=True).stdout.split("\n")


def test_ibus(out):
    assert out[0].split() == ["1", "2000"]
    assert out[1].strip() == "0"                    # corrupted frame rejected


def test_mix(out):
    l, r, armed = out[2].split()
    assert float(l) == pytest.approx(1.0) and float(r) == pytest.approx(1.0) and armed == "1"
    l, r = map(float, out[3].split())
    assert l == pytest.approx(1.0) and r == pytest.approx(-1.0)     # spin in place


def test_gate(out):
    assert out[4].split() == ["0", "1", "1", "0", "0", "0"]


def test_slew(out):
    assert float(out[5]) == pytest.approx(0.1)
