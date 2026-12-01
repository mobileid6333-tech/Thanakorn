# ส่วนกลางสำหรับตัดคลิป "ชาบูแม่หมี ขอนแก่น • วันพ่อ" (render1.py–render4.py เรียกใช้ไฟล์นี้)
# สไตล์ตามคลิปตัวอย่างของผู้ใช้ (เวอร์ชันอุบล 5 ธ.ค.):
# - ป้ายข้อความมุมมนซ้อนกัน: ป้ายเล็กสีครีม/น้ำตาล + ป้ายใหญ่สีเขียวเอียงนิด ๆ เด้งขึ้นทีละป้าย
# - เส้นแสงสีเหลืองพุ่งรอบป้าย ตอนข้อความเด่น (เช่น "พ่อทานฟรี!")
# - ตัดชนเร็ว ช็อตละ ~1 วิ เสียงวูบตอนตัดภาพ + เสียงป๊อปตอนป้ายเด้ง (sfx.py สร้างเสียงเอง) ไม่มีเพลง
# - ไม่ปรับสี (ใช้สีจากกล้อง) / ภาพที่ถ่าย 50 เฟรม/วิ ทำภาพช้าได้ (ค่าความเร็วในรายการช็อต)
import glob, json, math, os, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC = '/root/.claude/uploads/8ab675d5-1159-5dda-80d2-4b716a32f81e'
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'video-matsu', 'fonts')
FONT_BIG = os.path.join(FONTS, 'Kanit-ExtraBold.ttf')
FONT_SMALL = os.path.join(FONTS, 'Kanit-SemiBold.ttf')

# ---------- สีตามคลิปตัวอย่าง ----------
GREEN = (46, 107, 60)
BROWN = (90, 58, 34)
CREAM = (247, 238, 220)
YELLOW = (252, 213, 67)
WHITE = (255, 255, 255)

# ชนิดป้าย: สีพื้น, สีตัวอักษร, ขนาดตัวอักษร, เอียงกี่องศา
STYLES = {
    'tag':    (BROWN, CREAM, 60, 0),     # ป้ายเล็กสีน้ำตาล
    'tagc':   (CREAM, BROWN, 62, 0),     # ป้ายเล็กสีครีม
    'main':   (GREEN, WHITE, 96, 3),     # ป้ายใหญ่สีเขียว ตัวขาว เอียงขึ้นนิด ๆ
    'big':    (GREEN, YELLOW, 124, 3),   # ป้ายใหญ่สุด ตัวเหลือง (ข้อความเด่น)
    'date':   (GREEN, YELLOW, 108, 0),    # ป้ายวันที่ตอนจบ
    'name':   (CREAM, BROWN, 62, 0),     # ป้ายชื่อร้านตอนจบ
    'cta':    (BROWN, CREAM, 44, 0),     # ป้ายชวนแชร์ตอนจบ
}
TEXT_Y = 360                  # ขอบบนของกลุ่มป้าย (พิกเซล จากด้านบน) ระหว่างคลิป
END_Y = 190                   # ขอบบนของกลุ่มป้ายตอนจบ
STAGGER = 0.3                 # ป้ายถัดไปเด้งตามหลังกี่วินาที

XF = 0                        # ตัดชนตรง ๆ
PUNCH, PUNCH_BIG = 0.06, 0.16  # ภาพกระแทกซูมตอนตัด (ทุกช็อต / ตอนข้อความใหม่)
SHAKE = 30                    # ภาพสั่นตอนข้อความใหม่ (พิกเซล) 0 = ไม่สั่น
FLASH = 0.1                   # จอแวบขาวตอนข้อความใหม่ (วินาที) 0 = ไม่แวบ
SFX_KINDS = {'pop', 'boom'}  # เสียงที่ใช้: ป๊อปตอนป้ายเด้ง ตึ้มตอนข้อความใหม่ (ผู้ใช้ให้ลบเสียงวูบเปลี่ยนฉากออก)
GRADE = False                 # ไม่ปรับสี

TARGET_LUMA = 0.33
TARGET_RG, TARGET_BG = 1.33, 0.78
PULL_LIGHT, PULL_COLOR = 0.8, 0.6


def src(name):
    return sorted(glob.glob(f'{SRC}/*{name}*'))[0]


BASE = 'scale=trunc(iw*sar/2)*2:ih,setsar=1,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920'


# ---------- ปรับแสงและสี ----------
def measure(name, ss, length):
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{ss}', '-t', f'{length}', '-i', src(name),
                          '-vf', BASE + ',fps=4,scale=90:160', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(float) / 255


def grade(name, ss, length):
    px = measure(name, ss, length)
    black = np.percentile(px, 0.5, axis=0) * 0.9
    px = np.clip((px - black) / (1 - black), 0, 1)
    m = px.mean(0)
    gr = (TARGET_RG / (m[0] / m[1])) ** PULL_COLOR
    gb = (TARGET_BG / (m[2] / m[1])) ** PULL_COLOR
    g = np.array([gr, 1.0, gb])
    g /= (np.array([0.2126, 0.7152, 0.0722]) @ g)
    px = np.clip(px * g, 0, 1)
    y = float(np.mean(px @ [0.2126, 0.7152, 0.0722]))
    target = math.exp(math.log(y) + PULL_LIGHT * (math.log(TARGET_LUMA) - math.log(y)))
    gamma = min(max(math.log(target) / math.log(y), 0.55), 1.4)
    lv = ':'.join(f'{c}imin={black[i]:.4f}:{c}imax={min(1, black[i] + (1 - black[i]) / g[i]):.4f}'
                  for i, c in enumerate('rgb'))
    f = (f'format=gbrp,colorlevels={lv},'
         f"lutrgb=r='maxval*pow(val/maxval\\,{gamma:.3f})':g='maxval*pow(val/maxval\\,{gamma:.3f})'"
         f":b='maxval*pow(val/maxval\\,{gamma:.3f})',"
         "curves=all='0/0 0.25/0.21 0.75/0.79 1/1',"
         'eq=saturation=1.1,format=yuv420p')
    return f, y


# ---------- ป้ายข้อความ ----------
def _font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def pill(text, style):
    """ป้ายมุมมนมีเงา  คืนค่ารูป RGBA"""
    bg, fg, size, tilt = STYLES[style]
    f = _font(FONT_BIG if style in ('main', 'big', 'date') else FONT_SMALL, size)
    x0, y0, x1, y1 = f.getbbox(text)
    asc = f.getbbox('ก')                                   # ใช้ความสูงตัว ก เป็นหลัก ป้ายทุกใบสูงเท่ากัน
    padx, pady = int(size * 0.5), int(size * 0.28)
    w = (x1 - x0) + 2 * padx
    h = (asc[3] - asc[1]) + 2 * pady + int(size * 0.18)
    m = 24                                                 # ขอบเผื่อเงา
    im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([m + 2, m + 6, m + w + 2, m + h + 6], radius=int(h * 0.28), fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([m, m, m + w, m + h], radius=int(h * 0.28), fill=bg + (255,))
    d.text((m + padx - x0, m + pady - asc[1] + int(size * 0.06)), text, font=f, fill=fg + (255,))
    if tilt:
        im = im.rotate(tilt, resample=Image.BICUBIC, expand=True)
    return im


POP = [(0.3, 0.3, -10), (0.7, 0.8, 7), (1.15, 1, -5), (1.2, 1, 4), (1.06, 1, -2), (0.97, 1, 1), (1.0, 1, 0)]   # (ขนาด, ความชัด, ส่ายกี่องศา) ทีละเฟรม


def pop_frames(im, stem):
    """เอฟเฟคป้ายเด้งขึ้น: เล็ก → ใหญ่เกิน → เข้าที่ ภายใน 7 เฟรม (0.28 วิ)"""
    cw, ch = int(im.width * 1.3) // 2 * 2, int(im.height * 1.6) // 2 * 2
    for k, (sc, al, rot) in enumerate(POP):
        c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        f = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
        if rot:
            f = f.rotate(rot, resample=Image.BICUBIC, expand=True)
        if al < 1:
            f.putalpha(f.getchannel('A').point(lambda v: int(v * al)))
        c.alpha_composite(f, ((cw - f.width) // 2, (ch - f.height) // 2))
        c.save(f'{stem}_{k:02d}.png')
    return cw, ch


def pulse_frames(im, stem, cw, ch, seconds):
    """ป้ายเต้นตุบ ๆ (ขยาย-หด) ต่อจากเด้งขึ้น ใช้กับป้ายวันที่ตอนจบ"""
    n = int(seconds * 25)
    for k in range(n):
        sc = 1 + 0.06 * abs(math.sin(math.pi * k / 15))
        c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        f = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        c.alpha_composite(f, ((cw - f.width) // 2, (ch - f.height) // 2))
        c.save(f'{stem}_{len(POP) + k:02d}.png')


def ray_frames(cx, cy, stem, n=14):
    """เส้นแสงสีเหลืองพุ่งออกจากกลางป้าย แล้วจางหาย (14 เฟรม)"""
    rng = np.random.default_rng(3)
    angles = np.linspace(0, 2 * np.pi, 16, endpoint=False) + rng.uniform(-0.12, 0.12, 16)
    for k in range(n):
        p = (k + 1) / n
        im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        alpha = int(255 * min(1, (1 - p) / 0.45))
        for a in angles:
            r0 = 230 + 260 * p ** 0.7
            r1 = r0 + 130 * (1 - p * 0.5)
            d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a) * 0.8),
                    (cx + r1 * math.cos(a), cy + r1 * math.sin(a) * 0.8)], fill=YELLOW + (alpha,), width=11)
        im.save(f'{stem}_{k:02d}.png')


def layout(items, top):
    """เรียงป้ายจากบนลงล่าง กึ่งกลางจอ  คืนค่า [(รูป, x, y)]"""
    out, y = [], top
    for text, style in items:
        im = pill(text, style)
        out.append((im, (1080 - im.width) // 2, y))
        y += im.height - 30
    return out


# ---------- ประกอบคลิป ----------
def run(args):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + args, check=True)


def build(shots, final, tmp_name, rays_y=None):
    """shots = [(ไฟล์, เริ่ม, ยาว, ซูม, ข้อความ, ความเร็ว)]
    ข้อความ = None | ('text', [(ข้อความ, ชนิดป้าย), ...], {'rays': True, 'end': True})
    ช็อตติดกันที่ข้อความเดียวกัน ป้ายจะค้างไว้ ไม่เด้งซ้ำ  ความเร็ว 0.5 = ภาพช้าลงครึ่งหนึ่ง"""
    tmp = os.path.join(HERE, tmp_name)
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    parts, cuts, t, seen = [], [], 0.0, None
    sfx, last_whoosh = [], -9.0
    for i, shot in enumerate(shots):
        name, ss, dur, zoom, text = shot[:5]
        speed = shot[5] if len(shot) > 5 else 1.0
        length = dur
        frames = round(length * 25)
        src_len = length * speed + 0.1
        inp = ['-ss', f'{ss}', '-t', f'{src_len}', '-i', src(name)]
        g = grade(name, ss, src_len)[0] if GRADE else 'format=yuv420p'
        slow = f'setpts=(PTS-STARTPTS)/{speed},framerate=fps=25,' if speed != 1 else 'setpts=PTS-STARTPTS,fps=25,'
        new = bool(text) and text != seen and not (text[2].get('end'))
        punch, sh = (PUNCH_BIG, SHAKE * 2) if new else (PUNCH, 0)
        shake = f'+{sh}*sin(on*2.7)*max(0\\,1-on/8)' if sh else ''
        vf = (f'{BASE},setsar=1,{slow}tpad=stop_mode=clone:stop_duration=1,{g},scale=2160:3840:flags=lanczos,'
              f"zoompan=z='1+{zoom}*on/{frames}+{punch}*pow(max(0\\,1-on/6)\\,2)'"
              f":x='iw/2-iw/zoom/2{shake}':y='ih/2-ih/zoom/2{shake.replace('2.7', '3.4')}'"
              f":d=1:s=1080x1920:fps=25")
        if new and i > 0 and FLASH:
            vf += f',fade=t=in:st=0:d={FLASH}:color=white'
        if new:
            sfx.append(['boom', t])
        if i > 0 and (new or t - last_whoosh >= 0.9):     # เสียงวูบ: ไม่ถี่เกิน ~1 ครั้ง/วินาที
            sfx.append(['whoosh', t]); last_whoosh = t
        fc, cur, k_in = f'[0:v]{vf}[b0]', '[b0]', 1
        if text:
            _, items, opt = text
            fresh = text != seen
            placed = layout(items, END_Y if opt.get('end') else TEXT_Y)
            if fresh and opt.get('rays', not opt.get('end')):                  # เส้นแสงพุ่ง อยู่ใต้ป้าย เริ่มพร้อมป้ายสุดท้าย
                im, x, y = placed[-1]
                stem = os.path.join(tmp, f'r{i:02d}')
                ray_frames(x + im.width / 2, y + im.height / 2, stem)
                delay = STAGGER * (len(placed) - 1)
                inp += ['-framerate', '25', '-i', f'{stem}_%02d.png']
                fc += (f';[{k_in}:v]format=rgba,tpad=start_duration={delay}:start_mode=add:color=black@0'
                       f'[o{k_in}];{cur}[o{k_in}]overlay=0:0:eof_action=pass[b{k_in}]')
                cur = f'[b{k_in}]'; k_in += 1
            for j, (im, x, y) in enumerate(placed):
                stem = os.path.join(tmp, f'a{i:02d}_{j}')
                cw, ch = pop_frames(im, stem)
                if opt.get('end') and j == 0:
                    pulse_frames(im, stem, cw, ch, length)
                ox, oy = x - (cw - im.width) // 2, y - (ch - im.height) // 2
                if fresh:                                  # ป้ายใหม่ → เด้งขึ้นทีละใบ + เสียงป๊อป
                    delay = STAGGER * j
                    inp += ['-framerate', '25', '-i', f'{stem}_%02d.png']
                    f_in = (f'format=rgba,tpad=start_duration={delay}:start_mode=add:color=black@0'
                            f':stop_mode=clone:stop_duration={length}')
                    sfx.append(['pop', t + delay + 0.04])
                else:                                      # ป้ายเดิม → ค้างไว้
                    inp += ['-loop', '1', '-t', f'{length}', '-i', f'{stem}_{len(POP) - 1:02d}.png']
                    f_in = 'format=rgba'
                fc += f';[{k_in}:v]{f_in}[o{k_in}];{cur}[o{k_in}]overlay={ox}:{oy}:shortest=1[b{k_in}]'
                cur = f'[b{k_in}]'; k_in += 1
            seen = text
        else:
            seen = None
        fc += f';{cur}null[out]'
        p = os.path.join(tmp, f'p{i:02d}.mp4')
        run(inp + ['-filter_complex', fc, '-map', '[out]', '-an', '-frames:v', str(frames),
                   '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', p])
        parts.append(p); cuts.append(t); t += dur
        print(f'{i + 1:2d}/{len(shots)} {name:9} {cuts[-1]:5.1f}s  ช้า x{1 / speed:.2f}', flush=True)

    total = t
    inputs = []
    for p in parts:
        inputs += ['-i', p]
    chain = ''.join(f'[{k}:v]' for k in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[vc]'
    sfx = [e for e in sfx if e[0] in SFX_KINDS]
    wav = os.path.join(tmp, 'sfx.wav')
    subprocess.run(['python3', os.path.join(HERE, 'sfx.py'), wav, f'{total}', json.dumps(sfx)], check=True)
    inputs += ['-i', wav]
    chain += f';[{len(parts)}:a]loudnorm=I=-16:TP=-1.5:LRA=11[a]'
    os.makedirs(os.path.dirname(final), exist_ok=True)
    run(inputs + ['-filter_complex', chain, '-map', '[vc]', '-map', '[a]',
                  '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '25',
                  '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                  '-movflags', '+faststart', '-t', f'{total}', final])
    shutil.rmtree(tmp)
    print('done', final)
