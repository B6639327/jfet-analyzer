# Software Design Specification — jfet-analyzer

## 1. Problem Statement
นักศึกษาวิศวกรรมไฟฟ้าต้องการเครื่องมือ Python ที่ตรวจสอบได้สำหรับวิเคราะห์ DC Transfer Characteristic และจุดทำงาน Self-Bias ของ N-channel JFET ตามแบบจำลอง Shockley โปรแกรมต้องจัดการหน่วยให้สอดคล้องกันทั้งระบบ เลือกรากคำตอบที่เป็นไปได้ทางฟิสิกส์ และแจ้งเตือนอย่างชัดเจนเมื่อวงจรไม่ได้อยู่ในบริเวณ Saturation ซึ่งแบบจำลองไม่ครอบคลุม

## 2. ขอบเขต (Scope) และ Out-of-Scope
- **In scope:** N-channel JFET หนึ่งชนิด, DC Transfer Characteristic, DC Self-Bias, การตรวจบริเวณการทำงาน, กราฟ PNG
- **Out-of-Scope:** P-channel JFET, MOSFET, Small-Signal/AC Analysis, Web UI/Flask, SPICE และ Unit Test Framework (ไม่บังคับในใบงาน)

## 3. Functional Requirements (FR)
- **FR-01 (Input Validation):** รับ $I_{DSS}$ (mA), $V_P$ (V), $V_{GS}$ (V), $V_{DD}$ (V), $R_D$ (kΩ), $R_S$ (kΩ) และตรวจ $I_{DSS} > 0$, $V_P < 0$, $V_{DD} > 0$, $R_D \ge 0$, $R_S > 0$; ถ้าผิดให้แจ้ง `ValueError` พร้อมชื่อพารามิเตอร์และหยุดคำนวณ
- **FR-02 (Transfer Characteristic Model & Plot):** คำนวณ $I_D = I_{DSS}(1 - V_{GS}/V_P)^2$ ในช่วง $V_P \le V_{GS} \le 0$; คืน $0$ mA เมื่อ $V_{GS} \le V_P$ (Cutoff); ปฏิเสธเมื่อ $V_{GS} > 0$; สร้างกราฟ $I_D$ (mA) vs $V_{GS}$ (V) ที่มีชื่อแกนและหน่วยครบ และบันทึกเป็น `outputs/transfer_curve.png`
- **FR-03 (Self-Bias Q-Point Solver):** แก้สมการร่วมระหว่าง Shockley กับเส้นโหลด $V_{GS} = -I_D R_S$ ด้วย Bisection บนช่วง $[V_P, 0]$ แล้วคืน $I_{DQ}$ (mA), $V_{GSQ}$ (V), $V_{DSQ} = V_{DD} - I_{DQ}(R_D + R_S)$ (V)
- **FR-04 (Operating Region Check):** ตรวจ $V_{DSQ} \ge V_{GSQ} - V_P$; ถ้าไม่ผ่านต้องรายงาน `WARNING: Model not applicable` และไม่นำเสนอค่าเป็น Q-point ที่เชื่อถือได้

## 4. Non-Functional Requirements (NFR)
- **NFR-01 (Consistent Engineering Units):** ทุกอินพุต เอาต์พุต ตาราง และแกนกราฟใช้ระบบเดียวกันคือ **mA, kΩ, V** (เพราะ $1\,\text{mA} \times 1\,\text{k}\Omega = 1\,\text{V}$) และทุกค่าที่พิมพ์ต้องมีหน่วยกำกับ
- **NFR-02 (No False Success):** ต้องไม่รายงานผลสำเร็จเมื่ออินพุตผิดหรือเงื่อนไข Saturation ไม่ผ่าน; Error ต้องแยกจาก Warning ของแบบจำลอง
- **NFR-03 (Modularity & Simplicity):** แยกความรับผิดชอบเป็น `jfet_model.py` (Shockley + กราฟ) และ `self_bias.py` (Q-point + ตรวจ Region) ใช้เฉพาะ Python Standard Library และ `matplotlib`

## 5. Input / Output Contract

| Parameter | Symbol | Unit | Valid Domain | Description |
| :--- | :---: | :---: | :---: | :--- |
| Saturation Drain Current | `IDSS` | mA | `IDSS > 0` | กระแสเดรนสูงสุดเมื่อ $V_{GS} = 0$ V |
| Pinch-off Voltage | `VP` | V | `VP < 0` | แรงดันคัตออฟของ N-channel JFET |
| Query Gate-Source Voltage | `VGS` | V | `VP <= VGS <= 0` | จุดทดสอบบน Transfer Curve |
| Drain Supply Voltage | `VDD` | V | `VDD > 0` | แรงดันแหล่งจ่าย DC |
| Drain Resistor | `RD` | kΩ | `RD >= 0` | ตัวต้านทานขา Drain |
| Source Resistor | `RS` | kΩ | `RS > 0` | ตัวต้านทานขา Source สำหรับ Self-Bias |

| Output | Symbol | Unit | เงื่อนไข |
| :--- | :---: | :---: | :--- |
| Drain Current | `ID` / `IDQ` | mA | 0 ถึง `IDSS` |
| Gate-Source Voltage | `VGSQ` | V | `VP <= VGSQ <= 0` |
| Drain-Source Voltage | `VDSQ` | V | อาจติดลบได้ในกรณีโมเดลใช้ไม่ได้ |
| Region Status | — | — | `CUTOFF` / `ACTIVE_SATURATION` / `VALID_SATURATION` / `WARNING_NOT_IN_SATURATION` |
| Error | — | — | `ValueError` เมื่อพารามิเตอร์อยู่นอกขอบเขต |

## 6. Acceptance Criteria (AC)
- **AC-01 (Zero Bias Max Current):** $I_{DSS}=8$ mA, $V_P=-4$ V, $V_{GS}=0$ V → $I_D = 8.000$ mA, สถานะ ACTIVE
- **AC-02 (Cutoff Condition):** $V_{GS} = V_P = -4$ V → $I_D = 0.000$ mA, สถานะ CUTOFF
- **AC-03 (Midpoint Transfer):** $V_{GS} = -2$ V → $I_D = 2.000$ mA
- **AC-04 (Valid Self-Bias Q-Point):** $V_{DD}=15$ V, $R_D=2$ kΩ, $R_S=1$ kΩ → $I_{DQ}=2.000$ mA, $V_{GSQ}=-2.000$ V, $V_{DSQ}=9.000$ V, สถานะ Saturation ผ่าน
- **AC-05 (Low VDD Warning):** $V_{DD}=6$ V (ค่าอื่นเหมือน AC-04) → $V_{DSQ}=0.000$ V $< V_{GSQ}-V_P = 2.000$ V → ต้องแสดง WARNING
- **AC-06 (Invalid Parameter Rejection):** $V_P \ge 0$, $V_{GS} > 0$ หรือ $R_S = 0$ → ต้องได้ `ValueError` และไม่คืนค่าคำนวณ

## 7. Architecture & Data Flow Diagram

```mermaid
flowchart LR
    A[User Inputs<br/>IDSS, VP, VGS, VDD, RD, RS] --> B[Validate<br/>Units and Ranges]
    B -->|Invalid| E[ValueError<br/>Abort Calculation]
    B -->|Valid| C[jfet_model.py<br/>Shockley ID vs VGS]
    B -->|Valid| D[self_bias.py<br/>Bisection Solver]
    C --> F[outputs/transfer_curve.png<br/>Labeled Plot]
    D --> G{VDSQ >= VGSQ - VP ?}
    G -->|Yes| H[Valid Q-Point<br/>IDQ, VGSQ, VDSQ]
    G -->|No| W[WARNING<br/>Model Not Applicable]
```

**หน้าที่ของแต่ละโมดูล**
- `src/jfet_model.py::shockley_drain_current` — รับ $V_{GS}, I_{DSS}, V_P$ คืน $(I_D\text{ mA}, \text{status})$
- `src/jfet_model.py::generate_transfer_curve` — รับ $I_{DSS}, V_P, N$ คืนลิสต์ $V_{GS}$ และ $I_D$
- `src/jfet_model.py::plot_transfer_curve` — รับค่าอุปกรณ์และ Q-point (ถ้ามี) คืน path ของ PNG
- `src/self_bias.py::solve_self_bias` — รับ $V_{DD}, R_D, R_S, I_{DSS}, V_P$ คืน dict ของ Q-point + สถานะ
- `src/self_bias.py::print_analysis_report` — พิมพ์รายงานพร้อมหน่วยและ Warning

> **Design reviewed and approved by me:** ตรวจแล้วว่าโครงสร้างแยกหน้าที่ระหว่าง `jfet_model.py` (สมการ Shockley และกราฟ) กับ `self_bias.py` (จุดตัดเส้นโหลด + ตรวจ Saturation) สอดคล้องกับ AC-01 ถึง AC-06, หน่วย mA/kΩ/V ถูกใช้ตลอด และไม่มีการพึ่งพาไลบรารีเกินความจำเป็นของ Lab 05
