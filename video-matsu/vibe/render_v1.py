# คลิป VIBE ที่ 1: "มื้อที่ไม่อยากให้จบ" ยาว 15 วินาที (ไม่มีเสียงพากย์)
# วิธีใช้: python3 render_v1.py   ผลลัพธ์: out/1 - มื้อที่ไม่อยากให้จบ.mp4
# ใช้ส่วนกลางเดียวกับคลิปวันพ่อ (../fathersday-ubon/fd_engine.py): ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'fathersday-ubon'))
import fd_engine  # noqa: E402
from fd_engine import build, GOLD, WHITE  # noqa: E402

fd_engine.engine.SRC = os.path.join(HERE, 'footage')

SOME = ('box', [('บางมื้อ...', 120, WHITE, True)])
SLOW = ('box', [('อยากให้เวลา', 84, WHITE, True), ('ผ่านไปช้าลง', 120, GOLD, True)])
END = ('end', [('Make It Meaningful', 76, WHITE, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)   ไฟล์ 50 ภาพ/วิ ทำช้าลงได้ลื่น
    # 0–4 อาหารเด่น → พนักงานถือถาดอาหารมา
    ('05_topping_sashimi', 0.0, 2.4, 0.03, SOME, 0.5),
    ('11_tray_serve', 0.0, 1.6, 0.025, SOME, 0.5),
    # 4–7 คีบซูชิแบ่งกัน → ชนกุ้งย่าง (ไม่มีข้อความ เพราะกุ้งบังตัวหนังสือ)
    ('06_share_sushi', 5.0, 1.75, 0.025, None, 1),
    ('03_prawn_cheers', 0.0, 1.25, 0.025, None, 0.5),
    # 7–13 คนพูดคุย / รอยยิ้ม / ภาพกว้างร้าน
    ('07_sashimi_toast', 0.0, 2.25, 0.025, SLOW, 1),
    ('01_woman_listening', 0.0, 1.15, 0.02, SLOW, 1),
    ('13_full_restaurant', 0.0, 2.6, 0.02, SLOW, 1),
    # 13–15 โลโก้ + Make It Meaningful
    ('09_booth_wide', 0.0, 2.0, 0.015, END, 1),
]
build(SHOTS, os.path.join(HERE, 'out', '1 - มื้อที่ไม่อยากให้จบ.mp4'), end_at=13.0)
