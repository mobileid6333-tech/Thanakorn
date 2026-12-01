# ส่วนกลางสำหรับตัดคลิปแม่หมี วันพ่อ (clip4dec.py และคลิปวันอื่นเรียกใช้ไฟล์นี้)
# - ไม่มีเสียง (ผู้ใช้สั่งตัดเสียงออก ไม่ใส่เพลง)
# - ตัดแบบชนกันตรง ๆ (ไม่มีภาพจาง) ซูมกระแทกเบา ๆ ตอนเปลี่ยนช็อต แล้วซูมเข้าช้า ๆ
# - ปรับแสงและสีของแต่ละช็อตอัตโนมัติให้เท่ากัน
# - ข้อความทำด้วย Pillow (สระ/วรรณยุกต์ไทยถูกต้อง) มีจังหวะเด้งขึ้น โทนน้ำตาล ครีม เขียว เหลือง
import glob, math, os, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = '/root/.claude/uploads/e3dea95b-c33a-52b1-a8ab-f496c9c3cdd8'
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'video-matsu', 'fonts')
FONT_BIG = os.path.join(FONTS, 'Kanit-ExtraBold.ttf')
FONT_MID = os.path.join(FONTS, 'Kanit-SemiBold.ttf')
W, H, FPS = 1080, 1920, 25

# สีตามบรีฟ (น้ำตาล ขาว เขียว เหลือง)
BROWN = (74, 46, 26)
CREAM = (255, 247, 232)
GREEN = (38, 92, 56)
YELLOW = (252, 213, 67)
WHITE = (255, 255, 255)

GRADE = False          # ผู้ใช้สั่ง "ไม่ต้องปรับสี" -> ใช้สีเดิมจากกล้อง (เปลี่ยนเป็น True ถ้าอยากให้ปรับอัตโนมัติ)
TARGET_LUMA = 0.36
TARGET_RG, TARGET_BG = 1.30, 0.80
PULL_LIGHT, PULL_COLOR = 0.75, 0.6


def src(code):
    return glob.glob(f'{SRC}/{code}-*')[0]


def probe_fps(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                        'stream=r_frame_rate', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout
    a, b = r.strip().splitlines()[0].strip(',').split('/')
    return float(a) / float(b)


def geometry(flip):
    g = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1'
    return ('hflip,' if flip else '') + g


# ---------- ปรับแสงและสี (วัดจากภาพจริงของช็อตนั้น) ----------
def grade(path, ss, srclen, flip, color=True):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{ss}', '-t', f'{srclen}', '-i', path,
                          '-vf', geometry(flip) + ',fps=6,scale=90:160', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    px = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float) / 255
    black = np.percentile(px, 0.5, axis=0) * 0.9
    px = np.clip((px - black) / (1 - black), 0, 1)
    m = px.mean(0)
    gr = (TARGET_RG / (m[0] / m[1])) ** PULL_COLOR
    gb = (TARGET_BG / (m[2] / m[1])) ** PULL_COLOR
    g = np.array([gr, 1.0, gb]) if color else np.ones(3)   # ภาพผนังขาว/ท้องฟ้า ไม่ดึงสี (กันติดชมพู)
    g /= (np.array([0.2126, 0.7152, 0.0722]) @ g)
    px = np.clip(px * g, 0, 1)
    y = float(np.mean(px @ [0.2126, 0.7152, 0.0722]))
    target = math.exp(math.log(y) + PULL_LIGHT * (math.log(TARGET_LUMA) - math.log(y)))
    gamma = min(max(math.log(target) / math.log(y), 0.6), 1.3)
    lv = ':'.join(f'{c}imin={black[i]:.4f}:{c}imax={min(1, black[i] + (1 - black[i]) / g[i]):.4f}'
                  for i, c in enumerate('rgb'))
    p = f"maxval*pow(val/maxval\\,{gamma:.3f})"
    return (f"format=gbrp,colorlevels={lv},lutrgb=r='{p}':g='{p}':b='{p}',"
            "curves=all='0/0 0.25/0.20 0.75/0.80 1/1',eq=saturation=1.12,format=yuv420p"), y


# ---------- ภาพพื้นหลัง (ต่อช็อตชนกันตรง ๆ) ----------
def run(args):
    # filter_threads 1: ffmpeg รุ่นนี้ค้างเมื่อปรับสีหลายส่วนพร้อมกัน จึงให้ทำทีละส่วน
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-filter_threads', '1'] + args, check=True)


def render_base(shots, tmp):
    """shots = [(รหัสไฟล์, เริ่มที่วิ, ยาวกี่วิในคลิป, ซูมช้า, ซูมกระแทก, กลับภาพ?, ปรับสี?)]"""
    parts, t = [], 0.0
    for i, shot in enumerate(shots):
        code, ss, dur, zoom, punch, flip = shot[:6]
        color = shot[6] if len(shot) > 6 else True
        path = src(code)
        fps = probe_fps(path)
        slow = 2.0 if fps >= 45 else 1.0           # ไฟล์ 50/60 ภาพต่อวิ -> เล่นช้าลงครึ่งหนึ่ง
        srclen = dur / slow + 0.3
        frames = round(dur * FPS)
        if GRADE:
            g, y = grade(path, ss, srclen, flip, color)
        else:
            g, y = 'format=yuv420p', 0.0              # ใช้สีเดิมจากกล้อง
        # ซูมกระแทก: เริ่มใหญ่กว่านิดหน่อยแล้วหดกลับเร็ว ๆ + ซูมเข้าช้า ๆ ตลอดช็อต
        z = f"1+{zoom}*on/{frames}+{punch}*exp(-on/3)"
        vf = (f'{geometry(flip)},setpts={slow}*PTS,fps={FPS},{g},scale={W * 2}:{H * 2}:flags=lanczos,'
              f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS}")
        p = os.path.join(tmp, f'p{i:02d}.mp4')
        run(['-ss', f'{ss}', '-t', f'{srclen}', '-i', path, '-vf', vf, '-an', '-frames:v', str(frames),
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', p])
        parts.append(p)
        print(f'{i + 1:2d}/{len(shots)} {code} {t:5.1f}s  ช้า x{slow:.0f}  แสงเดิม {y:.2f}', flush=True)
        t += dur
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as f:
        f.writelines(f"file '{p}'\n" for p in parts)
    base = os.path.join(tmp, 'base.mp4')
    run(['-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', base])
    return base, t


# ---------- ข้อความ ----------
def _font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def tag(text, size, fg, bg, bold=True, pad=(34, 20), radius=26, rotate=0):
    """ป้ายข้อความมุมมน มีเงาจาง ๆ"""
    f = _font(FONT_BIG if bold else FONT_MID, size)
    x0, y0, x1, y1 = f.getbbox(text)
    tw, th = x1 - x0, y1 - y0
    bw, bh = tw + 2 * pad[0], th + 2 * pad[1]
    sh = 18
    im = Image.new('RGBA', (bw + 2 * sh, bh + 2 * sh), (0, 0, 0, 0))
    shadow = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle([sh, sh + 8, sh + bw, sh + bh + 8], radius, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, shadow.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([sh, sh, sh + bw, sh + bh], radius, fill=bg + (255,))
    d.text((sh + pad[0] - x0, sh + pad[1] - y0), text, font=f, fill=fg)
    if rotate:
        im = im.rotate(rotate, resample=Image.BICUBIC, expand=True)
    return im


def ease_back(u):
    c1 = 1.9
    c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2


class Item:
    """ข้อความหนึ่งชิ้น: แสดงช่วง start–end ที่ตำแหน่ง (กึ่งกลาง x, กึ่งกลาง y)"""

    def __init__(self, img, start, end, cx, cy, anim='pop'):
        self.img, self.start, self.end, self.cx, self.cy, self.anim = img, start, end, cx, cy, anim

    def frame(self, t):
        if not (self.start <= t < self.end):
            return None
        u = (t - self.start)
        if self.anim == 'pop':                     # เด้งขึ้นจากเล็กไปใหญ่
            k = min(u / 0.3, 1)
            s, a = 0.55 + 0.45 * ease_back(k), min(u / 0.12, 1)
        elif self.anim == 'stamp':                 # ประทับลงมาจากใหญ่ไปพอดี
            k = min(u / 0.22, 1)
            s, a = 1 + 0.9 * (1 - k) ** 3, min(u / 0.08, 1)
        elif self.anim == 'slide':                 # เลื่อนขึ้นจากด้านล่างเล็กน้อย
            k = min(u / 0.3, 1)
            s, a = 1.0, k
            return self.img, self.cx, self.cy + 60 * (1 - k) ** 3, s, a
        else:
            s, a = 1.0, 1.0
        return self.img, self.cx, self.cy, s, a


def overlay_frame(items, flashes, t):
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for it in items:
        r = it.frame(t)
        if not r:
            continue
        img, cx, cy, s, a = r
        if abs(s - 1) > 1e-3:
            img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.BICUBIC)
        if a < 1:
            img = img.copy()
            img.putalpha(img.getchannel('A').point(lambda v: int(v * a)))
        canvas.alpha_composite(img, (round(cx - img.width / 2), round(cy - img.height / 2)))
    for ft in flashes:                              # แฟลชขาวสั้น ๆ ตอนข้อความสำคัญขึ้น
        if ft <= t < ft + 0.2:
            al = int(170 * (1 - (t - ft) / 0.2))
            canvas = Image.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, al)), canvas)
    return canvas


def build(shots, items, flashes, final, tmp_name):
    tmp = os.path.join(HERE, tmp_name)
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    base, total = render_base(shots, tmp)
    n = round(total * FPS)
    os.makedirs(os.path.dirname(final), exist_ok=True)
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', base,
           '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-filter_complex', '[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]', '-map', '[v]',
           '-an', '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
           '-r', str(FPS), '-movflags', '+faststart', final]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(overlay_frame(items, flashes, k / FPS).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg ผิดพลาด')
    shutil.rmtree(tmp)
    print('เสร็จ', final, f'{total:.1f} วินาที')
