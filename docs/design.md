# Lab 05 — JFET Analyzer Design

Design reviewed and approved by me.  
เหตุผลที่อนุมัติ: แบบนี้แยก validation, transfer model, และ self-bias solver ชัดเจน ทำให้ตรวจสมการและหน่วยได้ง่าย ตรงกับโจทย์ Lab 5 (N-channel JFET transfer + self-bias) และไม่เกินขอบเขต 1 คาบ

## 1) Problem Statement

นักศึกษา/ผู้สอนวิชา Engineering Electronics ต้องการเครื่องมือสำหรับตรวจการคำนวณ N-channel JFET แบบ DC โดยรับพารามิเตอร์อุปกรณ์และวงจร แล้วคำนวณ Transfer Characteristic (`ID` vs `VGS`) รวมถึงหาจุดทำงาน Self-Bias (`IDQ, VGSQ, VDSQ`) อย่างโปร่งใสพร้อมหน่วยและการตรวจช่วงการทำงาน เพื่อช่วยลดความผิดพลาดจากการแทนค่า การผสมหน่วย และการเลือกคำตอบที่ไม่อยู่ในช่วงทางฟิสิกส์

## 2) Scope

### In scope
- N-channel JFET เดี่ยว (DC)
- Shockley transfer characteristic: `ID = IDSS * (1 - VGS/VP)^2` ในช่วง `VP <= VGS <= 0`
- Self-bias DC analysis: `VG ~ 0`, `VGS = -ID*RS`, `VDS = VDD - ID*(RD + RS)`
- Python CLI/script ที่รันซ้ำได้ และสร้างกราฟ transfer curve
- Validation + warnings ตามขอบเขตโมเดล

### Out of scope
- AC small-signal/gain, frequency response
- MOSFET/BJT analysis
- Web app/Flask/GUI
- ngspice/SPICE netlist simulation
- Automated unit test framework (ใช้ manual validation cases ใน lab นี้)

## 3) Functional Requirements (FR)

- **FR-01 Transfer calculation:** โปรแกรมรับ `IDSS (mA)`, `VP (V, negative)`, และช่วง/ค่า `VGS (V)` แล้วคำนวณ `ID (mA)` ด้วย Shockley equation เฉพาะช่วง valid (`VP <= VGS <= 0`) โดย `VGS <= VP` ให้ผลเป็น cutoff (`ID = 0`) และ `VGS > 0` ต้องถูกปฏิเสธ/เตือนว่าอยู่นอกขอบเขต
- **FR-02 Transfer curve output:** โปรแกรมสร้างชุดข้อมูล transfer curve และพล็อตกราฟ `ID (mA)` vs `VGS (V)` พร้อมชื่อแกนและหน่วย และบันทึกเป็นไฟล์ภาพใน `outputs/transfer_curve.png`
- **FR-03 Self-bias Q-point solver:** โปรแกรมรับ `VDD (V), RD (kOhm), RS (kOhm), IDSS (mA), VP (V)` แล้วคำนวณ `IDQ, VGSQ, VDSQ` โดยใช้ `VGS = -ID*RS` ร่วมกับ Shockley model และเลือกเฉพาะคำตอบที่อยู่ในช่วง `VP <= VGS <= 0`
- **FR-04 Operating region check & warnings:** โปรแกรมตรวจเงื่อนไข saturation `VDS >= VGS - VP` (สำหรับ N-channel) และแสดงสถานะ `VALID_SATURATION` หรือ `WARNING_MODEL_NOT_APPLICABLE` พร้อมค่าที่คำนวณได้ (ไม่รายงานเป็นผลสำเร็จหลอกเมื่อไม่ผ่านเงื่อนไข)
- **FR-05 Reproducible run:** โปรแกรมมีคำสั่งรันชัดเจน (CLI) และแสดงผลสรุปเป็นข้อความ/ตารางที่คัดลอกไปใส่ `docs/validation.md` ได้

## 4) Non-Functional Requirements (NFR)

- **NFR-01 Clarity of units:** ทุก input/output ต้องระบุหน่วยชัดเจน (mA, kOhm, V) และคำนวณแบบสอดคล้องกัน (ใช้ความสัมพันธ์ `mA * kOhm = V`)
- **NFR-02 Robust validation:** โปรแกรมต้องไม่ crash จาก input พื้นฐานที่ผิด (เช่น `IDSS <= 0`, `VP >= 0`, `RD < 0`, `RS < 0`) และต้องให้ข้อความ error/warning ที่เข้าใจง่าย
- **NFR-03 Traceability:** ผลลัพธ์ต้องตรวจสอบย้อนกลับได้ด้วยสมการจากใบงาน และมีเคส validation บันทึกไว้ใน `docs/validation.md`

## 5) Acceptance Criteria

- **AC-01 (J1):** เมื่อ `IDSS=8 mA, VP=-4 V, VGS=0 V` โปรแกรมต้องได้ `ID = 8.0 mA`
- **AC-02 (J2):** เมื่อ `IDSS=8 mA, VP=-4 V, VGS=-4 V` โปรแกรมต้องได้ `ID` เข้าใกล้ `0 mA` (cutoff boundary)
- **AC-03 (J3):** เมื่อ `IDSS=8 mA, VP=-4 V, VGS=-2 V` โปรแกรมต้องได้ `ID = 2.0 mA` (จาก Shockley equation)
- **AC-04 (J4 valid Q-point):** เมื่อ `VDD=15 V, RD=2 kOhm, RS=1 kOhm, IDSS=8 mA, VP=-4 V` โปรแกรมต้องได้ Q-point ที่สอดคล้องกับ `VGS = -ID*RS` และผ่านเงื่อนไข `VDS >= VGS - VP` พร้อมรายงานสถานะ valid
- **AC-05 (J5 warning):** เมื่อเปลี่ยนจาก J4 เป็น `VDD=6 V` (ค่าอื่นคงเดิม) โปรแกรมต้องตรวจเงื่อนไข saturation และแสดง warning/model-not-applicable หากไม่ผ่าน (ไม่แสดงเป็น valid Q-point)
- **AC-06 (invalid input):** เมื่อ `VP >= 0` หรือ `VGS > 0` (นอกขอบเขตที่กำหนด) โปรแกรมต้องแสดงข้อความ validation/warning ที่เหมาะสมและไม่คำนวณต่อแบบผิดเงื่อนไข

## 6) Input / Output Contract

### Input contract
| Name | Meaning | Unit | Allowed range / rule |
|---|---|---:|---|
| `IDSS` | Drain current at `VGS=0` | mA | `> 0` |
| `VP` | Pinch-off voltage (N-channel convention in this lab) | V | `< 0` |
| `VGS` | Gate-source voltage (single point / sweep range) | V | Valid model range `VP <= VGS <= 0`; `VGS < VP` => cutoff; `VGS > 0` => out of scope |
| `VDD` | Drain supply voltage (self-bias) | V | `> 0` |
| `RD` | Drain resistor | kOhm | `>= 0` |
| `RS` | Source resistor | kOhm | `> 0` (for self-bias calculation in this lab) |

**Unit system (fixed):** ใช้ `mA, kOhm, V` ทั้งระบบ ห้ามผสม SI โดยไม่แปลง

### Output contract
| Output | Unit/Type | Description |
|---|---|---|
| Transfer table/samples | V, mA | รายการค่า `VGS -> ID` สำหรับกราฟ/ตาราง |
| Transfer plot | PNG | กราฟ `ID (mA)` vs `VGS (V)` บันทึกที่ `outputs/transfer_curve.png` |
| `IDQ` | mA | Drain current at Q-point |
| `VGSQ` | V | Gate-source voltage at Q-point |
| `VDSQ` | V | Drain-source voltage at Q-point |
| `status` | string | `VALID_SATURATION`, `CUTOFF`, `INVALID_INPUT`, `WARNING_MODEL_NOT_APPLICABLE` |
| `message` | string | เหตุผลสั้น ๆ สำหรับผู้ใช้ |

## 7) Architecture / Data Flow (textual)

```mermaid
flowchart LR
    A[User Inputs\nIDSS, VP, VGS / VDD, RD, RS] --> B[Validate Inputs & Units\ncheck ranges, sign, scope]
    B -->|invalid| E[Result + Message\nINVALID_INPUT / OUT_OF_SCOPE]
    B -->|valid| C[Transfer Model\nShockley equation\nVP <= VGS <= 0]
    B -->|valid| D[Self-Bias Solver\nVGS = -ID*RS\nfind physical root]
    C --> F[Transfer Samples/Table]
    F --> G[Plot ID-VGS\noutputs/transfer_curve.png]
    D --> H[Region Check\nVDS >= VGS - VP]
    H --> I[Q-point Result\nIDQ, VGSQ, VDSQ, Status]
    G --> J[Student Verify]
    I --> J[Student Verify\nmanual equations + validation.md]
```

### Module responsibilities
- `src/jfet_model.py`: รับพารามิเตอร์ JFET และคำนวณ `ID` รายจุด/สร้างชุดข้อมูล transfer curve (ไม่จัดการ CLI)
- `src/self_bias.py`: แก้ Q-point self-bias, เลือกรากที่ valid ทางฟิสิกส์, ตรวจ saturation และคืนสถานะ
- `src/main.py` (CLI entry): รับ input, เรียก validation/model/solver, แสดงผล และสร้างกราฟ
- `docs/validation.md`: บันทึกผลคำนวณอ้างอิงเทียบผลโปรแกรม

## 8) Design Notes / Risks

- สมการกำลังสองจาก Shockley + self-bias ให้ 2 ราก ต้องเลือกเฉพาะรากที่ `VP <= VGS <= 0`
- หน่วยต้องคงที่เป็น mA, kOhm, V เพื่อหลีกเลี่ยงการคูณผิดสเกล
- กรณี `VDD` ต่ำอาจทำให้ `VDS` ไม่ถึงเงื่อนไข saturation แม้คำนวณจุดตัดสมการได้ ต้องเตือน

## 9) Approval

Design reviewed and approved by me. (Student decision)  
อนุมัติให้เริ่ม implement เฉพาะ Transfer Model ก่อน แล้วค่อยเพิ่ม Self-Bias Solver และทำ validation ตาม AC
