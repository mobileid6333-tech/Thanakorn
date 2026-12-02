# คลิปวันพ่อ 3 (โพสต์ 6 ธ.ค. 69 เวลา 10.00): "มื้อนี้ให้พ่อเลือกของอร่อย" ยาว 18 วินาที
# วิธีใช้: python3 fd3.py   (ส่วนกลางอยู่ใน fathersday.py และ engine.py)
from fathersday import build, card, GOLD, WHITE

HOOK = ('label', 'พาพ่อมาทาน\nของอร่อยกัน')
OFFER = ('label', 'พ่อทานฟรี\nเมื่อมากับลูก')
PICK = ('label', 'มื้อนี้\nให้พ่อเลือก')
DATE = ('label', 'ถึง 7 ธ.ค. | MATSU ขอนแก่น')
END = card('fd3', [('ถึง 7 ธ.ค. 69  |  MATSU ขอนแก่น', 54, WHITE, False),
                   ('Make It Meaningful', 70, GOLD, True)])
# (ฟุตเทจ, เริ่มที่วินาที, ยาว, ซูม, ข้อความ)
SHOTS = [
    # 0–3 ซาชิมิ / ซูชิ
    ('SASHIMI', 0.0, 1.4, 0.03, HOOK),
    ('SCALLOP', 0.0, 1.6, 0.03, HOOK),
    # 3–7 เมนูปรุงสุก
    ('GRILL', 1.2, 1.4, 0.025, OFFER),
    ('CHICKEN', 0.1, 1.4, 0.025, OFFER),
    ('SAUCE', 0.0, 1.2, 0.025, OFFER),
    # 7–13 อาหารหลากหลายเต็มโต๊ะ
    ('TABLE', 0.3, 2.2, 0.025, PICK),
    ('SET', 0.0, 1.6, 0.025, PICK),
    ('TORCH', 1.0, 2.2, 0.025, PICK),
    # 13–18 อาหาร + โลโก้
    ('CHOPSTICK', 0.3, 2.0, 0.025, DATE),
    (END, 0, 3.0, 0.02, None),
]
build(SHOTS, 'MATSU_KK_FathersDay_3_Dec6_9x16.mp4')
