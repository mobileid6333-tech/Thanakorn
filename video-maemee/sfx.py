# เสียงเอฟเฟกต์ สร้างเองด้วยโปรแกรมทั้งหมด (ไม่ใช้ไฟล์เสียงคนอื่น ไม่ติดลิขสิทธิ์)
# เสียงดังตามจังหวะตัวหนังสือและเอฟเฟกต์ภาพโดยอัตโนมัติ:
#   ตัวหนังสือเด้งขึ้น -> เสียง "ป๊อป"      ภาพกระแทกซูม -> เสียงลมวูบ (วูช)
#   ภาพสั่นแรง ๆ      -> เสียงกระแทกทุ้ม    เส้นแสงพุ่ง  -> เสียงวิบวับ
import wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def _t(sec):
    return np.arange(int(sec * SR)) / SR


def pop(pitch=1.0):
    t = _t(0.09)
    f = (950 * np.exp(-t / 0.025) + 280) * pitch
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.03)
    s[:60] += rng.normal(0, 0.4, 60) * np.linspace(1, 0, 60)          # คลิกสั้น ๆ ตอนเริ่ม
    return s * 0.5


def _lowpass(x, cut):
    """กรองเสียงแหลมออก ปรับความทึบได้ทีละจุด (cut = ความถี่ตัด ต่อจุดเสียง)"""
    a = 1 - np.exp(-2 * np.pi * cut / SR)
    y, acc = np.empty_like(x), 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def whoosh(length=0.28):
    """เสียงลมวูบ ดังขึ้นเรื่อย ๆ จนถึงจังหวะกระแทก (จุดสุดท้ายของเสียง)"""
    t = _t(length)
    k = t / length
    noise = rng.normal(0, 1, len(t))
    lo = _lowpass(noise, 300 + 5000 * k ** 2)
    hi = lo - _lowpass(lo, np.full(len(t), 250.0))
    env = k ** 2.2 * (1 - np.clip((k - 0.93) / 0.07, 0, 1))
    return hi * env * 0.55


def impact():
    t = _t(0.7)
    f = 45 + 110 * np.exp(-t / 0.06)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22)
    hit = _lowpass(rng.normal(0, 1, len(t)), np.full(len(t), 2500.0)) * np.exp(-t / 0.025)
    return np.tanh((boom * 1.3 + hit * 0.9) * 1.4) * 0.8


def sparkle():
    out = np.zeros(int(0.8 * SR))
    for j, f in enumerate([2093, 2637, 3136, 3951, 3520, 4186]):     # โน้ตสูงไล่กัน
        t = _t(0.45)
        s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.09) * 0.18
        st = int(j * 0.045 * SR)
        out[st:st + len(s)] += s
    return out


def _add(buf, sound, at):
    i = int(round(at * SR))
    if i < 0:
        sound, i = sound[-i:], 0
    n = min(len(sound), len(buf) - i)
    if n > 0:
        buf[i:i + n] += sound[:n]


def make_sfx(items, fxs, total, path):
    buf = np.zeros(int(total * SR) + SR)
    for k, it in enumerate(items):
        if it.start >= 0:                                   # ข้อความแรก (ขึ้นตั้งแต่เฟรมแรก) ไม่มีเสียง
            _add(buf, pop(1.0 + 0.12 * (k % 3)), it.start)
    for fx in fxs:
        if fx.kind == 'bump':
            w = whoosh()
            _add(buf, w * min(1.0, fx.power / 0.05), fx.t - len(w) / SR)
        elif fx.kind == 'shake' and fx.power >= 12:
            _add(buf, impact(), fx.t)
        elif fx.kind == 'burst':
            _add(buf, sparkle(), fx.t + 0.03)
    buf = buf[:int(total * SR)]
    buf *= 0.89 / max(1e-6, np.abs(buf).max())             # กันเสียงแตก
    pcm = (np.clip(buf, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
