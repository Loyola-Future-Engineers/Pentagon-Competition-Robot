// drive.h - pure logic for the pentagon robot (no Arduino calls): iBUS decoding, arcade mixing, slew limiting,
// arming / failsafe rules.  Compiled on the host by tests/test_firmware_logic.py.
#pragma once
#include <stdint.h>
#include <math.h>

namespace robot {

const int N_CH = 10;
const uint32_t FAILSAFE_MS = 100;       // no valid frame for this long -> stop
const float DEADBAND = 0.04f;

// iBUS: 32-byte frame: 0x20 0x40, 14 x uint16 LE channels, uint16 LE checksum = 0xFFFF - sum(bytes 0..29)
inline bool ibusDecode(const uint8_t *f, uint16_t ch[N_CH]) {
  if (f[0] != 0x20 || f[1] != 0x40) return false;
  uint16_t sum = 0xFFFF;
  for (int i = 0; i < 30; i++) sum -= f[i];
  uint16_t rx = f[30] | (f[31] << 8);
  if (sum != rx) return false;
  for (int i = 0; i < N_CH; i++) ch[i] = f[2 + 2 * i] | (f[3 + 2 * i] << 8);
  return true;
}

inline float norm(uint16_t us) {                     // 1000..2000 us -> -1..1 with deadband
  float v = (us - 1500.0f) / 500.0f;
  if (v > 1) v = 1; if (v < -1) v = -1;
  if (fabsf(v) < DEADBAND) return 0.0f;
  return v;
}

struct Cmd { float left, right, front; bool armed, spinnerMode; float speedScale; };

// Channels: CH1 steering, CH2 throttle, CH3 front mechanism, CH5 (SWA) arm, CH6 (VRA) speed limit, CH7 (SWB) spinner mode
inline Cmd mix(const uint16_t ch[N_CH]) {
  Cmd c;
  float st = norm(ch[0]), th = norm(ch[1]);
  c.speedScale = 0.3f + 0.7f * (norm(ch[5]) + 1.0f) / 2.0f;           // knob: 30 %..100 %
  float l = th + st, r = th - st;
  float m = fmaxf(1.0f, fmaxf(fabsf(l), fabsf(r)));
  c.left = l / m * c.speedScale;
  c.right = r / m * c.speedScale;
  c.front = norm(ch[2]);
  c.armed = ch[4] > 1700;
  c.spinnerMode = ch[6] > 1700;
  return c;
}

inline float slew(float cur, float target, float maxStep) {
  float d = target - cur;
  if (d > maxStep) d = maxStep;
  if (d < -maxStep) d = -maxStep;
  return cur + d;
}

// Final gate: motors may run only when armed, no E-stop, a fresh frame and the throttle was centred when arming.
struct Gate {
  bool latched = false;                       // becomes true once armed with the sticks centred
  bool allow(bool armed, bool estop, uint32_t msSinceFrame, float thr, float steer) {
    if (estop || !armed || msSinceFrame > FAILSAFE_MS) { latched = false; return false; }
    if (!latched && fabsf(thr) < 0.05f && fabsf(steer) < 0.05f) latched = true;
    return latched;
  }
};

}  // namespace robot
