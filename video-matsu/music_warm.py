# เพลงอบอุ่นสำหรับคลิปวันพ่อ (แต่งเอง ไม่ติดลิขสิทธิ์) 72 BPM คีย์ D เมเจอร์
# เปียโนดีดไล่โน้ตเบา ๆ + เสียงเครื่องสายพื้นหลัง + ทำนองเปียโนเสียงสูง
# ตอนขึ้นฉากโลโก้ (จุดตัดสุดท้าย) จบด้วยคอร์ดใหญ่และเสียงกระดิ่งใส ๆ แล้วค่อย ๆ เงียบ
# วิธีใช้: python3 music_warm.py ไฟล์ผลลัพธ์.wav ความยาว(วินาที) จุดตัด1 จุดตัด2 ...
import sys, wave
import numpy as np

SR = 48000
out_path, total = sys.argv[1], float(sys.argv[2])
cuts = [float(x) for x in sys.argv[3:]]
END = cuts[-1]
N = int(SR * (total + 0.1))
BEAT = 60 / 72
rng = np.random.default_rng(5)
L, R = np.zeros(N), np.zeros(N)


def add(sig, t, vol=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0:
        return
    sig = sig[: N - i] * vol
    L[i:i + len(sig)] += sig * (1 - max(0, pan))
    R[i:i + len(sig)] += sig * (1 + min(0, pan))


def hz(n):
    names = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
    k = names[n[0]] + (1 if '#' in n else 0) + 12 * (int(n[-1]) + 1)
    return 440 * 2 ** ((k - 69) / 12)


def piano(n, dur=2.5):
    m = int(SR * dur); t = np.arange(m) / SR; f = hz(n)
    s = np.zeros(m)
    for h, a in [(1, 1), (2, 0.45), (3, 0.18), (4, 0.09), (5, 0.04)]:
        fh = f * h * (1 + 0.0004 * h * h)                  # สายเปียโนเพี้ยนนิด ๆ ให้เสียงจริง
        s += a * np.sin(2 * np.pi * fh * t) * np.exp(-t * (1.1 + 0.9 * h))
    s *= np.minimum(1, t / 0.004)
    s[-600:] *= np.linspace(1, 0, 600)
    return s * 0.3


def strings(notes, dur):
    m = int(SR * dur); t = np.arange(m) / SR; s = np.zeros(m)
    for n in notes:
        for d in (-0.12, 0, 0.12):                          # หลายเสียงเพี้ยนกันนิด ๆ ให้นุ่มเหมือนวง
            ph = 2 * np.pi * hz(n) * (1 + d / 100) * t + rng.uniform(0, 6)
            s += sum(np.sin(k * ph) / k ** 1.6 for k in range(1, 7))
    X = np.fft.rfft(s); fr = np.fft.rfftfreq(m, 1 / SR)
    s = np.fft.irfft(X / (1 + (fr / 1400) ** 4), m)        # ตัดเสียงแหลมออกให้อุ่น
    a = np.minimum(1, t / 0.9) * np.minimum(1, (dur - t) / 0.8).clip(0)
    return s * a / (len(notes) * 3) * 0.55


def bell(n, dur=4.0):
    m = int(SR * dur); t = np.arange(m) / SR; f = hz(n)
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3)
    return s * np.exp(-t * 0.9) * np.minimum(1, t / 0.003) * 0.22


# คอร์ดทีละห้อง (4 จังหวะ): เสียงต่ำ, โน้ตในคอร์ด
CHORDS = [('D2', ['D3', 'A3', 'F#4']), ('A1', ['C#3', 'E3', 'A3']),
          ('B1', ['D3', 'F#3', 'B3']), ('G1', ['D3', 'G3', 'B3'])]
MELODY = [['F#5', None, 'E5', 'D5'], ['E5', None, 'C#5', 'A4'],
          ['D5', None, 'F#5', 'B4'], ['B4', 'D5', None, 'A4']]
BAR = 4 * BEAT

t, k = 0.0, 0
while t < END - 0.05:
    bass, ch = CHORDS[k % 4]
    span = min(BAR, END - t)
    add(piano(bass, 3.0), t, 0.55)
    add(strings([bass[0] + '3'] + ch, span + 0.6), t, 0.8)
    arp = [ch[0], ch[1], ch[2], ch[1]] * 2
    for j, n in enumerate(arp):                            # ไล่โน้ตเป็นเขบ็ตหนึ่งชั้น
        tt = t + j * BEAT / 2
        if tt < END - 0.1:
            add(piano(n, 1.6), tt, 0.32 + 0.06 * (j % 2 == 0), pan=0.25 * (1 if j % 2 else -1))
    if k >= 1:                                             # ทำนองเข้ามาตั้งแต่ห้องที่ 2
        for j, n in enumerate(MELODY[k % 4]):
            tt = t + j * BEAT
            if n and tt < END - 0.2:
                add(piano(n, 2.2), tt, 0.42, pan=0.1)
    t += BAR; k += 1

# ปิดท้าย: คอร์ด D ใหญ่ + กระดิ่ง ตรงจังหวะขึ้นโลโก้
for n, v in [('D2', 0.6), ('A2', 0.4), ('D3', 0.4), ('F#3', 0.35), ('A3', 0.35), ('D4', 0.3)]:
    add(piano(n, 5.0), END, v)
add(strings(['D3', 'A3', 'D4', 'F#4'], total - END + 0.5), END - 0.15, 0.9)
for j, n in enumerate(['A5', 'D6', 'F#6']):
    add(bell(n), END + j * 0.12, 0.6, pan=(j - 1) * 0.3)

# เสียงก้องห้องเล็กน้อย
for d, g in [(0.031, 0.22), (0.047, 0.18), (0.071, 0.14), (0.113, 0.1), (0.167, 0.07)]:
    i = int(d * SR)
    L[i:] += g * R[:-i].copy(); R[i:] += g * L[:-i].copy()

mix = np.stack([L, R], 1)
fade = int(SR * 0.6)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.abs(mix).max() + 1e-9
mix *= 0.85
with wave.open(out_path, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
