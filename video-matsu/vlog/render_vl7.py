# คลิป VLOG ที่ 7: "มื้อแรกที่ MATSU" ยาว 15 วินาที (ข้อความบนจอแทนเสียงพากย์)
# วิธีใช้: python3 render_vl7.py   ผลลัพธ์: out/7 - มื้อแรกที่ MATSU.mp4
# ใช้ส่วนกลาง ../fathersday-ubon/fd_engine.py: ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
# ฟุตเทจทั้งหมดคัดลอกมาจาก ../vibe/footage (ผู้ใช้ให้ใช้ภาพที่มีอยู่)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'fathersday-ubon'))
import fd_engine  # noqa: E402
from fd_engine import build, GOLD, WHITE  # noqa: E402

fd_engine.engine.SRC = os.path.join(HERE, 'footage')

POV = ('box', [('POV:', 84, WHITE, True), ('มื้อแรกที่ MATSU', 120, GOLD, True)])
TIME = ('box', [('ให้เวลากับ', 84, WHITE, True), ('อาหารดี ๆ', 120, GOLD, True)])
END = ('end', [('Make It Meaningful', 76, WHITE, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–3 เดินเข้าร้าน
    ('02_walk_in', 0.0, 3.0, 0.03, POV, 0.85),
    # 3–7 อาหารมาเสิร์ฟ
    ('10_waiter_serve', 0.0, 2.2, 0.025, None, 0.5),
    ('11_tray_serve', 0.0, 1.8, 0.025, None, 0.4),
    # 7–11 คีบคำแรก
    ('06_share_sushi', 2.8, 2.2, 0.025, TIME, 1),
    ('fd_chopsticks', 0.3, 2.0, 0.025, TIME, 1),
    # 11–13 โต๊ะอาหาร
    ('fd_table', 0.0, 1.8, 0.02, TIME, 1),
    # 13–15 โลโก้
    ('05_topping_sashimi', 0.0, 2.0, 0.015, END, 0.5),
]
build(SHOTS, os.path.join(HERE, 'out', '7 - มื้อแรกที่ MATSU.mp4'), end_at=13.0)
