# jfet-analyzer — FET Bias & Q-Point Analyzer (Lab 05 + Lab 06)

Repository รายบุคคลวิชา **ENG29 2121 Computer Programming for Electrical Engineers**

- **Lab 05** — N-Channel JFET Transfer Characteristic & Self-Bias Analyzer (Python + Matplotlib) — ต้นฉบับเดิมของ repo นี้
- **Lab 06** — **FET Bias & Q-Point Analyzer** เว็บแอปแบบไฟล์เดียว (Single-file HTML + CSS + JavaScript) สำหรับวิเคราะห์จุดทำงาน DC Q-point ของ **JFET, d-MOSFET และ e-MOSFET** ครบทั้ง 9 กรณี **EE01–EE09** พร้อมกราฟ Transfer/Bias, Drain Load Line, ผังวงจรสด, วิธีทำทีละขั้น และสรุปการเรียนรู้

Repository URL: **https://github.com/B6639327/jfet-analyzer**

เว็บแอปออนไลน์ (GitHub Pages): **https://b6639327.github.io/jfet-analyzer/**

---

## Lab 06 — FET Bias & Q-Point Analyzer (Web UI)

### วิธีเปิดใช้งาน (ไม่ต้องติดตั้งอะไร)

1. เปิดเว็บแอปออนไลน์ได้ทันทีที่ **https://b6639327.github.io/jfet-analyzer/** — หรือดาวน์โหลด/Clone repository นี้แล้วเปิดไฟล์ **`index.html`** ที่อยู่โฟลเดอร์หลักด้วยเบราว์เซอร์ (ดับเบิลคลิก หรือคลิกขวา → Open with → Microsoft Edge / Google Chrome)
2. ไม่ต้องมีเซิร์ฟเวอร์ ไม่ต้องต่ออินเทอร์เน็ต ไม่มี Backend/CDN/แพ็กเกจภายนอก — ไฟล์ `index.html` เดียวมี HTML + CSS + JavaScript ครบ (ทดสอบผ่าน `file://` และโหมด offline)

> ทางเลือก: ถ้าต้องการรันผ่าน local server ก็ใช้ `python -m http.server 8000` แล้วเปิด `http://localhost:8000/` ได้เช่นกัน

### สิ่งที่ทำได้ใน Web UI

| ส่วน | รายละเอียด |
| :--- | :--- |
| **Quick Presets EE01–EE09** | ปุ่ม preset จัดกลุ่มตามตระกูลอุปกรณ์ (JFET / d-MOSFET / e-MOSFET) ทั้ง 9 กรณี |
| **Inputs** | เลือกชนิด FET และวงจรไบอัส, ปรับพารามิเตอร์ด้วยช่องตัวเลข ± สไลเดอร์ พร้อมหน่วย (V, kΩ, mA, mA/V²); แสดงเฉพาะพารามิเตอร์ที่เกี่ยวข้องกับ topology ปัจจุบัน |
| **DC Analysis** | Status banner (`MODEL_VALID`, `CUTOFF`, `WARNING_TRIODE`, `WARNING_FORWARD_GATE`, `INVALID_INPUT`) และการ์ดค่า Q-point: `IDQ`, `VGSQ`, `VDSQ`, `VG`, `VS`, `VD` (ทศนิยม 3 ตำแหน่ง) |
| **Live Schematic** | ผังวงจร SVG เปลี่ยนตามชนิด FET (JFET / d-MOSFET / e-MOSFET) และวงจรไบอัส (Fixed / Self / Divider / Feedback) พร้อมค่าแรงดันโหนด |
| **Graph A — Transfer Curve × Bias Line** | เส้น Shockley / Square-law ตัดกับเส้น Bias ที่ Q-point จริง แสดงโซน Cutoff / Forward gate และ Callout ค่า Q |
| **Graph B — DC Load Line** | เส้นโหลด `VDS–ID` พร้อมขอบเขต Saturation (พาราโบลา) โซน Triode/Saturation และ Q-point บนเส้นโหลดเดียวกัน (รองรับกรณี `VDSQ < 0` โดยขยายแกน x ไปด้านลบ) |
| **Step-by-step Solution** | เฉลย 6 ขั้น: สมการอุปกรณ์ → สมการไบอัส → แก้สมการ (Analytical Quadratic) → แรงดันโหนด → ตรวจย่านการทำงาน → สรุปผล |
| **Learning Summary** | ตอบคำถามสรุปการเรียนรู้ครบ 5 ข้อ (Q-point, ทำไม e-MOSFET ต้องคิด `VT`, ผลของ `RS`, ความต่าง Feedback/Self-Bias, ข้อจำกัดของแบบจำลอง) |

### Preset EE01–EE09 และผลลัพธ์อ้างอิง

| Code | ชนิด FET | วงจรไบอัส | IDQ (mA) | VGSQ (V) | VDSQ (V) | สถานะ |
| :---: | :--- | :--- | ---: | ---: | ---: | :--- |
| EE01 | JFET | Fixed Bias | 3.125 | −1.500 | 8.750 | `MODEL_VALID` |
| EE02 | JFET | Self-Bias | 2.000 | −2.000 | 9.000 | `MODEL_VALID` |
| EE03 | JFET | Voltage-Divider | 4.127 | −1.127 | 6.746 | `MODEL_VALID` |
| EE04 | d-MOSFET | Fixed Bias | 12.500 | 1.000 | 8.750 | `MODEL_VALID` |
| EE05 | d-MOSFET | Self-Bias | 3.056 | −1.528 | 10.416 | `MODEL_VALID` |
| EE06 | d-MOSFET | Voltage-Divider | 11.266 | 0.747 | 7.114 | `MODEL_VALID` |
| EE07 | e-MOSFET | Fixed Bias | 4.000 | 4.000 | 7.000 | `MODEL_VALID` |
| EE08 | e-MOSFET | Voltage-Divider | 2.000 | 4.000 | 10.000 | `MODEL_VALID` |
| EE09 | e-MOSFET | Drain-to-Gate Feedback | 4.000 | 4.000 | 4.000 | `MODEL_VALID` |

### สถานะที่แอปรายงาน

| Status | ความหมาย |
| :--- | :--- |
| `MODEL_VALID` | Q-point อยู่ในย่าน Saturation (`VDS ≥ VDS(sat)`) และผ่านเงื่อนไขการนำกระแส/รอยต่อ Gate ตามแบบจำลอง |
| `CUTOFF` | อุปกรณ์ไม่นำกระแส (`ID = 0`) เพราะ `VGS ≤ VP` (JFET/d-MOSFET) หรือ `VGS ≤ VT` (e-MOSFET) — แสดง `VD = VDD`, `VS = 0`, `VDS = VDD` |
| `WARNING_TRIODE` | Q-point ไม่อยู่ในย่าน Saturation: `VDS < VDS(sat)` (Triode/Ohmic) หรือ `VDS < 0` |
| `WARNING_FORWARD_GATE` | JFET มี `VGS > 0` ทำให้รอยต่อ Gate–Source forward-biased ซึ่งอยู่นอกขอบเขตแบบจำลอง Shockley |
| `INVALID_INPUT` | ค่าที่เกี่ยวข้องว่างเปล่า / ไม่ใช่ตัวเลข / นอกช่วงที่กำหนด — ล้างผลลัพธ์เดิมเป็น `—` แสดง error list ไฮไลต์ช่องที่ผิด และกราฟเป็นสถานะว่าง |

### หน่วยและนิยาม

- ใช้ระบบ **V, mA, kΩ** (`1 mA × 1 kΩ = 1 V`) และ `K` มีหน่วย `mA/V²`
- แบบจำลองอุดมคติ: `IG = 0`, ไม่คิด Early effect, subthreshold, mobility degradation, leakage
- `VDS = VD − VS`, `VS = ID·RS`, `VD = VDD − ID·RD`; `RG` ไม่มีผลต่อ DC Q-point (ใช้กำหนดอินพุตอิมพีแดนซ์/พฤติกรรม AC)
- สมการอุปกรณ์: Shockley `ID = IDSS(1 − VGS/VP)²` สำหรับ JFET/d-MOSFET และ Square-law `ID = K(VGS − VT)²` สำหรับ e-MOSFET
- สมการไบอัส: Fixed `VGS = VG`; Self `VGS = −ID·RS`; Divider `VG = VDD·R2/(R1+R2)`, `VGS = VG − ID·RS`; Feedback `VGS = VD = VDD − ID·RD`

### หลักฐาน Engineering Validation

หลักฐานครบ 5 หัวข้อตามใบงาน (Coverage, Equation Consistency, Graphical Q-point, Sensitivity, Model Limits)
พร้อมการคำนวณมือเทียบค่าจากแอป, สรุป ER-01…ER-06 และวิธีรันเทสต์อยู่ใน
**[`docs/lab06_validation.md`](docs/lab06_validation.md)**

ภาพหน้าจอจาก Web UI จริง (แคปเจอร์จาก `index.html` ด้วย Microsoft Edge):

| ภาพ | สิ่งที่แสดง |
| :--- | :--- |
| [`docs/screenshots/ee01_valid_full.png`](docs/screenshots/ee01_valid_full.png) | หน้าจอเริ่มต้น EE01 ครบทั้งหน้า (presets, inputs, Q-point, schematic, กราฟ, steps, learning summary) |
| [`docs/screenshots/ee09_graphs.png`](docs/screenshots/ee09_graphs.png) | EE09 e-MOSFET Feedback: Transfer/Bias ตัดกันที่ Q(4.00 V, 4.00 mA) และ Q อยู่บน Drain Load Line |
| [`docs/screenshots/ee02_negative_vds.png`](docs/screenshots/ee02_negative_vds.png) | EE02 ที่ VDD=4 V: Q อยู่ที่ VDS=−2 V บนเส้นโหลดที่ขยายแกน x ไปด้านลบ |
| [`docs/screenshots/invalid_input.png`](docs/screenshots/invalid_input.png) | อินพุตว่าง: `INVALID_INPUT`, ค่าเป็น `—`, ไฮไลต์ช่องที่ผิด และกราฟเป็นสถานะว่าง |

### การรัน Regression Tests (ไม่บังคับสำหรับผู้ชม)

ต้องใช้ Python 3.10+ และ Playwright (ใช้ Microsoft Edge ที่ติดตั้งในเครื่องแบบ headless):

```bash
python -m pip install playwright
python -m unittest discover -s tests -v
```

ผลปัจจุบัน: **19/19 OK** — ครอบคลุม 9 presets, ค่า Q-point/หน่วย, cutoff, triode warning, forward-gate warning, `VDS < 0` บนกราฟ, `RS = 0` bias แนวตั้ง, input ว่าง/นอกช่วง, การไฮไลต์ preset, การสลับ family, ผังวงจร, หัวแกนกราฟ และการทำงานออฟไลน์ (ไม่มีการเรียก external request)

### โครงสร้างไฟล์ที่เกี่ยวข้องกับ Lab 06

```text
jfet-analyzer/
├── index.html                    # Web App ทั้งหมดในไฟล์เดียว (Lab 06) — เปิดใช้งานได้ทันทีในเบราว์เซอร์
├── tests/
│   └── test_lab06_app.py         # Playwright regression tests 19 รายการ
├── docs/
│   ├── lab06_validation.md       # หลักฐาน Engineering Validation 5 หัวข้อ + ER-01…ER-06
│   ├── ideas.md                  # (Lab 05) แนวคิดก่อนใช้ AI และผลทบทวน
│   ├── design.md                 # (Lab 05) Requirements, I/O Contract, Acceptance Criteria
│   └── validation.md             # (Lab 05) คำนวณมือเทียบผลรันจริง Cases J1–J6
├── src/                          # (Lab 05) jfet_model.py, self_bias.py
├── outputs/                      # (Lab 05) กราฟ transfer curve
└── requirements.txt              # (Lab 05) matplotlib
```

---

## Lab 05 — N-Channel JFET Transfer & Self-Bias Analyzer (Python)

ส่วนนี้เป็นงาน Lab 5 เดิมที่ repo นี้พัฒนาต่อ

### การติดตั้งและการรัน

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

### ตัวอย่างผลลัพธ์จริง (Sample Output)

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

### หน่วยที่ใช้ (Lab 05)

| ปริมาณ | หน่วย |
| :--- | :---: |
| `IDSS`, `ID`, `IDQ` | mA |
| `VP`, `VGS`, `VDD`, `VDS`, `VDSQ` | V |
| `RD`, `RS` | kΩ |

ใช้ระบบ **mA, kΩ, V** ตลอดทั้งโปรแกรม เพราะ $1\ \text{mA} \times 1\ \text{k}\Omega = 1\ \text{V}$ จึงไม่ต้องแปลงหน่วยกลางทาง

### กติกาการตัดสินผล (Lab 05)

- `VGS <= VP` → **Cutoff** คืน $I_D = 0$ mA
- `VGS > 0` → **Out of scope** แจ้ง Error (แบบจำลอง Shockley ใช้ไม่ได้)
- Q-point ต้องอยู่ในช่วง $V_P \le V_{GSQ} \le 0$ และต้องผ่าน $V_{DSQ} \ge V_{GSQ} - V_P$
- ถ้าไม่ผ่านเงื่อนไข Saturation → พิมพ์ **WARNING: Model not applicable** ไม่รายงานว่าเป็น Q-point ที่ใช้ได้

### การตรวจผล (Lab 05)

ตารางผลรันจริงของ J1–J6 พร้อมการคำนวณมือ (Transfer และ Self-Bias) และการเลือกรากทางฟิสิกส์อยู่ใน [`docs/validation.md`](docs/validation.md) — ผลปัจจุบัน: **8/8 PASS**

---

## หมายเหตุเรื่อง AI และการตรวจสอบ

- AI ช่วยร่างโครงสร้าง UI, สมการ, กราฟ SVG และชุดเทสต์; ผู้พัฒนาได้ตรวจสอบสมการกับใบงาน/Engineering Electronics, ตรวจหน่วย V–mA–kΩ, ตรวจการเลือกรากทางฟิสิกส์ (ต้องได้ `VGS ≥ VP` หรือ `VGS ≥ VT` และ `ID ≥ 0`) และรันเทสต์กับเบราว์เซอร์จริง
- จุดที่ต้องระวัง: `VDSQ < 0` ต้องไม่ถูกตีความเป็น `MODEL_VALID` หรือ plot ที่ `VDS = 0`; `VGS > 0` บน JFET ต้องเตือน forward gate; `RG` ต้องไม่ทำให้ Q เปลี่ยน; ค่าที่ผิดต้องไม่แสดงผลค้างจากอินพุตก่อนหน้า
