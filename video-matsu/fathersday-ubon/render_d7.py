# คลิปวันที่ 7 ธ.ค. 69: "วันนี้วันสุดท้าย พ่อทานฟรี" (Last Call) ยาว 15 วินาที
# วิธีใช้: python3 render_d7.py   ผลลัพธ์: out/07 ธ.ค. 69 - วันนี้วันสุดท้าย พ่อทานฟรี.mp4
import os
from fd_engine import build, GOLD, WHITE, GREY, HERE

HOOK = ('box', [('วันนี้วันสุดท้าย', 84, WHITE, True), ('พ่อทานฟรี', 128, GOLD, True)])
BRING = ('box', [('ลูกพาพ่อมาทาน', 112, GOLD, True)])
SPECIAL = ('box', [('มื้อพิเศษ', 84, WHITE, True), ('กับคุณพ่อ', 112, GOLD, True)])
DATE = ('box', [('7 ธ.ค. 69', 116, GOLD, True), ('MATSU อุบล', 84, WHITE, True)])
END = ('end', [('7 ธ.ค. 69  |  MATSU อุบล', 62, GOLD, True),
               '---',
               ('Make It Meaningful', 58, WHITE, False),
               ('*เงื่อนไขเป็นไปตามที่ร้านกำหนด', 34, GREY, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–3 ซูชิช็อตเด่น
    ('08_torch', 0.3, 3.0, 0.04, HOOK, 1),
    # 3–7 เชฟจัดอาหาร
    ('03_nigiri_hands', 0.2, 2.0, 0.03, BRING, 0.5),
    ('11_ikura_topping', 1.0, 2.0, 0.03, BRING, 1),
    # 7–11 อาหารเต็มโต๊ะ
    ('09_table', 0.2, 2.2, 0.03, SPECIAL, 1),
    ('06_sushi_overhead', 0.0, 1.8, 0.04, SPECIAL, 1),
    # 11–15 อาหาร + โลโก้
    ('04_salmon_set', 0.0, 1.2, 0.03, DATE, 1),
    ('10_salmon_set_close', 0.0, 2.8, 0.02, END, 0.66),
]
build(SHOTS, os.path.join(HERE, 'out', '07 ธ.ค. 69 - วันนี้วันสุดท้าย พ่อทานฟรี.mp4'), end_at=12.2)
