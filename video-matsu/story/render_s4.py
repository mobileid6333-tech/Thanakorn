# คลิป Storytelling ที่ 4: "ทำไมต้องใส่ใจปลา" ยาว 15 วินาที (ใช้ข้อความบนจอแทนเสียงพากย์)
# วิธีใช้: python3 render_s4.py   ผลลัพธ์: out/4 - ทำไมต้องใส่ใจปลา.mp4
# ใช้ส่วนกลางเดียวกับคลิปวันพ่อ (../fathersday-ubon/fd_engine.py): ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'fathersday-ubon'))
import fd_engine  # noqa: E402
from fd_engine import build, GOLD, WHITE  # noqa: E402

fd_engine.engine.SRC = os.path.join(HERE, 'footage')

DIFF = ('box', [('ปลาแต่ละชิ้น', 84, WHITE, True), ('ต่างกัน', 120, GOLD, True)])
KNOW = ('box', [('เชฟต้อง', 84, WHITE, True), ('เข้าใจมัน', 120, GOLD, True)])
YOU = ('box', [('ก่อนส่ง', 84, WHITE, True), ('ถึงคุณ', 120, GOLD, True)])
END = ('end', [('Make It Meaningful', 76, WHITE, False)])

# ไฟล์ 50 ภาพ/วิ → เล่นช้าลงครึ่งหนึ่ง (0.5) ได้ลื่น
SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–3 มีดสัมผัสปลา
    ('13_knife_fish_skin', 0.0, 3.0, 0.03, DIFF, 0.5),
    # 3–11 ตรวจ/เตรียมปลา → แล่ปลา
    ('17_arrange_fish', 0.0, 2.2, 0.025, KNOW, 0.5),
    ('11_slice_tuna', 0.0, 2.8, 0.025, KNOW, 0.5),
    ('16_slice_salmon', 0.0, 2.9, 0.025, KNOW, 0.5),
    # 11–13 ซูชิพร้อมเสิร์ฟ (ภาพจากชุดวันพ่อ)
    ('fd_sushi_overhead', 0.0, 2.1, 0.03, YOU, 0.85),
    # 13–15 โลโก้ + Make It Meaningful
    ('12_roll_macro', 0.0, 2.0, 0.015, END, 0.5),
]
build(SHOTS, os.path.join(HERE, 'out', '4 - ทำไมต้องใส่ใจปลา.mp4'), end_at=13.0)
