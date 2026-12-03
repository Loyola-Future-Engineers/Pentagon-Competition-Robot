// robot_controller.ino - pentagon educational robot (ESP32 DevKit V1).
// ESP32 chosen over an Uno / Nano: a spare hardware UART for the iBUS receiver (115200 baud) while USB stays free,
// 8+ PWM channels for 3 H-bridges, and a hardware pulse counter for the front-motor encoder.
// Control: FlySky FS-i6X -> FS-iA6B (iBUS) on GPIO16.  The receiver's own failsafe is set to "SWA = disarmed".
//
// Pins:  drive L DRV8871 IN1/IN2 GPIO25/26  | drive R GPIO27/14 | front GPIO32/33
//        front encoder A/B GPIO34/35 | limit switches: front home GPIO18 | E-stop sense GPIO23 (NC to GND, HIGH = stop)
//        battery divider GPIO36 (100 k / 33 k) | status LED GPIO2
#include "drive.h"

const int L1 = 25, L2 = 26, R1 = 27, R2 = 14, F1 = 32, F2 = 33, ENC_A = 34, ENC_B = 35, LIM = 18, ESTOP = 23, VBAT = 36, LED = 2;
const int PWM_FREQ = 20000, PWM_BITS = 10;
const float DRIVE_MAX = 0.85f;            // cap: 0.85 x 7.4 V = 6.3 V on the 6 V motors
const float ACCEL = 2.5f;                 // full-scale per second (slew limit)
const float FRONT_MAX = 0.8f;
// front mechanism travel (encoder counts after homing; N20 1:298, 7 PPR x 4 edges = 8344 counts / output rev)
const long COUNTS_PER_REV = 8344;
const long FRONT_LIMIT = COUNTS_PER_REV * 70 / 360;     // 70 deg scoop travel (also used as the grabber / wedge range)
const float VBAT_LOW = 6.6f;

robot::Gate gate;
uint8_t frame[32]; int fpos = 0;
uint16_t ch[robot::N_CH] = {1500, 1500, 1500, 1500, 1000, 1500, 1000, 1500, 1500, 1500};
uint32_t lastFrame = 0;
float outL = 0, outR = 0;
volatile long enc = 0;
bool homed = false;

void IRAM_ATTR encISR() { enc += (digitalRead(ENC_A) == digitalRead(ENC_B)) ? 1 : -1; }

void hbridge(int a, int b, float v) {            // DRV8871: PWM on one input, the other low (coast between pulses)
  int d = (int)(fabsf(v) * ((1 << PWM_BITS) - 1));
  if (v >= 0) { ledcWrite(a, d); ledcWrite(b, 0); } else { ledcWrite(a, 0); ledcWrite(b, d); }
}
void stopAll() { hbridge(L1, L2, 0); hbridge(R1, R2, 0); hbridge(F1, F2, 0); outL = outR = 0; }

void readIbus() {
  while (Serial2.available()) {
    uint8_t c = Serial2.read();
    if (fpos == 0 && c != 0x20) continue;
    if (fpos == 1 && c != 0x40) { fpos = 0; continue; }
    frame[fpos++] = c;
    if (fpos == 32) { fpos = 0; if (robot::ibusDecode(frame, ch)) lastFrame = millis(); }
  }
}

bool homeFront() {                                   // drive slowly toward the home switch, zero the encoder
  uint32_t t0 = millis();
  while (digitalRead(LIM) == HIGH) {
    hbridge(F1, F2, -0.35f);
    if (millis() - t0 > 4000 || digitalRead(ESTOP) == HIGH) { hbridge(F1, F2, 0); return false; }
  }
  hbridge(F1, F2, 0); delay(50); enc = 0; return true;
}

void setup() {
  Serial.begin(115200);
  Serial2.begin(115200, SERIAL_8N1, 16, 17);
  for (int p : {L1, L2, R1, R2, F1, F2}) ledcAttach(p, PWM_FREQ, PWM_BITS);
  pinMode(ENC_A, INPUT); pinMode(ENC_B, INPUT); pinMode(LIM, INPUT_PULLUP); pinMode(ESTOP, INPUT_PULLUP); pinMode(LED, OUTPUT);
  attachInterrupt(digitalPinToInterrupt(ENC_A), encISR, CHANGE);
  stopAll();
  Serial.println(F("# pentagon robot: arm with SWA, sticks centred"));
}

void loop() {
  readIbus();
  static uint32_t tCtl = 0;
  uint32_t now = millis();
  if (now - tCtl < 10) return;                       // 100 Hz
  float dt = (now - tCtl) / 1000.0f; tCtl = now;
  bool estop = digitalRead(ESTOP) == HIGH;
  float vb = analogReadMilliVolts(VBAT) / 1000.0f * (133.0f / 33.0f);
  robot::Cmd c = robot::mix(ch);
  bool ok = gate.allow(c.armed, estop, now - lastFrame, robot::norm(ch[1]), robot::norm(ch[0])) && vb > VBAT_LOW;
  digitalWrite(LED, ok ? HIGH : (now / 250) % 2);
  if (!ok) { stopAll(); homed = homed && !estop; return; }
  if (!homed && !c.spinnerMode) homed = homeFront();
  outL = robot::slew(outL, c.left * DRIVE_MAX, ACCEL * dt);
  outR = robot::slew(outR, c.right * DRIVE_MAX, ACCEL * dt);
  hbridge(L1, L2, outL);
  hbridge(R1, R2, -outR);                             // right motor mounted mirrored
  // front mechanism
  if (c.spinnerMode) {
    hbridge(F1, F2, fmaxf(0.0f, c.front) * 0.6f);     // one direction only, <= 60 rpm at full stick (foam spinner)
  } else if (homed) {
    long target = (long)((c.front + 1.0f) / 2.0f * FRONT_LIMIT);        // stick position -> mechanism position
    long err = target - enc;
    float u = constrain(err / 600.0f, -FRONT_MAX, FRONT_MAX);
    if ((enc <= 0 && u < 0) || (enc >= FRONT_LIMIT && u > 0)) u = 0;   // software travel limits
    static long lastEnc = 0; static uint32_t stuck = 0;                // stall: commanded but not moving -> release
    if (fabsf(u) > 0.3f && labs(enc - lastEnc) < 2) { if (!stuck) stuck = now; } else stuck = 0;
    lastEnc = enc;
    if (stuck && now - stuck > 400) u = 0;
    hbridge(F1, F2, u);
  }
  static uint32_t tp = 0;
  if (now - tp > 250) { tp = now; Serial.printf("%d,%.2f,%.2f,%ld,%.2f\n", ok, outL, outR, enc, vb); }
}
