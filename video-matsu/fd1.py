# คลิปวันพ่อ 1 (โพสต์ 4 ธ.ค. 69): "พรุ่งนี้พ่อทานฟรี!" ยาว 20 วินาที
# วิธีใช้: python3 fd1.py   (ส่วนกลางอยู่ใน fathersday.py และ engine.py)
from fathersday import build, card, GOLD, WHITE

HOOK = ('label', 'พรุ่งนี้พ่อทานฟรี!')
OFFER = ('label', 'พ่อทานฟรี\nเมื่อมากับลูก')
MEAL = ('label', 'มื้อพิเศษ\nสำหรับคนพิเศษ')
DATE = ('label', '5–7 ธ.ค. 69 | MATSU ขอนแก่น')
END = card('fd1', [('พ่อทานฟรี เมื่อมากับลูก', 74, WHITE, True),
                   ('5–7 ธ.ค. 69  |  MATSU ขอนแก่น', 54, WHITE, False),
                   ('Make It Meaningful', 70, GOLD, True)])
# (ฟุตเทจ, เริ่มที่วินาที, ยาว, ซูม, ข้อความ)
SHOTS = [
    # 0–3 ซาชิมิเต็มจาน
    ('SASHIMI', 0.0, 1.6, 0.03, HOOK),
    ('SCALLOP', 0.8, 1.4, 0.03, HOOK),
    # 3–7 เชฟจัดซูชิ
    ('NIGIRI', 0.0, 1.4, 0.025, OFFER),
    ('CHOPSTICK', 0.6, 1.4, 0.025, OFFER),
    ('GARNISH', 1.2, 1.2, 0.025, OFFER),
    # 7–14 อาหารเต็มโต๊ะ
    ('TABLE', 0.2, 2.0, 0.025, MEAL),
    ('SET', 0.0, 1.6, 0.025, MEAL),
    ('GRILL', 0.6, 1.8, 0.025, MEAL),
    ('SAUCE', 1.0, 1.6, 0.025, MEAL),
    # 14–20 อาหารเด่น + โลโก้
    ('TORCH', 0.6, 3.0, 0.03, DATE),
    (END, 0, 3.0, 0.02, None),
]
build(SHOTS, 'MATSU_KK_FathersDay_1_Dec4_9x16.mp4')
