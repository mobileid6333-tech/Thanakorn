# คลิป Storytelling ที่ 5: "ซูชิหนึ่งคำ" ยาว 15 วินาที (ใช้ข้อความบนจอแทนเสียงพากย์)
# วิธีใช้: python3 render_s5.py   ผลลัพธ์: out/5 - ซูชิหนึ่งคำ.mp4
# ใช้ส่วนกลางเดียวกับคลิปวันพ่อ (../fathersday-ubon/fd_engine.py): ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'fathersday-ubon'))
import fd_engine  # noqa: E402
from fd_engine import build, GOLD, WHITE  # noqa: E402

fd_engine.engine.SRC = os.path.join(HERE, 'footage')

ONE = ('box', [('ซูชิหนึ่งคำ', 120, GOLD, True)])
FEW = ('box', [('ใช้เวลากิน', 84, WHITE, True), ('ไม่กี่วินาที', 120, GOLD, True)])
MORE = ('box', [('แต่เบื้องหลัง', 84, WHITE, True), ('มีมากกว่าที่เห็น', 112, GOLD, True)])
END = ('end', [('Make It Meaningful', 76, WHITE, False)])

# ทุกไฟล์ถ่าย 50 ภาพ/วิ → เล่นช้าลงครึ่งหนึ่ง (0.5) ได้ลื่น ให้ดูประณีต
SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–2.5 ซูชิใกล้ ๆ (ไข่หอยเม่นบนทูน่า พื้นหลังเข้ม อ่านข้อความง่าย)
    ('06_uni_spoon', 0.3, 2.5, 0.03, ONE, 0.5),
    # 2.5–6.3 มีดบนเขียง (ไม่มีข้อความ: ด้านบนเป็นเสื้อเชฟสีขาว) → วางปลาฮามาจิ
    ('04_knife_chop', 0.0, 1.5, 0.025, None, 0.5),
    ('02_hamachi_on_rice', 0.0, 2.3, 0.025, FEW, 0.5),
    # 6.3–10.6 วางปลาบนข้าว → บีบมะนาวก่อนเสิร์ฟ
    ('01_tuna_on_rice', 0.0, 2.3, 0.025, MORE, 0.5),
    ('03_squeeze_lime', 0.2, 2.0, 0.02, MORE, 0.5),
    # 10.6–13 เสิร์ฟถึงมือ (ไม่มีข้อความ: พื้นหลังสีอ่อน)
    ('07_sushi_in_hand', 0.0, 2.4, 0.03, None, 0.46),
    # 13–15 โลโก้ + Make It Meaningful
    ('05_topping_fall', 0.0, 2.0, 0.015, END, 0.5),
]
build(SHOTS, os.path.join(HERE, 'out', '5 - ซูชิหนึ่งคำ.mp4'), end_at=13.0)
