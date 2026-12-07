# คลิป VLOG ที่ 9: "พาคนสำคัญมาทาน MATSU" ยาว 15 วินาที (ข้อความบนจอแทนเสียงพากย์)
# วิธีใช้: python3 render_vl9.py   ผลลัพธ์: out/9 - พาคนสำคัญมาทาน MATSU.mp4
# ใช้ส่วนกลาง ../fathersday-ubon/fd_engine.py: ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
# ฟุตเทจคัดลอกมาจาก ../vibe/footage (ผู้ใช้ให้ใช้ภาพที่มีอยู่)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'fathersday-ubon'))
import fd_engine  # noqa: E402
from fd_engine import build, GOLD, WHITE  # noqa: E402

fd_engine.engine.SRC = os.path.join(HERE, 'footage')

NOWAIT = ('box', [('ไม่ต้องรอ', 84, WHITE, True), ('โอกาสพิเศษ', 120, GOLD, True)])
MEAL = ('box', [('แค่มีมื้อดี ๆ', 84, WHITE, True), ('ด้วยกัน', 128, GOLD, True)])
END = ('end', [('Make It Meaningful', 76, WHITE, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–3 เดินเข้าร้านด้วยกัน
    ('02_walk_in', 0.0, 3.0, 0.03, NOWAIT, 0.85),
    # 3–7 พนักงานต้อนรับ (ไม่มีข้อความ เพราะป้ายโลโก้สีเหลือง) → โต๊ะที่จัดไว้รอ
    ('12_wai_welcome', 0.0, 1.4, 0.025, None, 0.5),
    ('08_table_setting', 0.0, 2.6, 0.025, None, 0.5),
    # 7–11 อาหารและพูดคุย
    ('07_sashimi_toast', 0.0, 2.2, 0.025, MEAL, 1),
    ('06_share_sushi', 5.5, 1.8, 0.025, MEAL, 1),
    # 11–13 รอยยิ้ม
    ('01_woman_listening', 0.0, 2.0, 0.02, MEAL, 0.55),
    # 13–15 โลโก้
    ('fd_ikura_topping', 0.5, 2.0, 0.015, END, 1),
]
build(SHOTS, os.path.join(HERE, 'out', '9 - พาคนสำคัญมาทาน MATSU.mp4'), end_at=13.0)
