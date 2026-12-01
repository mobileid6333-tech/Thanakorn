# ส่วนกลางสำหรับตัดคลิป "ชาบูแม่หมี ขอนแก่น • วันพ่อ" (render1.py–render4.py เรียกใช้ไฟล์นี้)
# ดัดแปลงจาก video-matsu/engine.py
# - ปรับแสงและสีของแต่ละช็อตอัตโนมัติ
# - ช็อตไหนถ่ายมา 50 เฟรม/วินาที ทำภาพช้าได้ลื่น (ค่า speed ในรายการช็อต เช่น 0.5 = ช้าลงครึ่งหนึ่ง)
# - คลิปไม่มีเสียง (ผู้ใช้ขอ)
# - ข้อความทุกชิ้นมีกรอบสีน้ำตาล ตัวหนังสือเหลือง/ขาว เส้นคั่นสีเขียว (โทนตามบรีฟ) ฟอนต์ Kanit
import glob, math, os, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SRC = '/root/.claude/uploads/8ab675d5-1159-5dda-80d2-4b716a32f81e'
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'video-matsu', 'fonts')
FONT_BIG = os.path.join(FONTS, 'Kanit-ExtraBold.ttf')
FONT_SMALL = os.path.join(FONTS, 'Kanit-SemiBold.ttf')

# ---------- โทนสีตามบรีฟ: น้ำตาล ขาว เขียว เหลือง ----------
YELLOW, WHITE, GREEN = '#fcd543', '#ffffff', '#5fb36a'
BROWN = (74, 46, 28)          # สีกรอบข้อความ
BOX_ALPHA = 200               # ความทึบของกรอบ (0–255)

XF = 0                        # 0 = ตัดชนตรง ๆ ไม่มีภาพจาง ให้ดูเร็ว กระชับ (ใส่ 0.08 ถ้าอยากให้จาง)
GRADE = False                 # ผู้ใช้ขอไม่ปรับสี → ใช้สีจากกล้องตามจริง (เปลี่ยนเป็น True ถ้าอยากให้ปรับ)
LABEL_Y = 0.17                # ข้อความกลางคลิป: ตำแหน่งจากด้านบน (สัดส่วนของจอ)
PANEL_Y = 1080                # ข้อความปิดท้าย: ตำแหน่งขอบบนของกรอบ (พิกเซล)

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


# ---------- ข้อความ ----------
def _font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def label(path, text, size=84):
    """ข้อความกลางคลิป ขึ้นบรรทัดใหม่ด้วย \\n  บรรทัดแรกสีเหลือง บรรทัดต่อไปสีขาว"""
    lines = text.split('\n')
    f = _font(FONT_BIG, size)
    boxes = [f.getbbox(t) for t in lines]
    w = max(b[2] - b[0] for b in boxes)
    if w > 960:                                  # ยาวเกินจอ → ย่อตัวหนังสือลง
        return label(path, text, int(size * 960 / w))
    pad, gap, lh = 30, 14, size + 6
    im = Image.new('RGBA', (w + 2 * pad, 2 * pad + len(lines) * lh + (len(lines) - 1) * gap), BROWN + (BOX_ALPHA,))
    d = ImageDraw.Draw(im)
    for k, (t, b) in enumerate(zip(lines, boxes)):
        top = pad + k * (lh + gap)
        d.text(((im.width - (b[2] - b[0])) // 2 - b[0], top - f.getbbox('ก')[1]), t, font=f,
               fill=YELLOW if k == 0 else WHITE)
    d.rectangle([0, im.height - 8, im.width, im.height], fill=GREEN)   # แถบเขียวใต้กรอบ
    im.save(path)


def panel(path, lines):
    """กรอบเต็มความกว้างจอ  lines = [(ข้อความ, ขนาด, สี, ตัวหนา?)] หรือ '---' = เส้นคั่นสีเขียว"""
    rows, h = [], 44
    for ln in lines:
        if ln == '---':
            rows.append(('---', h)); h += 36; continue
        text, size, color, bold = ln
        f = _font(FONT_BIG if bold else FONT_SMALL, size)
        x0, y0, x1, y1 = f.getbbox(text)
        rows.append(((text, f, color, x0, y0, x1 - x0), h)); h += (y1 - y0) + 26
    h += 18
    im = Image.new('RGBA', (1080, h), BROWN + (BOX_ALPHA,))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1080, 7], fill=GREEN); d.rectangle([0, h - 8, 1080, h], fill=GREEN)
    for r, top in rows:
        if r == '---':
            d.rectangle([420, top + 8, 660, top + 13], fill=GREEN); continue
        text, f, color, x0, y0, w = r
        d.text(((1080 - w) // 2 - x0, top - y0), text, font=f, fill=color)
    im.save(path)


# ---------- ประกอบคลิป ----------
def run(args):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + args, check=True)


def build(shots, final, sections, tmp_name):
    """shots = [(ไฟล์, เริ่ม, ยาว, ซูม, ข้อความ, ความเร็ว)]  ข้อความ = None | ('label', '...') | ('panel', [...])
    ความเร็ว 1 = ปกติ, 0.5 = ภาพช้าลงครึ่งหนึ่ง"""
    tmp = os.path.join(HERE, tmp_name)
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    parts, cuts, t, seen = [], [], 0.0, None
    for i, shot in enumerate(shots):
        name, ss, dur, zoom, text = shot[:5]
        speed = shot[5] if len(shot) > 5 else 1.0
        last = i == len(shots) - 1
        length = dur if last else dur + XF
        frames = round(length * 25)
        src_len = length * speed + 0.1
        inp = ['-ss', f'{ss}', '-t', f'{src_len}', '-i', src(name)]
        g, y = grade(name, ss, src_len) if GRADE else ('format=yuv420p', 0.0)
        slow = f'setpts=(PTS-STARTPTS)/{speed},framerate=fps=25,' if speed != 1 else 'setpts=PTS-STARTPTS,fps=25,'
        vf = (f'{BASE},setsar=1,{slow}tpad=stop_mode=clone:stop_duration=1,{g},scale=2160:3840:flags=lanczos,'
              f"zoompan=z='1+{zoom}*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=25")
        fc, post, cur = f'[0:v]{vf}[b0]', '', '[b0]'
        if text:
            kind, content = text
            png = os.path.join(tmp, f't{i:02d}.png')
            if kind == 'label':
                label(png, content)
                pos, fade = f'(W-w)/2:H*{LABEL_Y}', (content != seen)
                seen = content
            else:
                panel(png, content)
                pos, fade = f'0:{PANEL_Y}', True
                post = f',fade=t=out:st={dur - 0.4:.2f}:d=0.4'
            inp += ['-loop', '1', '-t', f'{length}', '-i', png]
            fin = f',fade=t=in:st={0.3 if kind == "panel" else 0}:d=0.25:alpha=1' if fade else ''
            fc += f';[1:v]format=rgba{fin}[o];[b0][o]overlay={pos}:shortest=1[b1]'
            cur = '[b1]'
        else:
            seen = None
        fc += f';{cur}null{post}[out]'
        p = os.path.join(tmp, f'p{i:02d}.mp4')
        run(inp + ['-filter_complex', fc, '-map', '[out]', '-an', '-frames:v', str(frames),
                   '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', p])
        parts.append(p); cuts.append(t); t += dur
        print(f'{i + 1:2d}/{len(shots)} {name:9} {cuts[-1]:5.1f}s  ช้า x{1 / speed:.2f}  แสงเดิม {y:.2f}', flush=True)

    total = t - (0.04 if XF else 0)
    inputs, chain, prev = [], '', '[0:v]'
    for p in parts:
        inputs += ['-i', p]
    if XF == 0:                      # ตัดชน: ต่อช็อตเรียงกันเฉย ๆ
        chain = ''.join(f'[{k}:v]' for k in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0[vc]'
        prev = '[vc]'
    for k in range(1, len(parts) if XF else 1):
        chain += f'{prev}[{k}:v]xfade=transition=fade:duration={XF}:offset={cuts[k]}[v{k}];'
        prev = f'[v{k}]'
    chain = chain.rstrip(';') or '[0:v]null'
    if chain == '[0:v]null':
        chain += '[v0]'; prev = '[v0]'
    os.makedirs(os.path.dirname(final), exist_ok=True)
    # ไม่ใส่เสียง (ผู้ใช้ขอ) — ใส่เพลงเองในแอป TikTok ได้
    run(inputs + ['-filter_complex', chain, '-map', prev, '-an',
                  '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '25',
                  '-movflags', '+faststart', '-t', f'{total}', final])
    shutil.rmtree(tmp)
    print('done', final)
