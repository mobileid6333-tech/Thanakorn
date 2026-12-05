# คลิป VIBE ที่ 3: "คนที่อยากพามา" ยาว 15 วินาที (ไม่มีเสียงพากย์)
# วิธีใช้: python3 render_v3.py   ผลลัพธ์: out/3 - คนที่อยากพามา.mp4
# ใช้ส่วนกลางเดียวกับคลิปวันพ่อ (../fathersday-ubon/fd_engine.py): ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
# ไฟล์ fd_*.mp4 คัดลอกมาจากฟุตเทจคลิปวันพ่อ
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'fathersday-ubon'))
import fd_engine  # noqa: E402
from fd_engine import build, GOLD, WHITE  # noqa: E402

fd_engine.engine.SRC = os.path.join(HERE, 'footage')

FOOD = ('box', [('อาหารทำให้', 84, WHITE, True), ('อยากกลับมา', 120, GOLD, True)])
PEOPLE = ('box', [('คนที่มาด้วย', 84, WHITE, True), ('ทำให้อยากจำ', 120, GOLD, True)])
END = ('end', [('Make It Meaningful', 76, WHITE, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)   ไฟล์ 50 ภาพ/วิ ทำช้าลงได้ลื่น
    # 0–3 อาหารบนโต๊ะ
    ('fd_sushi_overhead', 0.0, 1.5, 0.04, FOOD, 1),
    ('06_share_sushi', 0.5, 1.5, 0.03, FOOD, 1),
    # 3–7 แบ่งอาหาร / ชนกุ้งย่าง (ไม่มีข้อความ เพราะกุ้งบังตัวหนังสือ)
    ('07_sashimi_toast', 0.0, 2.4, 0.025, None, 1),
    ('03_prawn_cheers', 0.0, 1.6, 0.025, None, 0.5),
    # 7–11 เดินเข้าร้านด้วยกัน → รอยยิ้ม
    ('02_walk_in', 0.0, 2.6, 0.02, PEOPLE, 1),
    ('01_woman_listening', 0.0, 1.4, 0.02, PEOPLE, 0.85),
    # 11–13 ภาพกลุ่ม
    ('13_full_restaurant', 0.4, 2.0, 0.02, PEOPLE, 1),
    # 13–15 โลโก้ + Make It Meaningful
    ('09_booth_wide', 0.0, 2.0, 0.015, END, 1),
]
build(SHOTS, os.path.join(HERE, 'out', '3 - คนที่อยากพามา.mp4'), end_at=13.0)
