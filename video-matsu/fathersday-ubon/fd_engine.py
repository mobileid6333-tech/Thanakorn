# ส่วนกลางสำหรับคลิปวันพ่อ MATSU อุบล (render_d4.py ฯลฯ) และคลิป VIBE (../vibe/render_v*.py) เรียกใช้ไฟล์นี้
# - ฟุตเทจที่จุดภาพไม่เป็นสี่เหลี่ยมจัตุรัส (เช่นไฟล์ MAH ของกล้อง Sony 1440x1080) จะคืนสัดส่วนจริงก่อน ไม่ให้ภาพถูกบีบ
# - ฟุตเทจที่ไม่ใช่ 9:16 จะขยายให้เต็มจอแล้วตัดขอบ ไม่ยืดภาพ
# - ใช้ฟอนต์และระบบซูมจาก ../engine.py (ชุดเดียวกับคลิปขอนแก่น)
# - ข้อความ Kanit สีขาว/ทอง (ไม่ใช้ขอบแดงเหลือง)
# - ฉากปิดท้าย: ภาพอาหารมืด ๆ เบลอ + โลโก้ทอง + Make It Meaningful
# - เพลง: ปิดไว้ตามที่ผู้ใช้สั่ง (MUSIC = False) — เปิดใช้ music_warm.py ได้ถ้าต้องการ
# - ข้อความไม่มีกรอบ ไม่มีเงา
# - ไม่ปรับสีฟุตเทจ (GRADE = False) ยกเว้นฉากปิดท้ายที่ทำภาพมืดลงให้โลโก้เด่น
import os, shutil, subprocess, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import engine  # noqa: E402

engine.SRC = os.path.join(HERE, 'footage')
GOLD, WHITE, GREY = '#fcd543', '#ffffff', '#d9d9d9'
XF = 0.08
TEXT_Y = 300            # ขอบบนของกล่องข้อความ (พิกเซล) — อยู่ช่วงบน พ้นปุ่มของ TikTok
MUSIC = False
GRADE = False     # ปิดการปรับแสง/สีอัตโนมัติ ตามที่ผู้ใช้สั่ง
LOGO = os.path.join(HERE, 'logo_matsu_gold.png')


def text_box(path, lines):
    """lines = [(ข้อความ, ขนาด, สี, ตัวหนา?)] — ตัวหนังสือล้วน ไม่มีกรอบ ไม่มีเงา จัดกึ่งกลาง"""
    rows, h, w = [], 50, 0
    for text, size, color, bold in lines:
        f = engine._font(engine.FONT_BIG if bold else engine.FONT_SMALL, size)
        x0, y0, x1, y1 = f.getbbox(text)
        rows.append((text, f, color, x0, y0, x1 - x0, h)); h += (y1 - y0) + 24; w = max(w, x1 - x0)
    h += 30
    W = 1080
    txt = Image.new('RGBA', (W, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    for text, f, color, x0, y0, tw, top in rows:
        d.text(((W - tw) // 2 - x0, top - y0), text, font=f, fill=color)
    txt.save(path)


def end_card(path, lines):
    """ภาพโปร่งเต็มจอ: โลโก้ทอง + ข้อความหลายบรรทัด  lines แบบเดียวกับ text_box หรือ '---' = เส้นคั่น"""
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    logo = Image.open(LOGO)
    lw = 430
    logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    top = 330
    im.alpha_composite(logo, ((1080 - lw) // 2, top))
    y = top + logo.height + 70
    d = ImageDraw.Draw(im)
    for ln in lines:
        if ln == '---':
            d.rectangle([440, y + 6, 640, y + 9], fill=GOLD); y += 44; continue
        text, size, color, bold = ln
        f = engine._font(engine.FONT_BIG if bold else engine.FONT_SMALL, size)
        x0, y0, x1, y1 = f.getbbox(text)
        d.text(((1080 - (x1 - x0)) // 2 - x0, y - y0), text, font=f, fill=color)
        y += (y1 - y0) + 30
    im.save(path)


def build(shots, final, end_at):
    """shots = [(ไฟล์, เริ่ม, ยาว, ซูม, ข้อความ, ความเร็ว)]
    ข้อความ = None | ('box', [บรรทัด]) | ('end', [บรรทัด])  ความเร็ว 0.5 = ช้าลงครึ่งหนึ่ง"""
    tmp = os.path.join(os.path.dirname(os.path.dirname(final)), 'parts_' + os.path.splitext(os.path.basename(final))[0])
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    parts, cuts, t, seen = [], [], 0.0, None
    for i, (name, ss, dur, zoom, text, speed) in enumerate(shots):
        last = i == len(shots) - 1
        length = dur if last else dur + XF
        frames = round(length * 25)
        src_len = length * speed
        inp = ['-ss', f'{ss}', '-t', f'{src_len + 0.1}', '-i', engine.src(name)]
        if GRADE:
            g, y = engine.grade(name, ss, src_len)
        else:     # ใช้สีเดิมของฟุตเทจ ไม่ปรับแสง/สี
            g, y = 'format=yuv420p', 0.0
        slow = f'setpts=PTS/{speed},' if speed != 1 else ''
        kind = text[0] if text else None
        if kind == 'end':     # ฉากปิดท้าย: ภาพอาหารมืดลง + เบลอ
            g += ',gblur=sigma=16,colorchannelmixer=rr=0.36:gg=0.36:bb=0.36'
        vf = (f"{slow}scale='trunc(iw*sar/2)*2':ih,setsar=1,"
              f'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,{g},fps=25,tpad=stop_mode=clone:stop_duration=1,scale=2160:3840:flags=lanczos,'
              f"zoompan=z='1+{zoom}*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=25")
        fc, post, cur = f'[0:v]{vf}[b0]', '', '[b0]'
        if text:
            png = os.path.join(tmp, f't{i:02d}.png')
            key = repr(text)
            if kind == 'box':
                text_box(png, text[1]); pos = f'(W-w)/2:{TEXT_Y}'
                fin = '' if key == seen else ',fade=t=in:st=0:d=0.25:alpha=1'
            else:
                end_card(png, text[1]); pos = '0:0'
                fin = ',fade=t=in:st=0.15:d=0.45:alpha=1'
                post = f',fade=t=out:st={dur - 0.5:.2f}:d=0.5'
            seen = key
            inp += ['-loop', '1', '-t', f'{length}', '-i', png]
            fc += f';[1:v]format=rgba{fin}[o];[b0][o]overlay={pos}:shortest=1[b1]'
            cur = '[b1]'
        else:
            seen = None
        fc += f';{cur}null{post}[out]'
        p = os.path.join(tmp, f'p{i:02d}.mp4')
        engine.run(inp + ['-filter_complex', fc, '-map', '[out]', '-an', '-frames:v', str(frames),
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', p])
        parts.append(p); cuts.append(t); t += dur
        print(f'{i + 1:2d}/{len(shots)} {name:20} {cuts[-1]:5.1f}s  แสงเดิม {y:.2f}', flush=True)

    total = t - 0.04
    inputs, chain, prev = [], '', '[0:v]'
    for p in parts:
        inputs += ['-i', p]
    for k in range(1, len(parts)):
        chain += f'{prev}[{k}:v]xfade=transition=fade:duration={XF}:offset={cuts[k]}[v{k}];'
        prev = f'[v{k}]'
    if MUSIC:
        music = os.path.join(tmp, 'music.wav')
        subprocess.run([sys.executable, os.path.join(HERE, 'music_warm.py'), music, f'{total}', f'{end_at}'],
                       check=True)
        inputs += ['-i', music]
        chain += f'[{len(parts)}:a]loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=false[a]'
    else:   # ไม่มีเพลง: ใส่เสียงเงียบไว้ ให้แอปโซเชียลเปิดไฟล์ได้ปกติ และเลือกเพลงเองในแอป
        inputs += ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo']
        chain += f'[{len(parts)}:a]anull[a]'
    os.makedirs(os.path.dirname(final), exist_ok=True)
    engine.run(inputs + ['-filter_complex', chain, '-map', prev, '-map', '[a]',
                         '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', '25',
                         '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                         '-t', f'{total}', final])
    if not os.environ.get("KEEP"):
        shutil.rmtree(tmp)
    print('done', final)
