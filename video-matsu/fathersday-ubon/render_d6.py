# คลิปวันที่ 6 ธ.ค. 69: "มื้อนี้ให้พ่อเลือกของอร่อย" (Food / Experience) ยาว 18 วินาที
# วิธีใช้: python3 render_d6.py   ผลลัพธ์: out/06 ธ.ค. 69 - มื้อนี้ให้พ่อเลือกของอร่อย.mp4
import os
from fd_engine import build, GOLD, WHITE, GREY, HERE

HOOK = ('box', [('พาพ่อมาทาน', 84, WHITE, True), ('ของอร่อยกัน', 112, GOLD, True)])
FREE = ('box', [('ลูกพาพ่อมาทาน', 84, WHITE, True), ('พ่อทานฟรี', 128, GOLD, True)])
CHOOSE = ('box', [('มื้อนี้', 84, WHITE, True), ('ให้พ่อเลือก', 112, GOLD, True)])
DATE = ('box', [('ถึง 7 ธ.ค.', 116, GOLD, True), ('MATSU อุบล', 84, WHITE, True)])
END = ('end', [('ถึง 7 ธ.ค. 69  |  MATSU อุบล', 62, GOLD, True),
               '---',
               ('Make It Meaningful', 58, WHITE, False),
               ('*เงื่อนไขเป็นไปตามที่ร้านกำหนด', 34, GREY, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–3 ซาชิมิ / ซูชิ
    ('06_sushi_overhead', 0.0, 1.7, 0.04, HOOK, 1),
    ('08_torch', 0.3, 1.3, 0.03, HOOK, 1),
    # 3–7 เมนูปรุงสุก
    ('12_karaage', 0.0, 1.8, 0.03, FREE, 1),
    ('07_grill', 0.0, 2.2, 0.03, FREE, 1),
    # 7–13 อาหารหลากหลายเต็มโต๊ะ
    ('09_table', 0.0, 2.6, 0.03, CHOOSE, 1),
    ('04_salmon_set', 0.0, 1.8, 0.035, CHOOSE, 1),
    ('02_unagi_sauce', 1.0, 1.6, 0.03, CHOOSE, 1),
    # 13–18 อาหาร + โลโก้
    ('01_chopsticks', 0.4, 2.0, 0.03, DATE, 1),
    ('10_salmon_set_close', 0.0, 3.0, 0.02, END, 0.66),
]
build(SHOTS, os.path.join(HERE, 'out', '06 ธ.ค. 69 - มื้อนี้ให้พ่อเลือกของอร่อย.mp4'), end_at=15.0)
