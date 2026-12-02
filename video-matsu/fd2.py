# คลิปวันพ่อ 2 (โพสต์ 5 ธ.ค. 69 เวลา 09.00): "วันนี้ ให้เราได้ดูแลพ่อบ้าง" ยาว 18 วินาที
# วิธีใช้: python3 fd2.py   (ส่วนกลางอยู่ใน fathersday.py และ engine.py)
from fathersday import build, card, GOLD, WHITE

HOOK = ('label', 'วันนี้วันพ่อ\nพ่อทานฟรี')
OFFER = ('label', 'เมื่อมากับลูก')
CARE = ('label', 'วันนี้\nให้เราได้ดูแลพ่อบ้าง')
DATE = ('label', '5–7 ธ.ค. 69 | MATSU ขอนแก่น')
END = card('fd2', [('5–7 ธ.ค. 69  |  MATSU ขอนแก่น', 54, WHITE, False),
                   ('Make It Meaningful', 70, GOLD, True)])
# (ฟุตเทจ, เริ่มที่วินาที, ยาว, ซูม, ข้อความ)
SHOTS = [
    # 0–3 อาหารเด่นเต็มเฟรม
    ('TORCH', 0.2, 1.5, 0.03, HOOK),
    ('SCALLOP', 1.2, 1.5, 0.03, HOOK),
    # 3–7 เชฟจัดจาน
    ('PLATING', 0.0, 1.4, 0.025, OFFER),
    ('GARNISH', 0.2, 1.3, 0.025, OFFER),
    ('CHOPSTICK', 1.0, 1.3, 0.025, OFFER),
    # 7–13 เมนูปรุงสุกและซูชิ
    ('GRILL', 0.0, 1.6, 0.025, CARE),
    ('CHICKEN', 0.0, 1.5, 0.025, CARE),
    ('SET', 0.1, 1.5, 0.025, CARE),
    ('SASHIMI', 0.0, 1.4, 0.025, CARE),
    # 13–18 อาหาร + โลโก้
    ('TEA', 0.0, 1.9, 0.025, DATE),
    (END, 0, 3.1, 0.02, None),
]
build(SHOTS, 'MATSU_KK_FathersDay_2_Dec5_9x16.mp4')
