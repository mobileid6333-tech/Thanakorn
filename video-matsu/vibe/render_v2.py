# คลิป VIBE ที่ 2: "ความพิเศษที่ไม่ต้องร้องขอ" ยาว 15 วินาที (ไม่มีเสียงพากย์)
# วิธีใช้: python3 render_v2.py   ผลลัพธ์: out/2 - ความพิเศษที่ไม่ต้องร้องขอ.mp4
# ใช้ส่วนกลางเดียวกับคลิปวันพ่อ (../fathersday-ubon/fd_engine.py): ไม่มีกรอบ ไม่มีเงา ไม่ปรับสี ไม่มีเพลง
# ไฟล์ fd_*.mp4 คัดลอกมาจากฟุตเทจคลิปวันพ่อ (มือเชฟจัดจาน / โต๊ะอาหาร)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'fathersday-ubon'))
import fd_engine  # noqa: E402
from fd_engine import build, GOLD, WHITE  # noqa: E402

fd_engine.engine.SRC = os.path.join(HERE, 'footage')

SPECIAL = ('box', [('ความพิเศษ', 84, WHITE, True), ('บางอย่าง', 120, GOLD, True)])
FELT = ('box', [('ไม่ต้องร้องขอ', 84, WHITE, True), ('ก็สัมผัสได้', 120, GOLD, True)])
END = ('end', [('Make It Meaningful', 76, WHITE, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)   ไฟล์ 50 ภาพ/วิ ทำช้าลงได้ลื่น
    # 0–3 มือเชฟจัดจาน
    ('fd_ikura_topping', 0.3, 1.6, 0.03, SPECIAL, 1),
    ('fd_chopsticks', 0.6, 1.4, 0.03, SPECIAL, 1),
    # 3–7 พนักงานไหว้ต้อนรับ → ถือถาดอาหารมา → วางที่โต๊ะลูกค้า (ไม่มีข้อความ: ป้ายโลโก้สีเหลืองหลังพนักงานบังตัวหนังสือ)
    ('12_wai_welcome', 0.0, 1.4, 0.02, None, 0.5),
    ('11_tray_serve', 0.0, 1.3, 0.025, None, 0.5),
    ('10_waiter_serve', 0.2, 1.3, 0.02, None, 0.5),
    # 7–13 ลูกค้าได้รับอาหาร / รอยยิ้ม
    ('06_share_sushi', 3.3, 2.4, 0.025, FELT, 1),
    ('fd_table', 0.0, 2.0, 0.025, FELT, 1),
    ('01_woman_listening', 0.0, 1.6, 0.02, FELT, 0.75),
    # 13–15 โลโก้ + Make It Meaningful
    ('08_table_setting', 0.0, 2.0, 0.015, END, 0.75),
]
build(SHOTS, os.path.join(HERE, 'out', '2 - ความพิเศษที่ไม่ต้องร้องขอ.mp4'), end_at=13.0)
