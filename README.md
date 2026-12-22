# JFET / FET Bias & Q-Point Analyzer

โปรเจกต์นี้พัฒนาต่อจาก Lab 5 (JFET self-bias) เป็น **Lab 06: FET Bias & Q-Point Analyzer** สำหรับวิชา ENG29 2121 Computer Programming for Electrical Engineers.

## สิ่งที่ระบบรองรับ (Lab 06)
- อุปกรณ์ N-channel: **JFET, d-MOSFET, e-MOSFET**
- วงจรไบอัส EE01–EE09:
  - JFET: Fixed / Self-Bias / Voltage-Divider
  - d-MOSFET: Fixed / Self-Bias / Voltage-Divider
  - e-MOSFET: Fixed / Voltage-Divider / Drain-to-Gate Feedback
- คำนวณและแสดงผล: `IDQ, VGSQ, VDSQ, VG, VS, VD`
- แสดงสถานะโมเดล: `VALID_SATURATION`, `CUTOFF`, `WARNING_MODEL_NOT_APPLICABLE`, `NO_PHYSICAL_ROOT` ฯลฯ
- กราฟ:
  - Transfer Characteristic + Bias line/relation (แกน `VGS-ID`) พร้อมจุด Q
  - DC Drain Load Line (แกน `VDS-ID`) พร้อมจุด Q
- มีตารางอ้างอิงชุดค่าตัวอย่าง EE01–EE09 สำหรับกรอกตรวจสอบ (ไม่เติมค่าอัตโนมัติ)

## วิธีเปิดใช้งาน (Web UI)
1. เปิดไฟล์ `index.html` (ที่ root ของ repo) ด้วยเว็บเบราว์เซอร์ (ดับเบิลคลิกได้)
   - หรือเปิดผ่าน GitHub Pages: `https://piyarat06.github.io/jfet-analyzer/` (เมื่อเปิด Pages ที่ branch `main` folder `/(root)`)
2. เลือกชนิด FET และวงจรไบอัส (EE01–EE09)
3. กรอกพารามิเตอร์ตามชุดค่าตัวอย่าง/ค่าที่ต้องการตรวจ แล้วกด **คำนวณ / อัปเดตกราฟ**
4. ดูผล Q-point, สถานะโมเดล, และกราฟทั้งสอง

> ไม่ต้องติดตั้ง server หรือ library เพิ่มสำหรับหน้าเว็บ (ใช้ HTML/CSS/JS แบบ static)

## สมการที่ใช้
- JFET / d-MOSFET (Shockley): `ID = IDSS * (1 - VGS/VP)^2`
  - JFET (N-channel): ใช้ช่วง `VP <= VGS <= 0` ตามโมเดล Shockley
  - d-MOSFET: รองรับ `VGS` เป็นบวกได้ (depletion mode)
- e-MOSFET: `ID = K * (VGS - VT)^2` เมื่อ `VGS > VT`, และ `ID = 0` เมื่อ `VGS <= VT` (cutoff)
- DC load line: `VDS = VDD - ID*(RD + RS)`
- เงื่อนไข saturation (ideal): `VDS >= VGS - VP` (JFET/d-MOSFET), `VDS >= VGS - VT` (e-MOSFET)

## โครงสร้างโปรเจกต์
```text
jfet-analyzer/
├─ README.md
├─ index.html             # Web UI หลักสำหรับ Lab 06 (root สำหรับ GitHub Pages)
├─ web/
│  └─ README.md           # เอกสารเดิมจาก Lab 5
├─ src/                   # โค้ด Python เดิมจาก Lab 5 (CLI/คำนวณ JFET)
├─ docs/                  # เอกสารประกอบเดิม
└─ outputs/
```

## หมายเหตุ
- โมเดลเป็น DC ideal เบื้องต้น (สมมติ `IG ≈ 0`)
- ควรตรวจ operating region ทุกครั้ง หากผลไม่ผ่านเงื่อนไข saturation ระบบจะแสดง warning
- ค่าใน UI ใช้หน่วย: `V, kΩ, mA, mA/V²`
