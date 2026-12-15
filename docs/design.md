# Lab 05 — JFET Analyzer Design

Design reviewed and approved by me.  
เหตุผลที่ฉันอนุมัติแบบนี้: ฉันอยากได้โครงสร้างที่แยกส่วนคำนวณกับส่วนตรวจ input ออกจากกันชัด ๆ จะได้เช็กสมการได้ง่าย และขอบเขตพอดีกับงาน Lab 5 (N-channel JFET transfer + self-bias) ที่ต้องทำให้เสร็จในคาบเดียว

## 1) Problem Statement

ฉันต้องการโปรแกรม Python สำหรับช่วยคำนวณวงจร N-channel JFET แบบ DC โดยรับค่าพารามิเตอร์ของอุปกรณ์และวงจร แล้วคำนวณกราฟ Transfer Characteristic (`ID` เทียบ `VGS`) กับจุดทำงาน Self-Bias (`IDQ, VGSQ, VDSQ`) ให้ดูง่าย มีหน่วยชัด และบอกเตือนเมื่อคำตอบอยู่นอกช่วงที่โมเดลใช้ได้ เพื่อให้ฉันเอาไปเทียบกับการคำนวณมือได้

## 2) Scope

### In scope
- N-channel JFET 1 ตัว (DC)
- สมการ Shockley: `ID = IDSS * (1 - VGS/VP)^2` ใช้ช่วง `VP <= VGS <= 0`
- การวิเคราะห์ self-bias: `VG ~ 0`, `VGS = -ID*RS`, `VDS = VDD - ID*(RD + RS)`
- โปรแกรม Python แบบ CLI/script ที่รันซ้ำได้ และสร้างกราฟ transfer curve
- มี validation และ warning ตามขอบเขตโมเดล

### Out of scope
- AC small-signal/gain, frequency response
- MOSFET/BJT
- เว็บแอป/Flask/GUI
- ngspice/SPICE
- unit test framework แบบเต็ม (คาบนี้ใช้ manual validation ใน `docs/validation.md`)

## 3) Functional Requirements (FR)

- **FR-01 Transfer calculation:** โปรแกรมรับ `IDSS (mA)`, `VP (V, ค่าลบ)`, และค่า `VGS (V)` แล้วคำนวณ `ID (mA)` ด้วย Shockley เฉพาะช่วง `VP <= VGS <= 0`; ถ้า `VGS <= VP` ให้ได้ cutoff (`ID = 0`); ถ้า `VGS > 0` ต้องแจ้งว่าอยู่นอกขอบเขต
- **FR-02 Transfer curve output:** โปรแกรมสร้างข้อมูลสำหรับพล็อตกราฟ `ID (mA)` vs `VGS (V)` พร้อมชื่อแกนและหน่วย และเซฟรูปไว้ที่ `outputs/transfer_curve.png`
- **FR-03 Self-bias Q-point solver:** โปรแกรมรับ `VDD (V), RD (kOhm), RS (kOhm), IDSS (mA), VP (V)` แล้วคำนวณ `IDQ, VGSQ, VDSQ` โดยใช้ `VGS = -ID*RS` ร่วมกับ Shockley และเลือกเฉพาะคำตอบที่อยู่ในช่วง `VP <= VGS <= 0`
- **FR-04 Operating region check & warnings:** โปรแกรมตรวจเงื่อนไข saturation `VDS >= VGS - VP` (N-channel) แล้วแสดงสถานะ `VALID_SATURATION` หรือ `WARNING_MODEL_NOT_APPLICABLE` พร้อมค่าที่คำนวณได้ (ไม่ฟ้องว่า valid ถ้าไม่ผ่านเงื่อนไข)
- **FR-05 Reproducible run:** โปรแกรมต้องมีคำสั่งรันชัดเจน และผลลัพธ์เอาไปใส่ใน `docs/validation.md` ได้

## 4) Non-Functional Requirements (NFR)

- **NFR-01 หน่วยชัดเจน:** ทุก input/output ต้องระบุหน่วยชัดเจน ใช้ระบบ `mA, kOhm, V` ให้เหมือนกันทั้งโปรแกรม (`mA * kOhm = V`)
- **NFR-02 กัน input พลาด:** ถ้าใส่ค่าผิดพื้นฐาน เช่น `IDSS <= 0`, `VP >= 0`, `RD < 0`, `RS <= 0` โปรแกรมต้องไม่พังและต้องบอก error/warning ให้เข้าใจ
- **NFR-03 ตรวจย้อนกลับได้:** ผลลัพธ์ต้องเอาไปเทียบกับการคำนวณมือจากสมการในใบงานได้ และมีบันทึกใน `docs/validation.md`

## 5) Acceptance Criteria

- **AC-01 (J1):** `IDSS=8 mA, VP=-4 V, VGS=0 V` ต้องได้ `ID = 8.0 mA`
- **AC-02 (J2):** `IDSS=8 mA, VP=-4 V, VGS=-4 V` ต้องได้ `ID` ใกล้ `0 mA` (cutoff boundary)
- **AC-03 (J3):** `IDSS=8 mA, VP=-4 V, VGS=-2 V` ต้องได้ `ID = 2.0 mA`
- **AC-04 (J4 valid Q-point):** `VDD=15 V, RD=2 kOhm, RS=1 kOhm, IDSS=8 mA, VP=-4 V` ต้องได้ Q-point ที่สอดคล้องกับ `VGS = -ID*RS` และผ่าน `VDS >= VGS - VP` (สถานะ valid)
- **AC-05 (J5 warning):** เปลี่ยนจาก J4 เป็น `VDD=6 V` (ที่เหลือเท่าเดิม) ถ้าไม่ผ่านเงื่อนไข saturation โปรแกรมต้องแสดง warning/model-not-applicable
- **AC-06 (invalid input):** ถ้า `VP >= 0` หรือ `VGS > 0` โปรแกรมต้องแจ้ง validation/warning ที่เหมาะสม และไม่คำนวณต่อแบบผิดเงื่อนไข

## 6) Input / Output Contract

### Input contract
| Name | Meaning | Unit | Allowed range / rule |
|---|---|---:|---|
| `IDSS` | Drain current at `VGS=0` | mA | `> 0` |
| `VP` | Pinch-off voltage (N-channel ตาม convention ใน lab นี้) | V | `< 0` |
| `VGS` | Gate-source voltage | V | ช่วงโมเดล `VP <= VGS <= 0`; ถ้า `< VP` เป็น cutoff; ถ้า `> 0` นอกขอบเขต |
| `VDD` | Drain supply voltage (self-bias) | V | `> 0` |
| `RD` | Drain resistor | kOhm | `>= 0` |
| `RS` | Source resistor | kOhm | `> 0` (สำหรับ self-bias ในงานนี้) |

**หน่วยที่ใช้ (fix ไว้):** `mA, kOhm, V` ทั้งระบบ ไม่ผสมหน่วย SI ถ้าไม่ได้แปลง

### Output contract
| Output | Unit/Type | Description |
|---|---|---|
| Transfer table/samples | V, mA | รายการ `VGS -> ID` สำหรับกราฟ/ตาราง |
| Transfer plot | PNG | กราฟ `ID (mA)` vs `VGS (V)` ที่ `outputs/transfer_curve.png` |
| `IDQ` | mA | กระแส drain ที่ Q-point |
| `VGSQ` | V | แรงดัน gate-source ที่ Q-point |
| `VDSQ` | V | แรงดัน drain-source ที่ Q-point |
| `status` | string | `VALID_SATURATION`, `CUTOFF`, `INVALID_INPUT`, `WARNING_MODEL_NOT_APPLICABLE` |
| `message` | string | ข้อความอธิบายสั้น ๆ |

## 7) Architecture / Data Flow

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

### หน้าที่ของแต่ละส่วน (module)
- `src/jfet_model.py`: คำนวณ `ID` จาก Shockley และสร้างชุดข้อมูล transfer curve
- `src/self_bias.py`: หาค่า Q-point ของ self-bias เลือกรากที่ถูกต้องทางฟิสิกส์ และเช็ก saturation
- `src/main.py`: เป็น CLI รับ input เรียกฟังก์ชันคำนวณ แสดงผล และสร้างกราฟ
- `docs/validation.md`: เก็บผลเทียบการคำนวณมือกับผลจากโปรแกรม

## 8) Design Notes / Risks

- ตอนแก้สมการ self-bias จะได้ 2 ราก ต้องเลือกเฉพาะรากที่ `VP <= VGS <= 0`
- ต้องระวังหน่วยให้เป็น `mA, kOhm, V` ตลอด
- เคส `VDD` ต่ำอาจคำนวณจุดตัดได้ แต่ไม่ผ่าน saturation จึงต้องเตือน

## 9) Approval

Design reviewed and approved by me.  
ฉันตรวจแล้วว่าแบบนี้ทำได้จริงในคาบนี้ และพอเอาไปเขียนโค้ด/ตรวจคำตอบตามโจทย์ได้ครบ
