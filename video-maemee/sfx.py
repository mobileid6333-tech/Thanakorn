# เสียงเอฟเฟคสร้างเองด้วยโปรแกรม (ไม่มีลิขสิทธิ์ใคร ไม่ต้องโหลดจากที่ไหน)
# วิธีใช้: python3 sfx.py ผลลัพธ์.wav ความยาว(วินาที) 'รายการเสียง JSON'
# รายการเสียง = [["ชนิด", เวลาเริ่ม, (ความยาว)], ...]
#   whoosh = เสียงวูบตอนเปลี่ยนช่วง   pop = เสียงป๊อปตอนข้อความเด้งขึ้น   tick = เสียงตัดภาพเบา ๆ
#   ding = เสียงกริ๊งตอนกรอบปิดท้าย    simmer = เสียงซุปเดือดปุด ๆ (ใส่ความยาวด้วย)   boom = เสียงตุ้บตอนเปิดคลิป
import json, sys, wave
import numpy as np

SR = 48000
out, total, events = sys.argv[1], float(sys.argv[2]), json.loads(sys.argv[3])
N = int(SR * (total + 0.5))
L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(7)


def add(sig, t, vol, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i] * vol
    L[i:i + len(sig)] += sig * (1 - max(0, pan))
    R[i:i + len(sig)] += sig * (1 + min(0, pan))


def lowpass_sweep(x, f0, f1):
    """กรองเสียงแหลมออก โดยจุดตัดเลื่อนจาก f0 ไป f1 (ทำให้ได้เสียงวูบ)"""
    f = np.geomspace(f0, f1, len(x))
    a = 1 - np.exp(-2 * np.pi * f / SR)
    y, s = np.zeros_like(x), 0.0
    for k in range(len(x)):
        s += a[k] * (x[k] - s); y[k] = s
    return y


def whoosh(d=0.38):
    n = int(SR * d); tt = np.linspace(0, 1, n)
    env = np.sin(np.pi * tt ** 0.7) ** 2
    up = lowpass_sweep(rng.normal(size=n), 300, 6000)
    return up * env / (np.abs(up).max() + 1e-9)


def pop():
    n = int(SR * 0.09); tt = np.arange(n) / SR
    freq = 320 + 700 * np.exp(-tt / 0.012)
    s = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-tt / 0.025)
    s[:60] += rng.normal(size=60) * np.linspace(0.5, 0, 60)
    return s


def tick():
    n = int(SR * 0.03); tt = np.arange(n) / SR
    x = rng.normal(size=n); x = np.diff(x, prepend=0)          # ตัดเสียงทุ้ม เหลือแต่เสียงแหลมสั้น ๆ
    return x * np.exp(-tt / 0.006) * 0.5


def boom():
    n = int(SR * 0.5); tt = np.arange(n) / SR
    freq = 45 + 90 * np.exp(-tt / 0.05)
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-tt / 0.18)


def ding():
    n = int(SR * 1.6); tt = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d)
            for f, a, d in [(1318.5, 1.0, 0.7), (1975.5, 0.5, 0.5), (2637, 0.25, 0.3), (659.3, 0.3, 0.9)])
    s2 = np.zeros(n); k = int(SR * 0.09)                        # กริ๊ง 2 จังหวะ
    s2[k:] = s[: n - k] * 0.7
    return (s + s2) * np.minimum(1, tt / 0.003)


def simmer(d):
    """ซุปเดือด: ฟองแตกปุด ๆ แบบสุ่ม + เสียงฟู่เบา ๆ ข้างหลัง"""
    n = int(SR * d); x = np.zeros(n)
    for _ in range(int(d * 28)):
        ln = int(SR * rng.uniform(0.012, 0.035)); tt = np.arange(ln) / SR
        f0 = rng.uniform(250, 700)
        b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.5 * tt / tt[-1])) / SR) * np.exp(-tt / (ln / SR / 3))
        st = rng.integers(0, max(1, n - ln)); x[st:st + ln] += b * rng.uniform(0.2, 0.7)
    hiss = lowpass_sweep(rng.normal(size=n), 2500, 2500) * 0.12
    env = np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (SR * 0.15))
    return (x + hiss) * env


for ev in events:
    kind, t = ev[0], ev[1]
    if kind == 'whoosh':
        add(whoosh(), max(0, t - 0.25), 0.55, pan=-0.2)
    elif kind == 'pop':
        add(pop(), t, 0.5)
    elif kind == 'tick':
        add(tick(), t, 0.35, pan=0.15)
    elif kind == 'boom':
        add(boom(), t, 0.8)
    elif kind == 'ding':
        add(ding(), t, 0.35)
    elif kind == 'simmer':
        add(simmer(ev[2]), t, 0.45)

mix = np.stack([L, R], 1)[: int(SR * total)]
mix /= max(1e-9, np.abs(mix).max()) / 0.85
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('sfx ok', len(events), 'เสียง')
