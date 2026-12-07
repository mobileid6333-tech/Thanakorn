# ส่วนกลางสำหรับตัดคลิปแม่หมี วันพ่อ (clip4dec.py และคลิปวันอื่นเรียกใช้ไฟล์นี้)
# - ไม่มีเสียง (ผู้ใช้สั่งตัดเสียงออก ไม่ใส่เพลง)
# - ตัดแบบชนกันตรง ๆ (ไม่มีภาพจาง) ซูมกระแทกเบา ๆ ตอนเปลี่ยนช็อต แล้วซูมเข้าช้า ๆ
# - ปรับแสงและสีของแต่ละช็อตอัตโนมัติให้เท่ากัน
# - ข้อความทำด้วย Pillow (สระ/วรรณยุกต์ไทยถูกต้อง) มีจังหวะเด้งขึ้น โทนน้ำตาล ครีม เขียว เหลือง
import glob, math, os, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sfx import make_sfx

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
CI_GREEN = (45, 87, 56)      # เขียวตาม CI #2d5738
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
    # ไฟล์ MAH เก็บภาพแบบอัดแคบ (จุดภาพไม่เป็นสี่เหลี่ยมจัตุรัส) ต้องยืดกลับเป็นสัดส่วนจริงก่อน ไม่งั้นภาพโดนบีบ
    g = (f"scale='trunc(iw*sar/2)*2':ih,setsar=1,"
         f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1')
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


def plain(text, size, fg, bold=True, stroke=None, shadow=True, edge=None):
    """ข้อความไม่มีกรอบ: ตัวหนังสือมีขอบสีน้ำตาลเข้ม + เงานุ่ม ๆ ให้อ่านออกบนภาพอาหาร"""
    f = _font(FONT_BIG if bold else FONT_MID, size)
    sw = stroke if stroke is not None else max(3, size // 16)
    x0, y0, x1, y1 = f.getbbox(text, stroke_width=sw)
    m = 30
    w, h = x1 - x0 + 2 * m, y1 - y0 + 2 * m
    dark = edge or (40, 22, 12)                 # สีขอบตัวหนังสือ (ค่าเริ่มต้นน้ำตาลเข้ม)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((m - x0 + 3, m - y0 + 6), text, font=f, fill=(0, 0, 0, 170),
                                stroke_width=sw + 2, stroke_fill=(0, 0, 0, 170))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text((m - x0, m - y0), text, font=f, fill=fg, stroke_width=sw, stroke_fill=dark)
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
            s, a = 1 + 0.5 * (1 - k) ** 3, min(u / 0.08, 1)
        elif self.anim == 'fade':                  # ค่อย ๆ ปรากฏ อยู่นิ่ง ไม่เด้ง
            s, a = 1.0, min(u / 0.25, 1)
        elif self.anim == 'slide':                 # เลื่อนขึ้นจากด้านล่างเล็กน้อย
            k = min(u / 0.3, 1)
            s, a = 1.0, k
            return self.img, self.cx, self.cy + 60 * (1 - k) ** 3, s, a
        else:
            s, a = 1.0, 1.0
        return self.img, self.cx, self.cy, s, a


class FX:
    """เอฟเฟกต์ตามจังหวะข้อความ  kind: 'bump' ภาพกระแทกซูม | 'shake' ภาพสั่น | 'flash' แสงวาบ | 'burst' เส้นแสงพุ่ง"""

    def __init__(self, t, kind, power, cx=W // 2, cy=H // 2):
        self.t, self.kind, self.power, self.cx, self.cy = t, kind, power, cx, cy


def draw_burst(canvas, fx, u):
    """เส้นแสงสีเหลืองพุ่งออกจากกลางข้อความ แล้วจางหาย (0.45 วิ)"""
    if not (0 <= u < 0.45):
        return
    k = u / 0.45
    ease = 1 - (1 - k) ** 3
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    alpha = int(255 * (1 - k) ** 1.5)
    for j in range(16):
        ang = j * math.pi * 2 / 16 + 0.1
        r0 = 230 + 200 * ease
        r1 = r0 + 70 + 260 * (1 - k) * (1.0 if j % 2 else 0.6)
        x0, y0 = fx.cx + r0 * math.cos(ang), fx.cy + r0 * math.sin(ang) * 0.75
        x1, y1 = fx.cx + r1 * math.cos(ang), fx.cy + r1 * math.sin(ang) * 0.75
        d.line([(x0, y0), (x1, y1)], fill=YELLOW + (alpha,), width=int(16 * fx.power * (1 - 0.6 * k)) + 2)
    canvas.alpha_composite(layer)


def overlay_frame(items, fxs, t):
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for fx in fxs:                                  # เส้นแสงอยู่หลังตัวหนังสือ
        if fx.kind == 'burst':
            draw_burst(canvas, fx, t - fx.t)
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
    return canvas


def camera(fxs, t):
    """รวมเอฟเฟกต์ทั้งภาพ ณ เวลา t -> (ขยาย, เลื่อน x, เลื่อน y, ความสว่างแสงวาบ 0–1)"""
    zoom, dx, dy, flash = 1.0, 0.0, 0.0, 0.0
    for fx in fxs:
        u = t - fx.t
        if fx.kind == 'bump' and 0 <= u < 0.3:      # ขยายทันทีแล้วผ่อนกลับ
            zoom += fx.power * (1 - u / 0.3) ** 2
        elif fx.kind == 'shake' and 0 <= u < 0.35:  # สั่นแล้วค่อย ๆ หยุด
            a = fx.power * (1 - u / 0.35) ** 2
            dx += a * math.sin(u * 95)
            dy += a * math.cos(u * 70)
        elif fx.kind == 'flash' and 0 <= u < 0.22:
            flash = max(flash, fx.power * (1 - u / 0.22) ** 2)
    return zoom, dx, dy, flash


def build(shots, items, fxs, final, tmp_name, sound=True, text_still=False):
    """sound=False -> คลิปไม่มีเสียงเลย (ไม่มีแทร็กเสียง)
    text_still=True -> ภาพกระแทก/สั่นได้ แต่ข้อความอยู่นิ่ง (ไม่ขยับตามภาพ)"""
    tmp = os.path.join(HERE, tmp_name)
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    base, total = render_base(shots, tmp)
    n = round(total * FPS)
    os.makedirs(os.path.dirname(final), exist_ok=True)
    vid = os.path.join(tmp, 'video.mp4')
    dec = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', base, '-f', 'rawvideo',
                            '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
                            '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
                            '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                            vid], stdin=subprocess.PIPE)
    size = W * H * 3
    last = None
    for k in range(n):
        t = k / FPS
        raw = dec.stdout.read(size)
        if len(raw) == size:
            last = raw
        frame = Image.frombytes('RGB', (W, H), last).convert('RGBA')
        if not text_still:
            frame.alpha_composite(overlay_frame(items, fxs, t))
        zoom, dx, dy, flash = camera(fxs, t)
        if zoom > 1.0005 or abs(dx) > 0.5 or abs(dy) > 0.5:
            # ขยายภาพ+ตัวหนังสือพร้อมกัน แล้วตัดกลับเป็นขนาดจอ (เลื่อนตามภาพสั่น)
            z = zoom + (abs(dx) + abs(dy)) * 2 / W
            bw, bh = W / z, H / z
            x0 = (W - bw) / 2 - dx / z
            y0 = (H - bh) / 2 - dy / z
            frame = frame.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))
        if flash > 0.01:
            frame = Image.blend(frame, Image.new('RGBA', (W, H), (255, 250, 235, 255)), min(flash, 1) * 0.75)
        if text_still:
            frame.alpha_composite(overlay_frame(items, fxs, t))
        enc.stdin.write(frame.convert('RGB').tobytes())
    enc.stdin.close()
    dec.stdout.close()
    dec.wait()
    if enc.wait():
        raise SystemExit('ffmpeg ผิดพลาด')
    if not sound:
        run(['-i', vid, '-map', '0:v', '-c:v', 'copy', '-an', '-movflags', '+faststart', final])
        shutil.rmtree(tmp)
        print('เสร็จ (ไม่มีเสียง)', final, f'{total:.1f} วินาที')
        return
    # เสียงเอฟเฟกต์ตามจังหวะข้อความ (ไม่มีเพลง ไม่มีเสียงจากกล้อง)
    wav = os.path.join(tmp, 'sfx.wav')
    make_sfx(items, fxs, total, wav)
    run(['-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'volume=5dB,alimiter=limit=0.93:level=false',
         '-c:a', 'aac', '-b:a', '192k',
         '-ar', '48000', '-ac', '2', '-movflags', '+faststart', '-t', f'{total}', final])
    shutil.rmtree(tmp)
    print('เสร็จ', final, f'{total:.1f} วินาที')
