# คลิป VLOG ที่ 8: "15 วินาทีกับ Hand Roll" ยาว 15 วินาที (ข้อความบนจอแทนเสียงพากย์)
# วิธีใช้: python3 render_vl8.py   ผลลัพธ์: out/8 - 15 วินาทีกับ Hand Roll.mp4
# ใช้ส่วนกลาง ../fathersday-ubon/fd_engine.py: ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
# ฟุตเทจคัดลอกมาจาก ../story/footage (ชุด Hand Roll) และ ../vibe/footage; n_C06xx = ฟุตเทจใหม่ที่ผู้ใช้ส่งมา
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'fathersday-ubon'))
import fd_engine  # noqa: E402
from fd_engine import build, GOLD, WHITE  # noqa: E402

fd_engine.engine.SRC = os.path.join(HERE, 'footage')

SEAT = ('box', [('ที่นั่ง', 84, WHITE, True), ('ส่วนตัว', 128, GOLD, True)])
HAND = ('box', [('รับ Hand Roll', 84, WHITE, True), ('จากมือเชฟ', 120, GOLD, True)])
END = ('end', [('Make It Meaningful', 76, WHITE, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)   ไฟล์ 50 ภาพ/วิ ทำช้าลงได้ลื่น
    # 0–3 ที่นั่งส่วนตัว (ผู้ใช้แก้ข้อความจาก "นั่งตรงหน้าเชฟ")
    ('09_booth_wide', 0.0, 3.0, 0.03, SEAT, 0.55),
    # 3–7 เชฟทำอาหารหลังเคาน์เตอร์ (ฟุตเทจใหม่ C0628) → ตักอูนิ
    ('n_C0628', 0.0, 2.2, 0.025, None, 0.5),
    ('06_uni_spoon', 0.4, 1.8, 0.025, None, 0.5),
    # 7–13 วางปลา → ยื่น Hand Roll จากมือถึงมือ (C0641) → ลูกค้าถือ Hand Roll ที่เคาน์เตอร์ (C0630)
    ('02_hamachi_on_rice', 0.0, 1.4, 0.025, HAND, 0.5),
    ('n_C0641', 0.0, 1.6, 0.025, HAND, 0.5),
    ('n_C0630', 0.0, 3.0, 0.025, HAND, 0.45),
    # 13–15 โลโก้
    ('05_topping_fall', 0.0, 2.0, 0.015, END, 0.5),
]
build(SHOTS, os.path.join(HERE, 'out', '8 - 15 วินาทีกับ Hand Roll.mp4'), end_at=13.0)
