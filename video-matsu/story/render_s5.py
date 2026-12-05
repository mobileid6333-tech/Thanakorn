# คลิป Storytelling ที่ 5: "ซูชิหนึ่งคำ" ยาว 15 วินาที (ใช้ข้อความบนจอแทนเสียงพากย์)
# วิธีใช้: python3 render_s5.py   ผลลัพธ์: out/5 - ซูชิหนึ่งคำ.mp4
# ใช้ส่วนกลางเดียวกับคลิปวันพ่อ (../fathersday-ubon/fd_engine.py): ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
# vb_tray_serve.mp4 คัดลอกมาจากฟุตเทจชุด VIBE (พนักงานถือถาดอาหาร)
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

# ไฟล์ 50 ภาพ/วิ → เล่นช้าลง (0.5) ได้ลื่น
SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–2.6 ซูชิใกล้ ๆ
    ('12_roll_macro', 0.0, 2.6, 0.03, ONE, 0.5),
    # 2.6–5.5 แล่ปลา
    ('16_slice_salmon', 0.0, 2.9, 0.025, FEW, 0.5),
    # 5.5–10.6 ปั้นข้าว วางปลา → กดบนเสื่อไม้ไผ่
    ('14_shape_nigiri', 0.0, 3.2, 0.025, MORE, 0.5),
    ('15_press_mat', 0.0, 1.9, 0.025, MORE, 0.45),
    # 10.6–12.7 เสิร์ฟ
    ('vb_tray_serve', 0.0, 2.1, 0.025, MORE, 0.4),
    # 12.7–15 โลโก้ + Make It Meaningful
    ('17_arrange_fish', 0.0, 2.3, 0.015, END, 0.5),
]
build(SHOTS, os.path.join(HERE, 'out', '5 - ซูชิหนึ่งคำ.mp4'), end_at=12.7)
