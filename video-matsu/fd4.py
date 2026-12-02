# คลิปวันพ่อ 4 (โพสต์ 7 ธ.ค. 69 เวลา 10.00): "วันนี้วันสุดท้าย พ่อทานฟรี" ยาว 15 วินาที
# วิธีใช้: python3 fd4.py   (ส่วนกลางอยู่ใน fathersday.py และ engine.py)
from fathersday import build, card, GOLD, WHITE

HOOK = ('label', 'วันนี้วันสุดท้าย\nพ่อทานฟรี')
OFFER = ('label', 'เมื่อมากับลูก')
MEAL = ('label', 'มื้อพิเศษ\nกับคุณพ่อ')
DATE = ('label', '7 ธ.ค. 69 | MATSU ขอนแก่น')
END = card('fd4', [('7 ธ.ค. 69  |  MATSU ขอนแก่น', 54, WHITE, False),
                   ('Make It Meaningful', 70, GOLD, True)])
# (ฟุตเทจ, เริ่มที่วินาที, ยาว, ซูม, ข้อความ)
SHOTS = [
    # 0–3 ซูชิหรือซาชิมิช็อตเด่น
    ('TORCH', 1.5, 1.6, 0.03, HOOK),
    ('SASHIMI', 0.0, 1.4, 0.03, HOOK),
    # 3–7 เชฟจัดอาหาร
    ('GARNISH', 0.0, 1.3, 0.025, OFFER),
    ('CHOPSTICK', 0.0, 1.4, 0.025, OFFER),
    ('PLATING', 0.2, 1.3, 0.025, OFFER),
    # 7–11 อาหารเต็มโต๊ะ
    ('TABLE', 0.0, 1.6, 0.025, MEAL),
    ('GRILL', 0.3, 1.2, 0.025, MEAL),
    ('SET', 0.2, 1.2, 0.025, MEAL),
    # 11–15 โลโก้ + อาหาร
    ('SCALLOP', 1.0, 1.6, 0.025, DATE),
    (END, 0, 2.4, 0.02, None),
]
build(SHOTS, 'MATSU_KK_FathersDay_4_Dec7_9x16.mp4')
