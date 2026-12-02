# คลิปวันที่ 4 ธ.ค. 69: "วันพ่อปีนี้ พาพ่อไปกินอะไรดีที่อุบล?" (Search / เปิดตัว) ยาว 20 วินาที
# วิธีใช้: python3 render_d4.py   ผลลัพธ์: out/MATSU_Ubon_FathersDay_D4_9x16.mp4
import os
from fd_engine import build, GOLD, WHITE, GREY, HERE

HOOK = ('box', [('วันพ่อ', 84, WHITE, True), ('กินอะไรดีที่อุบล?', 112, GOLD, True)])
FREE = ('box', [('ลูกพาพ่อมาทาน', 84, WHITE, True), ('พ่อทานฟรี', 128, GOLD, True)])
SPECIAL = ('box', [('มื้อพิเศษ', 84, WHITE, True), ('สำหรับคนพิเศษ', 112, GOLD, True)])
DATE = ('box', [('5–7 ธ.ค. 69', 116, GOLD, True), ('MATSU อุบล', 84, WHITE, True)])
END = ('end', [('ลูกพาพ่อมาทาน พ่อทานฟรี', 72, WHITE, True),
               ('5–7 ธ.ค. 69  |  MATSU อุบล', 62, GOLD, True),
               '---',
               ('Make It Meaningful', 58, WHITE, False),
               ('*เงื่อนไขเป็นไปตามที่ร้านกำหนด', 34, GREY, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–3 ซาชิมิ/ซูชิเต็มจาน + Hook
    ('06_sushi_overhead', 0.0, 1.7, 0.04, HOOK, 1),
    ('05_scallop', 1.6, 1.3, 0.03, HOOK, 1),
    # 3–7 เชฟจัดซูชิ
    ('03_nigiri_hands', 0.2, 2.0, 0.03, FREE, 0.5),    # ไฟล์ 50 ภาพ/วิ ทำช้าลงได้ลื่น
    ('01_chopsticks', 0.4, 2.0, 0.03, FREE, 1),
    # 7–14 อาหารเต็มโต๊ะ / มื้อพิเศษ
    ('09_table', 0.0, 2.6, 0.03, SPECIAL, 1),
    ('08_torch', 0.6, 2.2, 0.03, SPECIAL, 1),
    ('07_grill', 0.3, 2.2, 0.03, SPECIAL, 1),
    # 14–20 อาหารเด่น + วันที่ แล้วฉากปิดท้ายโลโก้
    ('04_salmon_set', 0.0, 3.0, 0.035, DATE, 1),
    ('10_salmon_set_close', 0.0, 3.0, 0.02, END, 0.66),
]
build(SHOTS, os.path.join(HERE, 'out', 'MATSU_Ubon_FathersDay_D4_9x16.mp4'), end_at=17.0)
