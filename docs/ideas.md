# Lab 05 — JFET Analyzer (Ideas)

## Before AI (my own idea)

- **ผู้ใช้ (User):** นักศึกษา/ผู้สอนวิชา Engineering Electronics ที่ต้องการตรวจคำตอบการคำนวณ JFET ด้วยตัวเอง
- **ปัญหา (Problem):** การคำนวณ Transfer Characteristic และจุดทำงาน Self-Bias ของ N-channel JFET ต้องแทนค่าหลายขั้น และง่ายต่อการผิดพลาดเรื่องหน่วย (mA, kΩ, V) หรือเลือกรากสมการที่ไม่ใช่ค่าทางฟิสิกส์
- **Input ที่ต้องรับ:** `IDSS` (mA), `VP` (V, ค่าลบสำหรับ N-channel), ช่วง `VGS` (V), และสำหรับ Self-Bias รับ `VDD` (V), `RD` (kΩ), `RS` (kΩ)
- **Output ที่ต้องแสดง:** ตาราง/ค่าของ `ID` ตาม `VGS`, กราฟ `ID-VGS` พร้อมหน่วย, ค่า Q-point (`IDQ`, `VGSQ`, `VDSQ`) และสถานะว่าผลอยู่ในช่วงโมเดลที่เชื่อถือได้หรือไม่
- **ข้อจำกัดทาง Engineering Electronics:** ใช้ Shockley equation เฉพาะช่วง `VP <= VGS <= 0`; ถ้า `VGS <= VP` ถือเป็น cutoff (`ID ~ 0`); ถ้า `VGS > 0` อยู่นอกขอบเขต lab นี้; จุดทำงานต้องสอดคล้องทั้งสมการ Shockley และ `VGS = -ID*RS`; ต้องตรวจเงื่อนไข saturation `VDS >= VGS - VP` ก่อนรายงานว่าเป็น Q-point ที่น่าเชื่อถือ

## My own scope draft (before AI review)

- **Project name:** `jfet-analyzer`
- **Problem statement:** โปรแกรม Python นี้ช่วยคำนวณและแสดง Transfer Characteristic ของ N-channel JFET ตาม Shockley model และหาจุดทำงาน DC Self-Bias จากพารามิเตอร์วงจรที่ผู้ใช้ป้อน เพื่อให้ผู้ใช้ตรวจคำตอบด้วยหน่วยและเงื่อนไขทางฟิสิกส์ที่ชัดเจนได้
- **Minimum features (ทำในคาบนี้):**
  1. คำนวณค่า `ID` จาก `IDSS, VP, VGS` และสร้างข้อมูลกราฟ transfer curve
  2. พล็อตกราฟ `ID (mA)` vs `VGS (V)` พร้อม label หน่วย
  3. คำนวณ Self-Bias Q-point และแสดง `IDQ, VGSQ, VDSQ`
  4. ตรวจ input/ช่วงโมเดล และแสดง warning เมื่อผลไม่น่าเชื่อถือ
- **Out of scope:** AC small-signal analysis, MOSFET, BJT, เว็บแอป/Flask, ngspice, GUI ซับซ้อน, transient analysis
- **เหตุผลที่เลือกขอบเขตนี้:** ขอบเขตเล็กพอสำหรับ 1 คาบ 3 ชั่วโมง แต่ยังครอบโจทย์หลักของ Lab 5 คือ Transfer + Self-Bias + Verification และตรวจสอบด้วยสมการได้จริง

## AI Review (after my draft)

> หมายเหตุ: ส่วนนี้บันทึกการทบทวนแนวคิดจาก AI เพื่อใช้ตรวจความครบถ้วนของแบบที่ฉันร่างเอง

1. **AI แนะนำ:** ควรแยก "Validation error" (input ผิด) ออกจาก "Model warning" (คำนวณได้แต่อยู่นอกช่วง saturation) เพื่อไม่ให้โปรแกรมแสดงค่าผิดพลาดเป็นผลสำเร็จ
   - **การตัดสินใจของฉัน:** เห็นด้วย เพราะ J5 (VDD ต่ำ) ยังหาจุดตัดสมการได้ แต่ไม่ผ่านเงื่อนไข saturation จึงต้องเตือน ไม่ใช่รายงานเป็น Q-point ปกติ
2. **AI แนะนำ:** ควรกำหนดหน่วยให้ตายตัวทั้งระบบ (mA, kΩ, V) และเขียนใน contract ชัดเจน
   - **การตัดสินใจของฉัน:** เห็นด้วย เลือกใช้หน่วย mA, kΩ, V เพราะตรงกับโจทย์ในใบงานและทำให้คูณ `ID(mA)*R(kΩ)=V` ได้โดยไม่ต้องแปลงหน่วยในขั้นตอนหลัก
3. **AI แนะนำ:** เพิ่มกรณีตรวจรากที่เป็นไปได้ทางฟิสิกส์ (`VP <= VGS <= 0`) และอย่าเลือก root จากสมการกำลังสองโดยไม่กรอง
   - **การตัดสินใจของฉัน:** เห็นด้วย เพราะสมการกำลังสองให้ 2 คำตอบ แต่มีได้เพียงคำตอบเดียวที่อยู่ในช่วงทำงานของ JFET
4. **AI แนะนำ:** ทำ CLI ง่าย ๆ ให้รันซ้ำได้แทนเว็บแอป
   - **การตัดสินใจของฉัน:** เห็นด้วย เพราะตรงกับ scope ของ lab และลดความซับซ้อนของ dependency

## Design decision summary

ฉันเลือกทำ JFET analyzer แบบ Python CLI + plot image เพราะตรวจสมการได้ง่าย รันซ้ำได้ และแสดงหลักฐานผลลัพธ์ (ตาราง/กราฟ/validation) ได้ครบตามเกณฑ์ Lab 5 โดยไม่เกินขอบเขต 3 ชั่วโมง
