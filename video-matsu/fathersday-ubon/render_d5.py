# คลิปวันที่ 5 ธ.ค. 69: "วันนี้ ให้เราได้ดูแลพ่อบ้าง" (Promotion / Emotion) ยาว 18 วินาที
# วิธีใช้: python3 render_d5.py   ผลลัพธ์: out/05 ธ.ค. 69 - วันนี้ ให้เราได้ดูแลพ่อบ้าง.mp4
import os
from fd_engine import build, GOLD, WHITE, GREY, HERE

HOOK = ('box', [('วันนี้วันพ่อ', 84, WHITE, True), ('พ่อทานฟรี', 128, GOLD, True)])
BRING = ('box', [('ลูกพาพ่อมาทาน', 112, GOLD, True)])
CARE = ('box', [('วันนี้', 84, WHITE, True), ('ให้เราได้ดูแลพ่อบ้าง', 100, GOLD, True)])
DATE = ('box', [('5–7 ธ.ค. 69', 116, GOLD, True), ('MATSU อุบล', 84, WHITE, True)])
END = ('end', [('5–7 ธ.ค. 69  |  MATSU อุบล', 62, GOLD, True),
               '---',
               ('Make It Meaningful', 58, WHITE, False),
               ('*เงื่อนไขเป็นไปตามที่ร้านกำหนด', 34, GREY, False)])

SHOTS = [
    # (ไฟล์, เริ่มที่วินาที, ยาว, ซูม, ข้อความ, ความเร็ว)
    # 0–3 อาหารเด่นเต็มเฟรม
    ('02_unagi_sauce', 0.3, 1.5, 0.03, HOOK, 1),
    ('12_karaage', 0.2, 1.5, 0.03, HOOK, 1),
    # 3–7 เชฟจัดจาน
    ('11_ikura_topping', 0.2, 2.2, 0.03, BRING, 1),
    ('05_scallop', 0.6, 1.8, 0.03, BRING, 1),
    # 7–13 เมนูปรุงสุกและซูชิ
    ('07_grill', 0.5, 2.1, 0.03, CARE, 1),
    ('08_torch', 1.6, 2.2, 0.03, CARE, 1),
    ('06_sushi_overhead', 0.0, 1.7, 0.04, CARE, 1),
    # 13–18 อาหาร + โลโก้
    ('04_salmon_set', 0.5, 2.0, 0.035, DATE, 1),
    ('10_salmon_set_close', 0.0, 3.0, 0.02, END, 0.66),
]
build(SHOTS, os.path.join(HERE, 'out', '05 ธ.ค. 69 - วันนี้ ให้เราได้ดูแลพ่อบ้าง.mp4'), end_at=15.0)
