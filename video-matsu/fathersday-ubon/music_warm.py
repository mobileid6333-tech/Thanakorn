# เพลงอบอุ่นสำหรับคลิปวันพ่อ (แต่งเอง ไม่ติดลิขสิทธิ์) 76 BPM คีย์ D เมเจอร์
# เปียโนไล่โน้ตนุ่ม ๆ + เสียงเครื่องสายพื้นหลัง + เบสเบา ๆ + เสียงกระดิ่งเล็ก ๆ ตอนขึ้นฉากปิดท้าย
# วิธีใช้: python3 music_warm.py ไฟล์ผลลัพธ์.wav ความยาว(วินาที) จุดขึ้นฉากปิดท้าย(วินาที)
import sys, wave
import numpy as np

SR = 48000
out_path, total, END = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
N = int(SR * (total + 0.2))
BEAT = 60 / 76
rng = np.random.default_rng(5)
L, R = np.zeros(N), np.zeros(N)


def add(sig, t, vol=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    s = sig[: N - i] * vol
    L[i:i + len(s)] += s * (1 - max(0, pan))
    R[i:i + len(s)] += s * (1 + min(0, pan))


def hz(n):
    names = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    k = names[n[0]] + (1 if '#' in n else 0) + 12 * (int(n[-1]) + 1)
    return 440 * 2 ** ((k - 69) / 12)


def lowpass(x, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / hi) ** 4), len(x))


_pc = {}
def piano(n, dur=2.6):
    if (n, dur) in _pc:
        return _pc[(n, dur)]
    f0 = hz(n)
    t = np.arange(int(SR * dur)) / SR
    s = np.zeros_like(t)
    for h in range(1, 9):
        fh = f0 * h * np.sqrt(1 + 0.0004 * h * h)        # ความเพี้ยนเล็กน้อยแบบสายเปียโนจริง
        if fh > 9000:
            break
        s += (0.7 ** (h - 1)) * np.sin(2 * np.pi * fh * t) * np.exp(-t * (1.2 + 0.6 * h))
    s += 0.25 * np.sin(2 * np.pi * f0 * 1.003 * t) * np.exp(-t * 0.9)   # เสียงก้องหวาน
    s *= np.minimum(1, t / 0.006)                                       # หัวโน้ตนุ่ม
    tail = int(SR * 0.3)
    s[-tail:] *= np.linspace(1, 0, tail)
    _pc[(n, dur)] = s / np.max(np.abs(s))
    return _pc[(n, dur)]


def pad(notes, dur):
    t = np.arange(int(SR * dur)) / SR
    s = np.zeros_like(t)
    for n in notes:
        for d in (-0.15, 0.15):
            f = hz(n) * 2 ** (d / 12)
            ph = 2 * np.pi * f * t + rng.uniform(0, 6)
            s += sum(np.sin(k * ph) / k for k in range(1, 7))      # เครื่องสายแบบนุ่ม
    s = lowpass(s, 1400)
    a = int(SR * 0.9)
    e = np.ones_like(t); e[:a] = np.linspace(0, 1, a); e[-a:] = np.linspace(1, 0, a)
    return s * e / (np.max(np.abs(s)) + 1e-9)


def bass(n, dur):
    t = np.arange(int(SR * dur)) / SR
    f = hz(n)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    return s * np.minimum(1, t / 0.02) * np.exp(-t * 0.8)


def bell(n):
    t = np.arange(int(SR * 3)) / SR
    f = hz(n)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t * 1.5)


# คอร์ด D – A/C# – Bm – G (วนไป) จบด้วย D
CHORDS = [(['D3', 'A3', 'D4', 'F#4'], 'D2'), (['C#3', 'A3', 'C#4', 'E4'], 'C#2'),
          (['B2', 'F#3', 'B3', 'D4'], 'B1'), (['G2', 'D3', 'G3', 'B3'], 'G1')]
MELODY = ['F#5', 'E5', 'D5', 'E5', 'A4', None, 'C#5', 'E5', 'D5', 'C#5', 'B4', 'F#4',
          'D5', 'C#5', 'B4', 'A4']
BAR = 4 * BEAT
t, bar = 0.0, 0
while t < END - 0.05:
    notes, b = CHORDS[bar % 4]
    length = min(BAR, END - t)
    add(pad(notes[1:], length + 0.8), t, 0.10, 0)
    add(bass(b, length), t, 0.22)
    for k in range(8):                                           # ไล่โน้ตเปียโนเป็นคู่ ๆ
        tt = t + k * BEAT / 2
        if tt >= END - 0.05:
            break
        n = notes[[0, 2, 1, 3, 2, 1, 3, 2][k]]
        add(piano(n), tt, 0.17 if k % 2 == 0 else 0.12, pan=-0.25 + 0.5 * (k % 2))
    if bar >= 1:                                                  # ทำนองเริ่มบาร์ที่ 2
        for k in range(4):
            m = MELODY[(bar * 4 + k) % len(MELODY)]
            tt = t + k * BEAT
            if m and tt < END - 0.05:
                add(piano(m, 3.0), tt, 0.20, 0.1)
    t += BAR; bar += 1

# ฉากปิดท้าย: คอร์ด D เต็ม ๆ + กระดิ่ง แล้วค่อย ๆ จาง
end_len = total - END + 0.2
add(pad(['D3', 'A3', 'D4', 'F#4', 'A4'], end_len + 0.5), END, 0.14)
add(bass('D2', end_len), END, 0.25)
for k, n in enumerate(['D4', 'F#4', 'A4', 'D5', 'F#5']):
    add(piano(n, 3.5), END + k * 0.11, 0.17)
add(bell('A6'), END, 0.07, -0.3)
add(bell('D7'), END + 0.35, 0.05, 0.3)

mix = np.stack([L, R], 1)
fade = int(SR * 1.2)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
with wave.open(out_path, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix[: int(SR * total)] * 32767).astype('<i2').tobytes())
