# Engineering Verification Report — jfet-analyzer

## 1. การคำนวณอ้างอิงด้วยมือ (Manual Reference Calculations)

### A. Transfer Characteristic Reference (Case J3)
- **กำหนดให้:** $I_{DSS} = 8$ mA, $V_P = -4$ V, $V_{GS} = -2$ V
- **สมการ Shockley:**
  $$I_D = I_{DSS}\left(1 - \frac{V_{GS}}{V_P}\right)^2 = 8\left(1 - \frac{-2}{-4}\right)^2 = 8(1 - 0.5)^2 = 8(0.25) = 2.000\ \text{mA}$$
- **ตรวจช่วง:** $V_P (-4\ \text{V}) \le V_{GS} (-2\ \text{V}) \le 0\ \text{V}$ → อยู่ในช่วงที่สมการใช้ได้

### B. Self-Bias Q-Point Reference (Case J4)
- **กำหนดให้:** $V_{DD} = 15$ V, $R_D = 2$ kΩ, $R_S = 1$ kΩ, $I_{DSS} = 8$ mA, $V_P = -4$ V
- **เส้นโหลด Self-Bias:** $V_{GS} = -I_D R_S = -I_D(1\ \text{k}\Omega)$
- **แทนในสมการ Shockley:**
  $$I_D = 8\left(1 - \frac{-I_D}{-4}\right)^2 = 8\left(1 - \frac{I_D}{4}\right)^2 = 8\left(1 - 0.5I_D + 0.0625 I_D^2\right)$$
  $$I_D = 8 - 4I_D + 0.5I_D^2 \Rightarrow 0.5I_D^2 - 5I_D + 8 = 0 \Rightarrow I_D^2 - 10I_D + 16 = 0$$
  $$(I_D - 2)(I_D - 8) = 0 \Rightarrow I_D = 2.000\ \text{mA} \ \text{หรือ} \ 8.000\ \text{mA}$$
- **การเลือกรากทางฟิสิกส์ (Physical Root Selection):**
  - $I_D = 8$ mA → $V_{GS} = -8(1) = -8$ V ซึ่งน้อยกว่า $V_P = -4$ V → **ตัดทิ้ง** (อยู่นอกช่วง ไม่ใช่คำตอบทางฟิสิกส์)
  - $I_D = 2$ mA → $V_{GSQ} = -2.000$ V อยู่ในช่วง $-4 \le V_{GSQ} \le 0$ → **เลือกค่านี้**
- **ตรวจ Saturation:**
  $$V_{DSQ} = V_{DD} - I_{DQ}(R_D + R_S) = 15 - 2.000(2 + 1) = 9.000\ \text{V}$$
  $$V_{GSQ} - V_P = -2.000 - (-4.000) = 2.000\ \text{V}$$
  เนื่องจาก $9.000 \ge 2.000$ → อยู่ใน **Saturation Region** และแบบจำลองใช้ได้

### C. Low VDD Warning Case (Case J5)
- เปลี่ยนเฉพาะ $V_{DD} = 6$ V จาก J4 → $I_{DQ} = 2.000$ mA, $V_{GSQ} = -2.000$ V เท่าเดิม
- $V_{DSQ} = 6 - 2.000(2 + 1) = 0.000$ V ซึ่งน้อยกว่า $V_{GSQ} - V_P = 2.000$ V
- **สรุป:** ไม่ผ่านเงื่อนไข Saturation (Ohmic/Triode) โปรแกรมต้องแสดง WARNING ไม่ใช่รายงาน Q-point ว่าใช้ได้

---

## 2. ตารางบันทึกผลการทดสอบ (ผลรันจริง)

สภาพแวดล้อม: Python 3.12.7, matplotlib 3.11.1 (Windows)
คำสั่งที่ใช้เก็บผล: เรียกฟังก์ชันจริงใน `src/jfet_model.py` และ `src/self_bias.py` ผ่านสคริปต์เดียว (ไม่ได้แก้ค่าที่พิมพ์)

| Case | Inputs (mA, kΩ, V) | Expected Result | Observed Program Output | Status |
| :--- | :--- | :--- | :--- | :---: |
| **J1** | $I_{DSS}=8, V_P=-4, V_{GS}=0$ | $I_D = 8.000$ mA (Active) | `(8.0, 'ACTIVE_SATURATION')` | **PASS** |
| **J2** | $I_{DSS}=8, V_P=-4, V_{GS}=-4$ | $I_D = 0.000$ mA (Cutoff) | `(0.0, 'CUTOFF')` | **PASS** |
| **J3** | $I_{DSS}=8, V_P=-4, V_{GS}=-2$ | $I_D = 2.000$ mA (Active) | `(2.0, 'ACTIVE_SATURATION')` | **PASS** |
| **J4** | $V_{DD}=15, R_D=2, R_S=1, I_{DSS}=8, V_P=-4$ | $I_{DQ}=2.000$ mA, $V_{GSQ}=-2.000$ V, $V_{DSQ}=9.000$ V, Saturation OK | `IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=9.000 V, boundary=2.000 V, status=VALID_SATURATION` | **PASS** |
| **J5** | เปลี่ยนเฉพาะ $V_{DD}=6$ V จาก J4 | $V_{DSQ}=0.000$ V $< 2.000$ V → WARNING | `IDQ=2.000 mA, VGSQ=-2.000 V, VDSQ=0.000 V, boundary=2.000 V, status=WARNING_NOT_IN_SATURATION` | **PASS** |
| **J6a** | $V_{GS} = +1.0$ V | `ValueError` (นอกขอบเขตแบบจำลอง) | `ValueError: Out-of-scope VGS = 1.0 V: the Shockley model applies only to VP <= VGS <= 0 V for an N-channel JFET.` | **PASS** |
| **J6b** | $V_P = +4.0$ V | `ValueError` (VP ต้องติดลบ) | `ValueError: Invalid VP = 4.0 V: an N-channel JFET pinch-off voltage must be < 0 V.` | **PASS** |
| **J6c** | $R_S = 0$ kΩ | `ValueError` (Self-Bias ต้องมี RS > 0) | `ValueError: Invalid RS = 0.0 kOhm: RS must be > 0 kOhm for self-bias.` | **PASS** |

## 3. หลักฐานจากโปรแกรม

- `python src/jfet_model.py` → พิมพ์ `VGS = 0.00 → 8.000 mA`, `-2.00 → 2.000 mA`, `-4.00 → 0.000 mA [CUTOFF]` และบันทึกกราฟ `outputs/transfer_curve.png`
- `python src/self_bias.py` → พิมพ์รายงาน J4 (OK) และ J5 (WARNING) และบันทึก `outputs/transfer_curve.png` (มีเส้นโหลด + Q-point) กับ `outputs/transfer_curve_J5_warning.png`
- กราฟทั้งสองไฟล์มีชื่อแกน `Gate-Source Voltage, VGS (V)` และ `Drain Current, ID (mA)` ตาม NFR-01

## 4. ข้อมูลการส่งงาน (Git Evidence)

- Repository: `https://github.com/B6639327/jfet-analyzer`
- Implementation commit SHA: `0838df2f0ab235630a2796cf544d4fa2a392ec24`
