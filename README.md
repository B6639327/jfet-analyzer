# jfet-analyzer — N-Channel JFET Transfer & Self-Bias Analyzer

โปรเจกต์รายบุคคลวิชา **ENG29 2121 Computer Programming for Electrical Engineers (Lab 05)**
สำหรับคำนวณ DC Transfer Characteristic และจุดทำงาน Self-Bias Q-Point ของ
**N-channel JFET** ตามแบบจำลอง Shockley พร้อมตรวจบริเวณการทำงาน
(Saturation / Cutoff / Ohmic Warning)

## โครงสร้างโปรเจกต์

```text
jfet-analyzer/
├── README.md
├── requirements.txt
├── docs/
│   ├── ideas.md          # แนวคิดก่อนใช้ AI (Before AI) และผลทบทวน (AI Review)
│   ├── design.md         # Requirements, I/O Contract, Acceptance Criteria & Diagram
│   └── validation.md     # การคำนวณมือเทียบผลรันจริง (Cases J1–J6)
├── src/
│   ├── jfet_model.py     # Shockley Transfer Curve และสร้างกราฟ
│   └── self_bias.py      # แก้สมการ Self-Bias Q-point และตรวจ Saturation
└── outputs/
    ├── transfer_curve.png
    └── transfer_curve_J5_warning.png
```

## การติดตั้งและการรัน

1. ตรวจเวอร์ชัน Python และติดตั้ง `matplotlib`:

   ```bash
   python --version
   python -m pip install -r requirements.txt
   ```

2. รัน Transfer Characteristic (Cases J1–J3) และสร้างกราฟ:

   ```bash
   python src/jfet_model.py
   ```

3. รันวิเคราะห์ DC Self-Bias (Case J4 ปกติ และ Case J5 Warning):

   ```bash
   python src/self_bias.py
   ```

## ตัวอย่างผลลัพธ์จริง (Sample Output)

```text
VGS =   0.00 V -> ID =  8.000 mA [ACTIVE_SATURATION]
VGS =  -2.00 V -> ID =  2.000 mA [ACTIVE_SATURATION]
VGS =  -4.00 V -> ID =  0.000 mA [CUTOFF]
Saved transfer curve plot to: outputs\transfer_curve.png

=== Case J4 (VDD = 15 V) ===
  IDQ       = 2.000 mA
  VGSQ      = -2.000 V
  VDSQ      = 9.000 V
  VGSQ - VP = 2.000 V (Saturation boundary)
  STATUS    = OK (Operating in Saturation Region: VDSQ >= VGSQ - VP)

=== Case J5 (VDD = 6 V) ===
  IDQ       = 2.000 mA
  VGSQ      = -2.000 V
  VDSQ      = 0.000 V
  VGSQ - VP = 2.000 V (Saturation boundary)
  STATUS    = WARNING: Model not applicable! VDSQ < VGSQ - VP (Ohmic/Triode region).
```

## หน่วยที่ใช้

| ปริมาณ | หน่วย |
| :--- | :---: |
| `IDSS`, `ID`, `IDQ` | mA |
| `VP`, `VGS`, `VDD`, `VDS`, `VDSQ` | V |
| `RD`, `RS` | kΩ |

ใช้ระบบ **mA, kΩ, V** ตลอดทั้งโปรแกรม เพราะ $1\ \text{mA} \times 1\ \text{k}\Omega = 1\ \text{V}$
จึงไม่ต้องแปลงหน่วยกลางทาง

## กติกาการตัดสินผล

- `VGS <= VP` → **Cutoff** คืน $I_D = 0$ mA
- `VGS > 0` → **Out of scope** แจ้ง Error (แบบจำลอง Shockley ใช้ไม่ได้)
- Q-point ต้องอยู่ในช่วง $V_P \le V_{GSQ} \le 0$ และต้องผ่าน $V_{DSQ} \ge V_{GSQ} - V_P$
- ถ้าไม่ผ่านเงื่อนไข Saturation → พิมพ์ **WARNING: Model not applicable** ไม่รายงานว่าเป็น Q-point ที่ใช้ได้

## การตรวจผล

ตารางผลรันจริงของ J1–J6 พร้อมการคำนวณมือ (Transfer และ Self-Bias)
และการเลือกรากทางฟิสิกส์อยู่ใน [`docs/validation.md`](docs/validation.md)
ผลปัจจุบัน: **8/8 PASS**

## ขอบเขตและข้อจำกัด

ทำเฉพาะ **DC Transfer + DC Self-Bias** ของ N-channel JFET ตามแบบจำลองอุดมคติ
ไม่มี P-channel, MOSFET, AC/small-signal, SPICE, Web UI หรือการทดสอบบนอุปกรณ์จริง

## ส่วนที่ AI ช่วย และส่วนที่นักศึกษาตรวจ

- AI ช่วยร่างโครงฟังก์ชัน `jfet_model.py` และ `self_bias.py`, เขียนกราฟ matplotlib และช่วยจัดรูปแบบเอกสาร
- นักศึกษาตรวจสมการกับใบงาน/Engineering Electronics, ตรวจหน่วย mA/kΩ/V, ตรวจการเลือกรากทางฟิสิกส์, รันโปรแกรมจริง และบันทึกผลลง `docs/validation.md`
