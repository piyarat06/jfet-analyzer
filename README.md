# JFET Analyzer (Lab 05)

โปรแกรม Python สำหรับวิเคราะห์ **N-channel JFET (DC)** ตามใบงาน Lab 05:
- คำนวณ Transfer Characteristic ด้วย Shockley equation
- พล็อตกราฟ `ID (mA)` vs `VGS (V)`
- คำนวณจุดทำงาน Self-Bias (`IDQ, VGSQ, VDSQ`)
- ตรวจช่วงใช้งานของโมเดลและแจ้ง warning เมื่ออยู่นอกเงื่อนไข saturation

## ขอบเขต (Lab scope)
- N-channel JFET, DC analysis
- Shockley model: `ID = IDSS * (1 - VGS/VP)^2` สำหรับ `VP <= VGS <= 0` (โดย `VP < 0`)
- `VGS <= VP` ถือเป็น cutoff (`ID ~ 0`)
- `VGS > 0` อยู่นอกขอบเขตของ lab นี้ (โปรแกรมจะปฏิเสธ/แจ้ง error)
- Self-bias: `VGS = -ID*RS`, `VDS = VDD - ID*(RD+RS)`, ตรวจ `VDS >= VGS - VP`

## โครงสร้างโปรเจกต์
```text
jfet-analyzer/
├── README.md
├── src/
│   ├── jfet_model.py    # Shockley transfer model + curve samples
│   ├── self_bias.py     # Self-bias Q-point solver + saturation check
│   └── main.py          # CLI entry point
├── docs/
│   ├── ideas.md         # Before AI + AI review
│   ├── design.md        # Requirements, contract, architecture
│   └── validation.md    # Manual validation cases
└── outputs/
    └── transfer_curve.png
```

## Requirements
- Python 3.10+ (ทดสอบด้วย Python 3.14)
- `matplotlib` สำหรับพล็อตกราฟ

ตรวจสอบ:
```powershell
py -3 --version
py -3 -c "import matplotlib; print(matplotlib.__version__)"
```

ติดตั้ง matplotlib (ถ้ายังไม่มี):
```powershell
py -3 -m pip install matplotlib
```

## วิธีรัน

### 1) Transfer curve (สร้างกราฟ)
```powershell
py -3 src/main.py transfer --idss 8 --vp -4 --out outputs/transfer_curve.png
```

ตัวอย่างผลลัพธ์ (ย่อ):
```text
Check: VGS=0 V -> ID=8 mA (VALID_SHOCKLEY)
Check: VGS=-2 V -> ID=2 mA (VALID_SHOCKLEY)
Check: VGS=-4 V -> ID=0 mA (CUTOFF)
Plot saved: outputs\transfer_curve.png
```

### 2) Self-bias Q-point (กรณีปกติ J4)
```powershell
py -3 src/main.py self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
```

ตัวอย่างผลลัพธ์:
```text
Status: VALID_SATURATION
IDQ = 2 mA
VGSQ = -2 V
VDSQ = 9 V
Saturation limit (VGS-VP) = 2 V
Check VDS >= VGS-VP ? True
```

### 3) Self-bias กรณีเตือนโมเดล (J5)
```powershell
py -3 src/main.py self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
```

ตัวอย่างผลลัพธ์:
```text
Status: WARNING_MODEL_NOT_APPLICABLE
Message: Q-point satisfies Shockley/self-bias equations but fails saturation condition (VDS=0V < VGS-VP=2V).
```

## หมายเหตุเรื่องหน่วย
โปรเจกต์นี้ใช้หน่วยคงที่: `mA, kOhm, V`  
ดังนั้น `ID(mA) * R(kOhm) = V` (ไม่ต้องแปลงเป็น SI ในโค้ดหลัก)

## เอกสารประกอบ
- `docs/ideas.md` — แนวคิดก่อนใช้ AI และผลทบทวนจาก AI
- `docs/design.md` — Requirements, Data contract, Architecture, Design approval
- `docs/validation.md` — ตารางตรวจสอบ J1/J3/J4/J5 และการคำนวณอ้างอิง
