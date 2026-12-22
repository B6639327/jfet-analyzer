# Lab 06 — Engineering Validation: FET Bias & Q-Point Analyzer

เอกสารนี้บันทึกหลักฐานเชิงวิศวกรรมของเว็บแอป **`index.html`** (Lab 06) ตามหัวข้อที่ใบงานกำหนด 5 ข้อ
คือ Coverage, Equation Consistency, Graphical Q-point, Sensitivity และ Model Limits
พร้อมการเชื่อมโยงข้อกำหนด ER-01…ER-06 และวิธีตรวจซ้ำ

- Repository: https://github.com/B6639327/jfet-analyzer
- เว็บแอปออนไลน์ (GitHub Pages): https://b6639327.github.io/jfet-analyzer/
- วิธีเปิดแอป: เปิดไฟล์ [`index.html`](../index.html) ด้วยเบราว์เซอร์โดยตรง (ออฟไลน์ ไม่ต้องติดตั้งเซิร์ฟเวอร์) หรือเปิดผ่านเว็บแอปออนไลน์ด้านบน
- วันที่ตรวจ: 22 ธันวาคม 2569
- ผลการรัน Regression Tests ล่าสุด: **19/19 OK** (`python -m unittest discover -s tests -v`)
- ภาพหลักฐานจาก Web UI จริง (แคปเจอร์ด้วย Microsoft Edge จาก `index.html`):
  - [`screenshots/ee01_valid_full.png`](screenshots/ee01_valid_full.png) — หน้าจอเริ่มต้น EE01 (`MODEL_VALID`) ครบทั้งหน้า
  - [`screenshots/ee09_graphs.png`](screenshots/ee09_graphs.png) — EE09 e-MOSFET Feedback: Transfer/Bias ตัดกันที่ Q(4.00 V, 4.00 mA) และ Q อยู่บน Drain Load Line
  - [`screenshots/ee02_negative_vds.png`](screenshots/ee02_negative_vds.png) — EE02 ที่ VDD=4 V: Q ที่ VDS=−2 V บนเส้นโหลด (แกน x ติดลบ)
  - [`screenshots/invalid_input.png`](screenshots/invalid_input.png) — `INVALID_INPUT` เมื่อลบค่า RD: ค่าเป็น `—`, ไฮไลต์ช่องผิด, กราฟว่าง

---

## 1. Coverage — ครบทั้ง EE01–EE09 ทั้ง 3 ตระกูลอุปกรณ์

ทุก preset โหลดได้จากแถบ **Quick Presets** และคำนวณผลเดียวกันกับตารางด้านล่าง (ตรวจซ้ำด้วย `test_all_nine_presets_exist_and_calculate_correct_values`)

| Code | FET | วงจรไบอัส | VDD (V) | RD (kΩ) | RS (kΩ) | VG (V) | R1/R2 (kΩ) | พารามิเตอร์อุปกรณ์ | IDQ (mA) | VGSQ (V) | VDSQ (V) | VG (V) | VS (V) | VD (V) | VDS(sat) (V) | Status |
| :---: | :--- | :--- | ---: | ---: | ---: | ---: | :---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| EE01 | JFET | Fixed Bias | 15 | 2 | 0 | −1.5 | — | IDSS=8 mA, VP=−4 V | 3.125 | −1.500 | 8.750 | −1.500 | 0.000 | 8.750 | 2.500 | `MODEL_VALID` |
| EE02 | JFET | Self-Bias | 15 | 2 | 1 | 0 (GND) | — | IDSS=8 mA, VP=−4 V | 2.000 | −2.000 | 9.000 | 0.000 | 2.000 | 11.000 | 2.000 | `MODEL_VALID` |
| EE03 | JFET | Voltage-Divider | 15 | 1 | 1 | — | 400 / 100 | IDSS=8 mA, VP=−4 V | 4.127 | −1.127 | 6.746 | 3.000 | 4.127 | 10.873 | 2.873 | `MODEL_VALID` |
| EE04 | d-MOSFET | Fixed Bias | 15 | 0.5 | 0 | +1 | — | IDSS=8 mA, VP=−4 V | 12.500 | 1.000 | 8.750 | 1.000 | 0.000 | 8.750 | 5.000 | `MODEL_VALID` |
| EE05 | d-MOSFET | Self-Bias | 15 | 1 | 0.5 | 0 (GND) | — | IDSS=8 mA, VP=−4 V | 3.056 | −1.528 | 10.416 | 0.000 | 1.528 | 11.944 | 2.472 | `MODEL_VALID` |
| EE06 | d-MOSFET | Voltage-Divider | 15 | 0.5 | 0.2 | — | 400 / 100 | IDSS=8 mA, VP=−4 V | 11.266 | 0.747 | 7.114 | 3.000 | 2.253 | 9.367 | 4.747 | `MODEL_VALID` |
| EE07 | e-MOSFET | Fixed Bias | 15 | 2 | 0 | +4 | — | VT=2 V, K=1 mA/V² | 4.000 | 4.000 | 7.000 | 4.000 | 0.000 | 7.000 | 2.000 | `MODEL_VALID` |
| EE08 | e-MOSFET | Voltage-Divider | 15 | 2 | 0.5 | — | 200 / 100 | VT=2 V, K=0.5 mA/V² | 2.000 | 4.000 | 10.000 | 5.000 | 1.000 | 11.000 | 2.000 | `MODEL_VALID` |
| EE09 | e-MOSFET | Drain-to-Gate Feedback | 12 | 2 | 0 | — (RG ต่อ Gate–Drain) | — | VT=2 V, K=1 mA/V² | 4.000 | 4.000 | 4.000 | 4.000 | 0.000 | 4.000 | 2.000 | `MODEL_VALID` |

หมายเหตุ: ทุก preset ใช้ `RG = 1000 kΩ` (และค่า `R1/R2/VG` ที่ไม่เกี่ยวข้องจะไม่ถูกนำมาใช้กับ topology นั้น) — แอปแสดงเฉพาะช่องพารามิเตอร์ที่เกี่ยวข้องและซ่อนช่องที่ไม่มีผลต่อวงจร

---

## 2. Equation Consistency — คำนวณมือเทียบค่าที่แอปแสดง (4 ตัวอย่าง ครบ 3 ตระกูล)

แบบจำลองที่ใช้ (อุดมคติ `IG = 0`, หน่วย V–mA–kΩ):

- JFET / d-MOSFET (Shockley): $I_D = I_{DSS}\left(1 - \dfrac{V_{GS}}{V_P}\right)^2$ เมื่อ $V_{GS} > V_P$; $I_D = 0$ เมื่อ $V_{GS} \le V_P$
- e-MOSFET (Square-law): $I_D = K(V_{GS} - V_T)^2$ เมื่อ $V_{GS} > V_T$; $I_D = 0$ เมื่อ $V_{GS} \le V_T$
- โหนด: $V_S = I_D R_S$, $V_D = V_{DD} - I_D R_D$, $V_{DS} = V_D - V_S$, $V_{DS(sat)} = V_{GS} - V_P$ (หรือ $V_{GS} - V_T$)

### 2.1 JFET Voltage-Divider — EE03 (ต้องเลือกรากทางฟิสิกส์)

-input: $V_{DD}=15$, $R_D=1$, $R_S=1$, $R_1=400$, $R_2=100$, $I_{DSS}=8$ mA, $V_P=-4$ V

1. $V_G = V_{DD}\dfrac{R_2}{R_1+R_2} = 15 \times \dfrac{100}{500} = 3.000$ V
2. ไบอัส: $V_{GS} = V_G - I_D R_S = 3 - I_D$ → $I_D = 3 - V_{GS}$ (mA)
3. แทนใน Shockley: $3 - V_{GS} = 8\left(1 - \dfrac{V_{GS}}{-4}\right)^2 = 0.5(V_{GS}+4)^2$
4. ได้สมการกำลังสอง: $0.5V_{GS}^2 + 5V_{GS} + 5 = 0 \Rightarrow V_{GS}^2 + 10V_{GS} + 10 = 0$
5. ราก: $V_{GS} = \dfrac{-10 \pm \sqrt{60}}{2} = -5 \pm 3.873$ → **−1.127 V** และ −8.873 V
6. เลือกราก: ต้องมี $V_{GS} \ge V_P = -4$ V → เลือก **$V_{GSQ} = -1.127$ V** (ราก −8.873 V อยู่นอกขอบนำกระแส)
7. $I_{DQ} = 3 - (-1.127) = \mathbf{4.127}$ mA
8. $V_S = 4.127 \times 1 = 4.127$ V; $V_D = 15 - 4.127 \times 1 = 10.873$ V; $V_{DS} = 10.873 - 4.127 = \mathbf{6.746}$ V
9. $V_{DS(sat)} = V_{GSQ} - V_P = -1.127 + 4 = 2.873$ V; $V_{DS} = 6.746 \ge 2.873$ → Saturation, $V_{GS} \le 0$ → **`MODEL_VALID`**

แอปแสดง: `IDQ = 4.127 mA`, `VGSQ = -1.127 V`, `VDSQ = 6.746 V`, `VG = 3.000 V`, `VS = 4.127 V`, `VD = 10.873 V` — ตรงกับการคำนวณมือ และสังเกตว่า $V_G = 3$ V ไม่เท่ากับ $V_{GSQ}$ เพราะมีแรงดันตกคร่อม $R_S$

### 2.2 d-MOSFET Voltage-Divider — EE06 (รองรับ $V_{GS} > 0$ ตามขอบเขตแบบจำลอง)

- input: $V_{DD}=15$, $R_D=0.5$, $R_S=0.2$, $R_1=400$, $R_2=100$, $I_{DSS}=8$ mA, $V_P=-4$ V

1. $V_G = 15 \times \dfrac{100}{500} = 3.000$ V
2. $V_{GS} = 3 - 0.2 I_D \Rightarrow I_D = 15 - 5V_{GS}$
3. $15 - 5V_{GS} = 0.5(V_{GS}+4)^2 = 0.5V_{GS}^2 + 4V_{GS} + 8$
4. $0.5V_{GS}^2 + 9V_{GS} - 7 = 0 \Rightarrow V_{GS}^2 + 18V_{GS} - 14 = 0$
5. ราก: $V_{GS} = -9 \pm \sqrt{95} = -9 \pm 9.747$ → **+0.747 V** และ −18.747 V
6. เลือกราก: $V_{GS} \ge V_P = -4$ V → **$V_{GSQ} = 0.747$ V** (เป็นบวกได้เพราะ d-MOSFET เป็น depletion-mode)
7. $I_{DQ} = 15 - 5(0.747) = \mathbf{11.266}$ mA
8. $V_S = 11.266 \times 0.2 = 2.253$ V; $V_D = 15 - 11.266 \times 0.5 = 9.367$ V; $V_{DS} = 9.367 - 2.253 = \mathbf{7.114}$ V
9. $V_{DS(sat)} = 0.747 + 4 = 4.747$ V; $7.114 \ge 4.747$ → **`MODEL_VALID`**

แอปแสดง: `IDQ = 11.266 mA`, `VGSQ = 0.747 V`, `VDSQ = 7.114 V`, `VG = 3.000 V`, `VS = 2.253 V`, `VD = 9.367 V` — ตรงกับมือ

### 2.3 e-MOSFET Voltage-Divider — EE08 (Square-law + Threshold)

- input: $V_{DD}=15$, $R_D=2$, $R_S=0.5$, $R_1=200$, $R_2=100$, $V_T=2$ V, $K=0.5$ mA/V²

1. $V_G = 15 \times \dfrac{100}{300} = 5.000$ V
2. $V_{GS} = 5 - 0.5I_D \Rightarrow I_D = 10 - 2V_{GS}$
3. $10 - 2V_{GS} = 0.5(V_{GS}-2)^2 = 0.5V_{GS}^2 - 2V_{GS} + 2$
4. $8 = 0.5V_{GS}^2 \Rightarrow V_{GS}^2 = 16 \Rightarrow V_{GS} = \pm 4$
5. เลือกราก: ต้องมี $V_{GS} \ge V_T = 2$ V → **$V_{GSQ} = 4.000$ V**
6. $I_{DQ} = 10 - 2(4) = \mathbf{2.000}$ mA
7. $V_S = 2 \times 0.5 = 1.000$ V; $V_D = 15 - 2 \times 2 = 11.000$ V; $V_{DS} = 11 - 1 = \mathbf{10.000}$ V
8. $V_{DS(sat)} = V_{GSQ} - V_T = 4 - 2 = 2.000$ V; $10 \ge 2$ → **`MODEL_VALID`**

แอปแสดง: `IDQ = 2.000 mA`, `VGSQ = 4.000 V`, `VDSQ = 10.000 V`, `VG = 5.000 V`, `VS = 1.000 V`, `VD = 11.000 V` — ตรงกับมือ

### 2.4 e-MOSFET Drain-to-Gate Feedback — EE09 ($V_G = V_D$)

- input: $V_{DD}=12$, $R_D=2$, $V_T=2$ V, $K=1$ mA/V², $R_G$ ต่อระหว่าง Gate กับ Drain

1. $I_G \approx 0$ → ไม่มีแรงดันตกคร่อม $R_G$ → $V_G = V_D$ และ $V_{GS} = V_D = 12 - 2I_D \Rightarrow I_D = 6 - 0.5V_{GS}$
2. $6 - 0.5V_{GS} = (V_{GS}-2)^2 = V_{GS}^2 - 4V_{GS} + 4$
3. $2V_{GS}^2 - 7V_{GS} - 4 = 0 \Rightarrow V_{GS} = \dfrac{7 \pm \sqrt{49+32}}{4} = \dfrac{7 \pm 9}{4}$ → **+4.000 V** และ −0.500 V
4. เลือกราก: $V_{GS} \ge V_T = 2$ V → **$V_{GSQ} = 4.000$ V** (ราก −0.5 V อยู่ใน cutoff)
5. $I_{DQ} = 6 - 0.5(4) = \mathbf{4.000}$ mA
6. $V_D = 12 - 4 \times 2 = 4.000$ V = $V_G$; $V_S = 0$; $V_{DS} = \mathbf{4.000}$ V
7. $V_{DS(sat)} = 4 - 2 = 2.000$ V; $4 \ge 2$ → **`MODEL_VALID`**

แอปแสดง: `IDQ = 4.000 mA`, `VGSQ = 4.000 V`, `VDSQ = 4.000 V`, `VG = 4.000 V`, `VS = 0.000 V`, `VD = 4.000 V` — ตรงกับมือ และยืนยัน $V_G = V_D$

### 2.5 ตัวอย่างเพิ่มเติม (Fixed / Self-Bias)

| เคส | สมการย่อ | ผลมือ | ผลในแอป |
| :--- | :--- | :--- | :--- |
| EE01 JFET Fixed | $V_{GS}=V_G=-1.5$; $I_D=8(1-(-1.5)/(-4))^2=8(0.625)^2$ | 3.125 mA, VDS=8.750 V | ตรง |
| EE02 JFET Self | $-I_D = V_{GS}/1$; $0.5V_{GS}^2+5V_{GS}+8=0$ → ราก −2, −8 → เลือก −2 | 2.000 mA, VDS=9.000 V | ตรง |
| EE04 d-MOS Fixed | $I_D=8(1-1/(-4))^2=8(1.25)^2$ | 12.500 mA, VDS=8.750 V | ตรง |
| EE05 d-MOS Self | $V_{GS}=-0.5I_D$; $V_{GS}^2+12V_{GS}+16=0$ → ราก $-6+\sqrt{20}$ | 3.056 mA, VDS=10.416 V | ตรง |
| EE07 e-MOS Fixed | $I_D=1(4-2)^2$ | 4.000 mA, VDS=7.000 V | ตรง |

---

## 3. Graphical Q-point — จุด Q บนกราฟมาจากผลคำนวณชุดเดียวกับตัวเลขและสถานะ

- ทั้งกราฟ Transfer และ Drain ใช้ค่า `res.VGSQ`, `res.VDSQ`, `res.IDQ` จาก solver เดียวกัน และฝัง `data-xmin/xmax/qx/qy` ไว้บน `<svg>` เพื่อตรวจย้อนกลับได้ (tests ตรวจ `data-qx`, `data-qy`, ตำแหน่ง `.g-q-dot` และเทียบค่าตัวเลข)
- **กราฟ A (Transfer Curve × Bias Line)**: เส้นอุปกรณ์ (Shockley/Square-law) ตัดกับเส้น Bias ที่ $Q(V_{GSQ}, I_{DQ})$ เสมอ — ตัวอย่าง EE03: เส้น Bias $V_{GS} = 3 - I_D$ ตัด Shockley ที่ $(−1.127\text{ V}, 4.127\text{ mA})$; EE09: เส้น Feedback $V_{GS} = 12 - 2I_D$ ตัด Square-law ที่ $(4.000\text{ V}, 4.000\text{ mA})$
- **กราฟ B (DC Load Line บนระนาบ VDS–ID)**: ใช้สมการโหลด $V_{DS} = V_{DD} - I_D(R_D + R_S)$ ไม่ได้นำ Shockley ไปวาดตัดบนแกนผิด — ตรวจความสอดคล้อง:
  - EE02: $V_{DS} = 15 - 3I_D$; ที่ $I_D = 2$ mA → $V_{DS} = 9$ V = ค่าที่แสดง; จุดตัดแกน $(15\text{ V}, 0)$ และ $(0, 5\text{ mA})$
  - EE03: $V_{DS} = 15 - 2I_D$; ที่ $I_D = 4.127$ mA → $V_{DS} = 6.746$ V = ค่าที่แสดง
  - EE09: $V_{DS} = 12 - 2I_D$; ที่ $I_D = 4$ mA → $V_{DS} = 4$ V = ค่าที่แสดง; ขอบ Saturation วาดเป็นพาราโบลา $I_D = K V_{DS}^2$ (e-MOSFET) หรือ $I_D = \frac{I_{DSS}}{V_P^2}V_{DS}^2$ (JFET/d-MOSFET)
- **กรณี Q อยู่นอกช่วงปกติ**: EE02 ที่ $V_{DD}=4$ V → $V_{DSQ} = -2$ V; กราฟ Drain ขยายแกน x ไปค่าลบ (`data-xmin < -2`), เส้นโหลดยังลากผ่าน Q จริง, จุด Q อยู่ซ้ายของเส้น $V_{DS}=0$ และ Callout แสดง `(-2.00 V, 2.00 mA)` — ไม่ฝืนวาด Q ที่ 0 V
- **โซนและคำเตือนบนกราฟ**: พื้นที่ Cutoff (สีเทา), Forward gate (สีเหลืองอ่อนสำหรับ JFET เมื่อ $V_{GS} > 0$), Triode/Saturation (สีส้ม/เขียว) และเส้นประขอบ Saturation
- **หัวแกนกราฟ** ใช้ `<tspan baseline-shift="sub">` ภายใน SVG `<text>` (ไม่ผสม HTML `<sub>`) — มี regression test ตรวจตำแหน่ง/การหมุนของหัวแกนทั้ง 4 เส้น

---

## 4. Sensitivity — เปลี่ยนค่าที่มีผลแล้ว Q และกราฟเปลี่ยนตามสมการ

| การเปลี่ยนค่า | ผลก่อน → หลัง | เหตุผลเชิงอิเล็กทรอนิกส์ |
| :--- | :--- | :--- |
| **EE03: เพิ่ม $R_S$ 1 → 2 kΩ** | IDQ 4.127 → **2.404 mA**; VGSQ −1.127 → **−1.807 V**; VS 4.127 → **4.807 V**; VDS 6.746 → **7.789 V**; VD 10.873 → **12.596 V**; สถานะยัง `MODEL_VALID` | $V_G = 3$ V คงที่ แต่เส้น Bias $V_{GS}=3-2I_D$ ชันน้อยลง (slope −1/RS) ตัด Shockley ที่กระแสต่ำลงและ $V_{GS}$ ลบมากขึ้น — Source degeneration เป็น negative feedback ช่วย stabilize Q; โหลด line เปลี่ยนเป็น $V_{DS}=15-3I_D$ |
| **EE07: ลด $V_G$ 4 → 1.5 V** | IDQ 4.000 → **0.000 mA**; VD 7 → **15.000 V**; VS 0 V; VDS 7 → **15.000 V**; สถานะ `MODEL_VALID` → **`CUTOFF`** | $V_{GS} = 1.5 < V_T = 2$ V ทำให้ไม่มี inversion channel → $I_D = 0$ ไม่มีแรงดันตกคร่อม $R_D$ จึง $V_D = V_{DD}$ |
| **EE08: เพิ่ม $R_D$ 2 → 6.5 kΩ** | IDQ คงที่ **2.000 mA**; VGSQ 4.000 V; VDS 10.000 → **1.000 V**; สถานะ `MODEL_VALID` → **`WARNING_TRIODE`** | $R_D$ ไม่เปลี่ยนสมการไบอัส ดังนั้น $I_D$ เท่าเดิม แต่แรงดันตกคร่อม $R_D$ เพิ่มเป็น 13 V → $V_D=2$ V, $V_S=1$ V → $V_{DS}=1 < V_{DS(sat)}=2$ V Q ตกเข้า Triode/Ohmic |
| **EE01: ตั้ง $V_G = 0.5$ V และ $R_D = 0.5$ kΩ** | IDQ 3.125 → **10.125 mA**; VGSQ 0.500 V; VDS 8.750 → **9.938 V**; สถานะ → **`WARNING_FORWARD_GATE`** | $V_{GS} > 0$ ทำให้รอยต่อ Gate–Source ของ N-channel JFET forward-biased; แม้ $V_{DS} \ge V_{DS(sat)}$ แต่แบบจำลอง Shockley ($I_G=0$) ใช้ไม่ได้ |
| **EE02: ลด $V_{DD}$ 15 → 4 V** | IDQ **2.000 mA** (คงที่); VS 2.000 V; VD 11 → **0.000 V**; VDS 9 → **−2.000 V**; สถานะ → **`WARNING_TRIODE`** (title มี "VDS < 0") | Self-bias กำหนด $I_D$ จาก $R_S$ และ Shockley; เมื่อไฟเลี้ยงต่ำลง $V_D = V_{DD}-I_DR_D$ ลดจนต่ำกว่า $V_S$ → $V_{DS}<0$ เป็นไปไม่ได้ในย่าน Saturation ของ JFET จริง |
| **EE02: ตั้ง $R_S = 0$ และ $R_D = 0.5$ kΩ** | IDQ = **8.000 mA** = IDSS; VGSQ = **0.000 V**; VDS = **11.000 V**; `MODEL_VALID` | ไม่มี Source feedback → $V_{GS}=0$ → $I_D=I_{DSS}$; เส้น Bias เป็นแนวตั้งที่ $V_{GS}=0$ (กราฟไม่เกิด NaN) |
| **EE02: เปลี่ยน $R_G$ 1000 → 500 kΩ** | IDQ, VGSQ, VDSQ เท่าเดิมทุกหลัก; `modePill` → `CUSTOM` | $I_G \approx 0$ → ไม่มีแรงดันตกคร่อม $R_G$ จึงไม่มีผลต่อ DC Q-point (มีผลต่ออินพุตอิมพีแดนซ์/AC เท่านั้น) — แอปยัง validate ค่า $R_G$ ตามช่วง 10–2000 kΩ |

---

## 5. Model Limits — Cutoff / Warning / Invalid Input และเหตุผลว่าทำไมต้องเตือน

| สถานการณ์ | ตัวอย่างที่ตรวจ | ผลในแอป | เหตุผลเชิงวิศวกรรม |
| :--- | :--- | :--- | :--- |
| **Cutoff** | EE07 ตั้ง $V_G = 1.5$ V (< $V_T=2$ V) | `CUTOFF`, ID=0, VDS=15 V, banner สีฟ้า | อุปกรณ์ normally-off ยังไม่เปิด channel — สมการ Square-law ให้ $I_D=0$ ตามเงื่อนไข ไม่ใช่ Q-point ขยาย |
| **Cutoff ที่ $V_{GS}$ ติดลบ** | EE07 ตั้ง $V_G = -2$ V | `CUTOFF`; จุด Q ที่ $(−2, 0)$ ยังอยู่ภายในกราฟ Transfer (แกน x ขยายไปด้านลบ) | $V_{GS} < V_T$ มาก → ยัง cutoff; กราฟต้องไม่ตัดจุด Q ตกขอบ |
| **$V_{DS} < 0$ (โหลดมากเกินไป)** | EE02 ตั้ง $V_{DD}=4$ V | `WARNING_TRIODE`, title "VDS < 0 — …", VDS=−2.000 V | สมการ Shockley ยังแก้ได้ แต่ Q อยู่นอกย่าน Saturation และ $V_{DS}$ ติดลบซึ่งขัดกับวงจรไฟเลี้ยงเดี่ยว+ตัวต้านทาน → ห้ามรายงาน `MODEL_VALID` |
| **Triode / Ohmic** | EE08 ตั้ง $R_D=6.5$ kΩ | `WARNING_TRIODE`, VDS=1.000 V < VDSsat=2.000 V | Q อยู่ในย่าน Triode ไม่เหมาะกับวงจรขยาย |
| **Forward Gate (JFET)** | EE01 ตั้ง $V_G=0.5$ V, $R_D=0.5$ kΩ | `WARNING_FORWARD_GATE` (มาก่อน triode), ID=10.125 mA | $V_{GS}>0$ ทำให้ junction forward-biased; แบบจำลอง Shockley ($I_G=0$) ไม่ครอบคลุม กระแส gate จะไม่เป็นศูนย์ |
| **อินพุตว่าง / ไม่ใช่ตัวเลข** | EE01 ลบค่า RD ทิ้ง | `INVALID_INPUT`, metrics เป็น `—`, error list ระบุ RD, `.param.is-invalid`, `.step.is-invalid`, กราฟเป็น `.plot-empty`, ปุ่ม/ป้าย preset → `CUSTOM` | ไม่มีอินพุตครบสำหรับแก้สมการ → ต้องล้างผลเดิม ไม่ให้ค่าค้างจากอินพุตก่อนหน้า |
| **อินพุตนอกช่วง** | $V_{DD}=100$ หรือ $0$; $R_G=-5$ | `INVALID_INPUT`; สไลเดอร์ถูก clamp ในช่วงปลอดภัย (0.5–30 V) แต่ช่องตัวเลขคงค่าที่พิมพ์และไฮไลต์แดง; เมื่อแก้กลับเป็นค่าถูกต้อง ผลลัพธ์จะกลับมาทันที | ป้องกันการนำค่าที่ผิด physical range ไปคำนวณ และไม่ให้สไลเดอร์กับช่องตัวเลขขัดกันเงียบ ๆ |
| **การสลับชนิด FET** | จาก EE02 (JFET Self) เปลี่ยนเป็น e-MOSFET | bias เปลี่ยนเป็น Fixed อัตโนมัติ (e-MOSFET ไม่มี Self-Bias ในตัวเลือก), ไม่ไฮไลต์ preset ใด, `CUSTOM`, ผลเป็น `CUTOFF` เพราะ $V_G=0 \le V_T$ | ตัวเลือก bias ต้องสอดคล้องกับอุปกรณ์ และ preset highlight ต้องตรงทุกพารามิเตอร์ (family + bias + 11 ค่า) |

**สรุปสถานะ 5 แบบที่แอปรายงาน**: `MODEL_VALID`, `CUTOFF`, `WARNING_TRIODE`, `WARNING_FORWARD_GATE`, `INVALID_INPUT`
โดยลำดับความสำคัญ: `INVALID_INPUT` → `CUTOFF` → (JFET) `WARNING_FORWARD_GATE` → `WARNING_TRIODE` ($V_{DS}<0$ หรือ $V_{DS}<V_{DS(sat)}$) → `MODEL_VALID`

---

## 6. การเชื่อมโยงกับ ER-01…ER-06

| ข้อ | หลักฐานในแอปและเทสต์ |
| :--- | :--- |
| **ER-01** (ผลต้องสัมพันธ์กับอินพุตปัจจุบัน) | Solver คำนวณใหม่ทุกครั้งจาก `state.params`; preset ทำหน้าที่เพียงโหลดอินพุต ไม่ได้เก็บผลลัพธ์; เทสต์ `test_sensitivity_changing_rs_updates_q_and_graphs`, `test_self_bias_rs_zero_draws_vertical_bias_line_without_nan`; ป้าย `modePill` เปลี่ยนเป็น `CUSTOM` ทันทีเมื่อค่าใดไม่ตรง preset |
| **ER-02** (ไม่ยืนยันผลเมื่อแบบจำลองไม่ครอบคลุม) | รายงาน `CUTOFF` / `WARNING_TRIODE` / `WARNING_FORWARD_GATE` / `INVALID_INPUT` พร้อมคำอธิบาย; เมื่อ invalid จะล้าง metrics และกราฟเป็นสถานะว่าง; เทสต์ `test_cutoff_case_ee07_vg_below_vt`, `test_low_vdd_ee02_plots_q_at_actual_negative_vds_not_zero`, `test_triode_warning_ee08_high_rd`, `test_forward_gate_warning_ee01`, `test_blank_required_input_becomes_invalid_and_clears_stale_result` |
| **ER-03** (หน่วยชัดเจน อ้างอิงแรงดันชัด ผลทุกส่วนมาจากอินพุตชุดเดียว) | ทุกช่องมีหน่วย V / kΩ / mA / mA/V²; นิยาม GND = 0 V, $V_{DS}=V_D-V_S$ เขียนใน UI และ Learning Summary; `renderSchematic`, `setMetrics`, `setBanner`, กราฟทั้งสอง และ `#stepsContent` รับออบเจกต์ `res` ชุดเดียวกัน |
| **ER-04** (Q บนกราฟมาจากผลจริง, Load Line ใช้ระนาบ VDS–ID) | `data-qx/data-qy` ของทั้งสองกราฟตรงกับ metrics; Drain graph วาดเส้นโหลด $V_{DS}=V_{DD}-I_D(R_D+R_S)$ และขอบ Saturation พาราโบลา; รองรับ $V_{DSQ}<0$ โดยไม่ตัดจุด Q; เทสต์ `test_all_nine_presets_exist_and_calculate_correct_values`, `test_low_vdd_ee02_plots_q_at_actual_negative_vds_not_zero`, `test_negative_vg_emos_cutoff_keeps_q_inside_transfer_plot` |
| **ER-05** (UI ช่วยเลือกวงจร ปรับค่า เห็น Q และอธิบายผลได้) | Preset 9 ปุ่ม / เลือก family+bias / ช่องตัวเลข+สไลเดอร์ / การ์ด Q-point / ผังวงจรสด / กราฟ 2 แบบ / เฉลย 6 ขั้น / แท็บ Learning Summary 5 ข้อ; เทสต์ `test_preset_combo_options_and_reset_follow_family`, `test_only_relevant_parameters_are_shown_for_each_topology`, `test_learning_tab_contains_answers_and_rg_explanation`, `test_live_schematic_has_mosfet_body_arrow_and_fixed_vg_return` |
| **ER-06** (อธิบายเหตุผลทางวิศวกรรม ไม่ใช่แค่ PASS) | ขั้นที่ 5 แสดงเช็กลิสต์การนำกระแส / Gate junction / โหมดอุปกรณ์ / Saturation พร้อมเหตุผล; Conclusion แสดง `Q(VGSQ, IDQ)` และ `VDS`; Learning Summary อธิบาย RG, normally-off, Feedback vs Self, Triode และข้อจำกัดของแบบจำลอง; เอกสารนี้แสดงการคำนวณมือและเหตุผลของทุกกรณี Warning |

---

## 7. วิธีเปิดแอปและตรวจซ้ำ (Reproduce)

### เปิดแอป

1. เปิดไฟล์ `index.html` ด้วย Microsoft Edge หรือ Google Chrome (ดับเบิลคลิกไฟล์)
2. ค่าเริ่มต้นคือ **EE01** → ต้องเห็น `MODEL_VALID`, `IDQ = 3.125 mA`, `VGSQ = -1.500 V`, `VDSQ = 8.750 V`
3. กดปุ่ม preset EE01…EE09 แล้วเทียบค่ากับตารางหัวข้อ 1
4. ทดลอง Sensitivity: เลือก EE03 → แก้ `RS` เป็น `2` → ต้องได้ `IDQ = 2.404 mA`, `VGSQ = -1.807 V`, `VDSQ = 7.789 V`, ป้าย `CUSTOM`
5. ทดลอง Model Limits: เลือก EE07 → แก้ `VG` เป็น `1.5` → `CUTOFF`; เลือก EE08 → แก้ `RD` เป็น `6.5` → `WARNING_TRIODE`
6. ทดลอง Invalid: เลือก EE01 → ลบค่า `RD` → `INVALID_INPUT`, ค่าเป็น `—`, กราฟว่าง; พิมพ์ `2` กลับมา → ผลเดิมกลับทันที

### รันเทสต์อัตโนมัติ

```bash
python -m pip install playwright
python -m unittest discover -s tests -v
```

เทสต์ใช้ Microsoft Edge ในเครื่องแบบ headless (`channel="msedge"`) และบล็อก external request ทั้งหมดเพื่อยืนยันการทำงานออฟไลน์

### รายการเทสต์ 19 รายการ (`tests/test_lab06_app.py`)

| # | Test | สิ่งที่ตรวจ |
| :---: | :--- | :--- |
| 1 | `test_all_nine_presets_exist_and_calculate_correct_values` | ปุ่ม 9 presets, ค่า ID/VGS/VDS/VG/VS/VD ตรงตาราง, สถานะ `MODEL_VALID`, preset highlight, `data-qx/qy`, ตำแหน่งจุด Q ในกราฟ, steps |
| 2 | `test_initial_state_is_ee01_valid` | ค่าเริ่มต้นเป็น EE01 และผลถูกต้อง |
| 3 | `test_sensitivity_changing_rs_updates_q_and_graphs` | EE03 เปลี่ยน RS → ค่า Q ใหม่, จุด Q เลื่อนในกราฟ, `CUSTOM` |
| 4 | `test_cutoff_case_ee07_vg_below_vt` | EE07 VG=1.5 → `CUTOFF` + โหนดถูกต้อง |
| 5 | `test_triode_warning_ee08_high_rd` | EE08 RD=6.5 → `WARNING_TRIODE`, VDS=1 V |
| 6 | `test_forward_gate_warning_ee01` | EE01 VG=0.5, RD=0.5 → `WARNING_FORWARD_GATE` |
| 7 | `test_low_vdd_ee02_plots_q_at_actual_negative_vds_not_zero` | EE02 VDD=4 → VDS=−2, Q อยู่ซ้ายของแกน VDS=0, แกน x ติดลบ, title มี "VDS < 0" |
| 8 | `test_negative_vg_emos_cutoff_keeps_q_inside_transfer_plot` | EE07 VG=−2 → Q อยู่ภายในกราฟ Transfer, bias line ชี้ตำแหน่ง Q |
| 9 | `test_self_bias_rs_zero_draws_vertical_bias_line_without_nan` | EE02 RS=0 → bias แนวตั้ง, ไม่มี NaN/Infinity |
| 10 | `test_blank_required_input_becomes_invalid_and_clears_stale_result` | ลบค่า RD → `INVALID_INPUT`, ค่าเป็น `—`, error list, กราฟว่าง, แก้ค่ากลับแล้วฟื้น |
| 11 | `test_out_of_range_inputs_are_rejected_and_sliders_do_not_silently_disagree` | VDD=100/0 → invalid, สไลเดอร์ clamp, ช่องตัวเลขยังไฮไลต์ |
| 12 | `test_rg_is_validated_and_has_no_effect_on_dc_qpoint_when_changed` | เปลี่ยน RG → Q ไม่เปลี่ยน, ข้อความ "ไม่มีผลต่อ DC Q-point", RG=−5 → invalid |
| 13 | `test_switching_family_does_not_keep_wrong_preset_highlight` | สลับ family → bias ถูกต้อง, ไม่มี preset ค้างไฮไลต์ |
| 14 | `test_preset_combo_options_and_reset_follow_family` | ตัวเลือก bias ของแต่ละ family, ปุ่ม Reset, e-MOSFET ไม่มี Self-Bias |
| 15 | `test_only_relevant_parameters_are_shown_for_each_topology` | แสดง/ซ่อนช่องพารามิเตอร์ตาม topology |
| 16 | `test_learning_tab_contains_answers_and_rg_explanation` | แท็บ Learning Summary มีเนื้อหาครบ + สลับแท็บได้ |
| 17 | `test_live_schematic_has_mosfet_body_arrow_and_fixed_vg_return` | ผังวงจร MOSFET มี body arrow, Fixed Bias มีเส้นต่อกลับ VG, ไม่มี NaN ทุก preset |
| 18 | `test_graph_axis_titles_use_tspan_and_stay_in_place` | หัวแกนกราฟใช้ `<tspan>` ไม่มี `<sub>` ใน SVG, ข้อความ/ตำแหน่ง/การหมุนถูกต้อง |
| 19 | `test_app_is_self_contained_and_offline` | ไม่มี external request/asset, มี CSS ฝังในไฟล์, สถานะเริ่มต้นถูกต้อง |

---

## 8. ข้อจำกัดของแบบจำลองและงานต่อยอด

- แบบจำลองเป็น DC อุดมคติ: $I_G = 0$, ไม่คิด Early effect (channel-length modulation), subthreshold conduction, mobility degradation, leakage, capacitance parasitic และความคลาดเคลื่อนของอุปกรณ์
- ยังไม่มีการจำลอง SPICE หรือการวัดจริงบนเบรดบอร์ด — ตัวเลขจากแอปใช้เพื่อการเรียนการสอนและตรวจสอบสมการเบื้องต้น
- ค่าที่แก้ได้ต้องอยู่ในช่วงที่กำหนด (`VDD` 0.5–30 V, `RD` 0.1–10 kΩ, `RG` 10–2000 kΩ ฯลฯ) และ Q-point ที่รายงานเป็น `MODEL_VALID` ต้องอยู่ในย่าน Saturation ตามเงื่อนไขที่แสดงในขั้นที่ 5 เท่านั้น
