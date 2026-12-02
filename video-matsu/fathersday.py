# ส่วนกลางของคลิปวันพ่อ MATSU ขอนแก่น (fd1.py – fd4.py เรียกใช้ไฟล์นี้)
# ใช้ระบบตัดต่อเดิมใน engine.py แต่ปรับเป็นโทน ดำ–ทอง–ขาว เพลงอบอุ่น และฉากปิดท้ายเป็นโลโก้
import glob, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import engine
from engine import HERE, FONT_BIG, FONT_SMALL, _font

UPLOADS = '/root/.claude/uploads/81e30ce6-c1ba-567d-a814-11c0eae4534e'
WORK = os.path.join(HERE, 'src_fathersday')          # ฟุตเทจที่เตรียมแล้ว (ไม่ขึ้น GitHub)
OUT = os.path.join(HERE, 'fathersday')
GOLD, WHITE, BLACK = '#f8d24f', '#ffffff', '#0b0b0b'   # ทองเดียวกับโลโก้

# ชื่อเรียกฟุตเทจ → รหัสหน้าไฟล์ที่อัปโหลด
F = dict(
    SASHIMI='1eea0a95',   # ซาชิมิ/ซูชิรวมเต็มจาน
    SCALLOP='db9096bf',   # หอยเชลล์บนน้ำแข็ง มือใส่ถุงมือ
    TORCH='b9f6190f',     # ไฟพ่นลนซูชิแซลมอน
    NIGIRI='9546043e',    # เชฟปั้นซูชิ (ไฟล์ต้นฉบับเป็น HDR ต้องแปลงสีก่อน)
    GARNISH='983b514b',   # เชฟแต่งหน้าจาน
    PLATING='73b6b480',   # เชฟจัดจานหลายจาน
    CHOPSTICK='b029ffb6', # ตะเกียบจัดเนื้อปลา (ใช้ได้ถึง 2.7 วิ หลังจากนั้นเป็นอีกฉาก)
    SET='c2dd65c9',       # ชุดอาหารปลาย่าง
    TABLE='dfa77c49',     # อาหารเต็มโต๊ะ มุมบน
    GRILL='e6d6b04e',     # ปลาย่างบนเตาถ่าน มีควัน
    CHICKEN='d1ddbb45',   # ไก่ทอดโรยผงเครื่องปรุง
    SAUCE='d98d151b',     # ราดซอสบนสลัด
    TEA='19db5ed3',       # รินชา
)

# ---------- เตรียมฟุตเทจ ----------
def prepare():
    os.makedirs(WORK, exist_ok=True)
    for name, code in F.items():
        dst = os.path.join(WORK, f'{code}.mp4')
        if os.path.exists(dst):
            continue
        srcf = glob.glob(f'{UPLOADS}/{code}*.mp4')[0]
        tr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                             'stream=color_transfer', '-of', 'csv=p=0', srcf],
                            capture_output=True, text=True).stdout
        if 'b67' in tr or '2084' in tr:      # วิดีโอ HDR → แปลงเป็นสีปกติ ไม่ให้ภาพซีด
            engine.run(['-i', srcf, '-vf',
                        'zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,'
                        'tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=25',
                        '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', dst])
        else:
            os.symlink(srcf, dst)


# ---------- ข้อความกลางคลิป: ตัวทอง ไม่มีกรอบ มีเงาดำจาง ๆ ให้อ่านออกทุกพื้นหลัง ----------
def label(path, text, size=None):
    lines = text.split('\n')
    size = size or (108 if len(lines) == 1 else 92)      # บรรทัดเดียวตัวใหญ่กว่า
    while True:                                          # ย่อจนกว่าจะไม่ล้นจอ (กว้างไม่เกิน 900)
        f = _font(FONT_BIG, size)
        boxes = [f.getbbox(t) for t in lines]
        if max(b[2] - b[0] for b in boxes) <= 900 - 92:
            break
        size -= 2
    lh = max(b[3] - b[1] for b in boxes) + 22
    pad = 50
    w = max(b[2] - b[0] for b in boxes) + 2 * pad
    h = lh * len(lines) - 22 + 2 * pad
    shadow = Image.new('L', (w, h), 0)
    txt = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ds, dt = ImageDraw.Draw(shadow), ImageDraw.Draw(txt)
    for k, (t, b) in enumerate(zip(lines, boxes)):
        xy = ((w - (b[2] - b[0])) // 2 - b[0], pad + k * lh - b[1])
        ds.text((xy[0], xy[1] + 4), t, font=f, fill=255, stroke_width=6, stroke_fill=255)
        dt.text(xy, t, font=f, fill=GOLD)
    a = np.asarray(shadow.filter(ImageFilter.GaussianBlur(10))).astype(float) * 0.85
    im = Image.fromarray(np.dstack([np.zeros((h, w, 3)), a]).astype(np.uint8), 'RGBA')
    im.alpha_composite(txt)
    im.save(path)


# ---------- ฉากปิดท้าย: โลโก้บนพื้นดำ ----------
def logo_rgba(width):
    im = np.asarray(Image.open(glob.glob(f'{UPLOADS}/*image.jpg')[0]).convert('RGB')).astype(float)
    a = np.clip((im.max(2) - 90) / 110, 0, 1)            # แยกเฉพาะส่วนสีทองออกจากพื้นดำ
    ys, xs = np.where(a > 0.5)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    rgb = np.zeros(a.shape + (3,)); rgb[:] = [248, 210, 79]
    logo = Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), 'RGBA')
    return logo.resize((width, round(width * logo.height / logo.width)), Image.LANCZOS)


def end_card(path, lines):
    """lines = [(ข้อความ, ขนาด, สี, ตัวหนา?)] เรียงใต้โลโก้"""
    W, H = 1080, 1920
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W / 2) / W, (yy - H * 0.36) / H)
    glow = np.clip(1 - r * 1.6, 0, 1) ** 2                 # แสงอุ่นจาง ๆ หลังโลโก้
    bg = np.dstack([11 + 34 * glow, 11 + 24 * glow, 11 + 8 * glow]).astype(np.uint8)
    im = Image.fromarray(bg, 'RGB').convert('RGBA')
    logo = logo_rgba(580)
    top = 230
    im.alpha_composite(logo, ((W - logo.width) // 2, top))
    d = ImageDraw.Draw(im)
    y = top + logo.height + 70
    d.rectangle([W // 2 - 90, y, W // 2 + 90, y + 3], fill=GOLD)
    y += 50
    for text, size, color, bold in lines:
        f = _font(FONT_BIG if bold else FONT_SMALL, size)
        x0, y0, x1, y1 = f.getbbox(text)
        d.text(((W - (x1 - x0)) // 2 - x0, y - y0), text, font=f, fill=color)
        y += (y1 - y0) + 34
    im.convert('RGB').save(path)


CARD = {}
def card(key, lines):
    """ทำภาพฉากปิดท้าย แล้วคืนชื่อช็อตไว้ใส่ในรายการ SHOTS"""
    os.makedirs(WORK, exist_ok=True)
    p = os.path.join(WORK, f'card_{key}.png')
    end_card(p, lines)
    CARD[f'IMG@card_{key}'] = p
    return f'IMG@card_{key}'


# ---------- ต่อเข้ากับ engine.py ----------
_src, _base, _grade = engine.src, engine.image_base, engine.grade
def src(name):
    if name in CARD:
        return CARD[name]
    return sorted(glob.glob(f'{WORK}/{F.get(name, name)}*'))[0]

def image_base(name, length):
    return 'scale=1080:1920' if name in CARD else _base(name, length)

def grade(name, ss, length):
    return 'format=yuv420p', 0.0          # ไม่ปรับสี ใช้สีจากฟุตเทจต้นฉบับ

engine.src, engine.image_base, engine.grade, engine.label = src, image_base, grade, label
engine.MUSIC = 'music_warm.py'
engine.XF = 0.3                 # เปลี่ยนฉากแบบภาพจางนุ่ม ๆ เข้ากับอารมณ์อบอุ่น
engine.LABEL_Y = 0.17


def build(shots, filename):
    prepare()
    engine.build(shots, os.path.join(OUT, filename), '0,0', 'parts_fd')
