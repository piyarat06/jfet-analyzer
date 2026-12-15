# Validation (Manual + Program Output)

ระบบหน่วยที่ใช้: `mA, kOhm, V` (ดังนั้น `mA * kOhm = V`)

## A. Transfer Characteristic checks (Shockley)

สมการ: `ID = IDSS * (1 - VGS/VP)^2` สำหรับ `VP <= VGS <= 0`, และ `VP < 0` (N-channel)

### Manual reference (J1)
- Input: `IDSS=8 mA, VP=-4 V, VGS=0 V`
- แทนค่า: `ID = 8 * (1 - 0/(-4))^2 = 8 * (1 - 0)^2 = 8 * 1 = 8 mA`
- Expected: `ID = 8 mA`

### Manual reference (J2)
- Input: `IDSS=8 mA, VP=-4 V, VGS=VP=-4 V`
- แทนค่า: `ID = 8 * (1 - (-4)/(-4))^2 = 8 * (1 - 1)^2 = 8 * 0 = 0 mA` (cutoff boundary)
- Expected: `ID = 0 mA`

### Manual reference (J3)
- Input: `IDSS=8 mA, VP=-4 V, VGS=-2 V`
- แทนค่า: `ID = 8 * (1 - (-2)/(-4))^2 = 8 * (1 - 0.5)^2 = 8 * (0.5)^2 = 8 * 0.25 = 2 mA`
- Expected: `ID = 2 mA`

## B. Self-Bias check (J4)

สมการ:
- `VGS = -ID*RS`
- `ID = IDSS * (1 - VGS/VP)^2`
- `VDS = VDD - ID*(RD + RS)`
- เงื่อนไข saturation (N-channel): `VDS >= VGS - VP`

### Manual reference (J4)
- Input: `VDD=15 V, RD=2 kOhm, RS=1 kOhm, IDSS=8 mA, VP=-4 V`
- จาก `VGS = -ID*RS = -ID*1 = -ID` (หน่วย V เมื่อ ID เป็น mA และ RS เป็น kOhm)
- แทนใน Shockley: `ID = 8 * (1 - (-ID)/(-4))^2 = 8 * (1 - ID/4)^2`
- ได้สมการกำลังสอง: `ID^2 - 16ID + 16 = 0` => ราก `ID = 8 ± 4*sqrt(3)` => `13.856 mA` หรือ `2.144?` (คำนวณละเอียดด้านล่าง)
- คำนวณละเอียด:
  - `ID = 8*(1 - ID/4)^2 = 8*(1 - ID/2 + ID^2/16) = 8 - 4ID + ID^2/2`
  - ย้ายข้าง: `ID^2/2 - 5ID + 8 = 0` => `ID^2 - 10ID + 16 = 0`
  - ราก: `ID = [10 ± sqrt(100-64)]/2 = [10 ± 6]/2` => `ID = 8 mA` หรือ `ID = 2 mA`
- ตรวจรากทางฟิสิกส์ (`VP <= VGS <= 0`, และ `VGS = -ID*RS`):
  - `ID=2 mA` -> `VGS = -2 V` อยู่ในช่วง `-4 <= -2 <= 0` **(เลือกได้)**
  - `ID=8 mA` -> `VGS = -8 V` นอกช่วง (`-8 < -4`) **(ไม่เลือก)**
- ดังนั้น Q-point: `IDQ=2 mA, VGSQ=-2 V`
- `VDS = 15 - 2*(2+1) = 15 - 6 = 9 V`
- `VGS - VP = -2 - (-4) = 2 V`
- ตรวจเงื่อนไข: `VDS = 9 V >= 2 V` ผ่าน (saturation model ใช้ได้)

## C. Test Results (Observed from actual program run)

คำสั่งที่ใช้รัน:
```powershell
py -3 src/main.py transfer --idss 8 --vp -4 --out outputs/transfer_curve.png
py -3 src/main.py self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp -4
py -3 src/main.py self-bias --vdd 6 --rd 2 --rs 1 --idss 8 --vp -4
py -3 src/main.py self-bias --vdd 15 --rd 2 --rs 1 --idss 8 --vp 4
```

| Case | Input / Condition | Expected | Observed (from program) | PASS/FAIL |
|---|---|---|---|---|
| J1 | `IDSS=8mA, VP=-4V, VGS=0V` | `ID = 8 mA` (ที่ VGS=0 ต้องได้ IDSS) | `VGS=0 V -> ID=8 mA (VALID_SHOCKLEY)` | PASS |
| J2 | `IDSS=8mA, VP=-4V, VGS=-4V (VP)` | `ID = 0 mA` (cutoff boundary) | `VGS=-4 V -> ID=0 mA (CUTOFF)` | PASS |
| J3 | `IDSS=8mA, VP=-4V, VGS=-2V` | `ID = 2 mA` ตาม Shockley | `VGS=-2 V -> ID=2 mA (VALID_SHOCKLEY)` | PASS |
| J4 | `VDD=15V, RD=2k, RS=1k, IDSS=8mA, VP=-4V` | ได้ Q-point ทางฟิสิกส์ (`VGS=-2V, ID=2mA, VDS=9V`) และผ่าน `VDS >= VGS-VP` | `Status=VALID_SATURATION`, `IDQ=2 mA`, `VGSQ=-2 V`, `VDSQ=9 V`, `VGS-VP=2 V`, `Check=True` | PASS |
| J5 | เปลี่ยนจาก J4 เป็น `VDD=6V` | สมการให้จุดตัดเดียวกัน แต่ต้องเตือนเพราะไม่ผ่าน saturation (`VDS < VGS-VP`) | `Status=WARNING_MODEL_NOT_APPLICABLE`, `IDQ=2 mA`, `VGSQ=-2 V`, `VDSQ=0 V`, `VGS-VP=2 V`, `Check=False` | PASS |
| J6 | `VP=+4V` (ผิด convention) / `VGS>0` (นอกขอบเขต) | ต้องแจ้ง input/model error ไม่คำนวณต่อแบบผิดเงื่อนไข | `VP=4` -> `INPUT/MODEL ERROR: VP must be < 0 V...`; `VGS=0.5` -> `ERROR: VGS > 0 V is out of scope...` | PASS |

## D. Notes / Evidence
- กราฟ transfer curve ถูกสร้างจากการรันจริง: `outputs/transfer_curve.png`
- กรณี J5 แสดง warning ตามที่ออกแบบ (ไม่รายงานเป็น valid Q-point)
- กรณี J6 แสดง error message ชัดเจนเมื่อ input/ช่วงโมเดลไม่ถูกต้อง
- ถ้ามีเคส fail ในอนาคต ให้บันทึกค่า Observed จริง, แก้โค้ด, แล้วรันซ้ำพร้อมอัปเดตตารางนี้
