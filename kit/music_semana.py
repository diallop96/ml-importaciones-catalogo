"""Música original estilo tráiler para el video semanal (35 s, cortes en 4,5 · 13 · 21,5 · 30 s). Uso: music_semana.py salida.wav [--navidad]
Cuerdas, ostinato grave, tambores tipo taiko, 'braams' de metales, campanas, crescendo y golpe final en Re mayor."""
import numpy as np, wave, sys
NAVIDAD = "--navidad" in sys.argv
OUTWAV = [a for a in sys.argv[1:] if not a.startswith("--")][0] if any(not a.startswith("--") for a in sys.argv[1:]) else "musica.wav"
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; D = 35.0; N = int(SR * D)
rng = np.random.default_rng(11)
L = np.zeros(N); R = np.zeros(N)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)

def put(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * np.cos((pan + 1) * np.pi / 4) * 1.41; R[i:j] += s * np.sin((pan + 1) * np.pi / 4) * 1.41

def lp(x, fc, order=2): return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)
def hp(x, fc, order=2): return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)
def saw(f, n, ph=0.0): return 2 * ((f * np.arange(n) / SR + ph) % 1.0) - 1
def env(n, a, r):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na) ** 1.5
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** 1.2
    return e

# ---------------- acordes (cuerdas) ----------------
CH = {'Dm': [38, 45, 50, 53, 57, 62], 'Bb': [34, 41, 46, 50, 53, 58], 'F': [41, 48, 53, 57, 60, 65], 'C': [36, 43, 48, 52, 55, 60],
      'Gm': [31, 38, 43, 46, 50, 55], 'A': [33, 40, 45, 49, 52, 57], 'Asus': [33, 40, 45, 50, 52, 57], 'D': [38, 45, 50, 54, 57, 62, 66]}
plan = [(0.0, 4.5, 'Dm'), (4.5, 8.75, 'Dm'), (8.75, 13.0, 'Bb'), (13.0, 17.25, 'F'), (17.25, 21.5, 'C'), (21.5, 25.75, 'Dm'),
        (25.75, 28.0, 'Bb'), (28.0, 30.0, 'A'), (30.0, 35.0, 'D')]
for a, b, name in plan:
    n = int((b - a + 0.9) * SR)
    for k, m in enumerate(CH[name]):
        f = hz(m); voice = np.zeros(n)
        for det in (-0.12, 0.0, 0.11):                     # cuerdas "supersaw" desafinadas
            voice += saw(f * 2 ** (det / 12), n, rng.random())
        cutoff = 900 + 700 * (name in ('A', 'Asus', 'D')) + 300 * (k > 3)
        voice = lp(voice, cutoff, 2) * env(n, 0.5 if a > 0 else 1.6, 0.9)
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * np.arange(n) / SR + k)
        g = (0.05 if m < 45 else 0.035) * (1.5 if name == 'D' else 1.0)
        put(voice * vib, a, pan=(-0.6 + 1.2 * k / max(1, len(CH[name]) - 1)), gain=g)

# ---------------- ostinato grave (corcheas) ----------------
roots = {'Dm': 38, 'Bb': 34, 'F': 41, 'C': 36, 'Gm': 31, 'A': 33}
def pluck(m, dur=0.22, bright=1400):
    n = int(dur * SR); x = saw(hz(m), n) + 0.6 * saw(hz(m + 12), n, 0.3)
    return lp(x, bright, 2) * np.exp(-np.arange(n) / SR * 9) * env(n, 0.004, 0.03)
for a, b, name in plan:
    if name not in roots or a < 4.5 or a >= 28.0: continue
    t = a; step = 0.25; k = 0
    while t < b - 0.01:
        acc = 1.0 if k % 2 == 0 else 0.7
        bright = 1200 + (900 if a >= 21.5 else 0)
        put(pluck(roots[name], bright=bright), t, pan=-0.2, gain=0.22 * acc)
        put(pluck(roots[name] + 12, bright=bright), t + 0.005, pan=0.25, gain=0.12 * acc)
        t += step; k += 1

# ---------------- tambores ----------------
def taiko(big=1.0):
    n = int(1.4 * SR); tt = np.arange(n) / SR
    f = 48 + 70 * np.exp(-tt * 18); body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * (3.2 / big))
    skin = lp(rng.standard_normal(n), 900) * np.exp(-tt * 28) * 0.8
    return (body + skin) * big
def tom():
    n = int(0.5 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * np.cumsum(90 + 60 * np.exp(-tt * 25)) / SR) * np.exp(-tt * 7) + lp(rng.standard_normal(n), 2500) * np.exp(-tt * 40) * 0.4)
cuts = [0.0, 4.5, 13.0, 21.5, 30.0]
for c in cuts: put(taiko(1.4), c + 0.02, gain=0.55)
for a, b in [(4.5, 28.0)]:
    t = a + 1.0
    while t < b - 0.1:
        if all(abs(t - c) > 0.2 for c in cuts): put(taiko(0.8), t, pan=0.1, gain=0.3)
        t += 1.0
t = 27.0                                                    # redoble que crece hacia el cierre
while t < 29.95:
    k = (t - 27.0) / 3.0
    put(tom(), t, pan=-0.3 if int(t * 4) % 2 else 0.3, gain=0.12 + 0.3 * k)
    t += 0.25 if k < 0.5 else 0.125

# ---------------- braams (metales graves) ----------------
def braam(ms, dur, open_t=0.25):
    n = int(dur * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for m in ms:
        for det in (-0.08, 0.07): x += saw(hz(m) * 2 ** (det / 12), n, rng.random())
    dark, bright = lp(x, 300, 2), lp(x, 2200, 2)
    mixk = np.clip(1 - tt / open_t, 0, 1) ** 0.7 * np.exp(-tt * 0.8)
    return (dark * (1 - mixk) * 0.6 + bright * mixk) * env(n, 0.02, dur * 0.6)
put(braam([26, 38, 45], 4.2), 0.05, gain=0.12)
put(braam([31, 43, 50], 2.0, 0.2), 21.5, gain=0.07)
put(braam([26, 38, 45, 50, 54], 4.9, 0.35), 30.0, gain=0.16)

# ---------------- campanas (motivo) ----------------
def bell(m, dur=2.4):
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * tt) + 0.45 * np.sin(2 * np.pi * f * 2.0 * tt) + 0.2 * np.sin(2 * np.pi * f * 3.01 * tt)) * np.exp(-tt * 2.2) * env(n, 0.003, 0.1)
for at, notes in [(4.75, [69, 74]), (13.25, [72, 77]), (21.75, [69, 74, 77]), (8.5, [81]), (17.0, [81]), (25.5, [81, 86])]:
    for i, m in enumerate(notes): put(bell(m), at + i * 0.25, pan=0.3 - 0.3 * i, gain=0.07)
for i, m in enumerate([74, 78, 81, 86]): put(bell(m, 2.9), 30.03 + i * 0.03, pan=-0.4 + 0.27 * i, gain=0.08)

# ---------------- precio: tensión, tics y crescendo ----------------
for c0 in (4.5, 13.0, 21.5):
    for k in range(10): put(bell(93, 0.12), c0 + 2.4 + k * 0.16, pan=(-1) ** k * 0.35, gain=0.04)
rn = int(2.0 * SR); rt = np.arange(rn) / SR
riser = hp(rng.standard_normal(rn), 1200) * (rt / 2.0) ** 2.4 * 0.5
riser += lp(saw(1, rn), 1) * 0                                # (reservado)
sweep = np.sin(2 * np.pi * np.cumsum(200 + 900 * (rt / 2.0) ** 2) / SR) * (rt / 2.0) ** 2 * 0.25
put(riser + sweep, 28.0, gain=0.5)
put(taiko(1.8), 30.0, gain=0.75)
# barridos suaves en los primeros planos
def whoosh(dur=1.2):
    n = int(dur * SR); x = rng.standard_normal(n); a = np.linspace(0.16, 0.02, n)
    y = np.empty(n); acc = 0.0
    for k in range(n): acc += a[k] * (x[k] - acc); y[k] = acc
    return y * np.sin(np.pi * np.arange(n) / n) ** 2 * 1.4
for c in [4.5, 13.0, 21.5]: put(whoosh(), c + 0.05, pan=0.4, gain=0.18)

if NAVIDAD:
    # ---------------- toque navideño: cascabeles de trineo y celesta ----------------
    def sleigh(n_bells=7):
        n = int(0.35 * SR); tt = np.arange(n) / SR; x = np.zeros(n)
        for b in range(n_bells):
            f = 2600 + rng.random() * 3800; off = int(rng.random() * 0.03 * SR)
            x[off:] += np.sin(2 * np.pi * f * tt[:n - off]) * np.exp(-tt[:n - off] * (28 + rng.random() * 20)) * (0.5 + rng.random())
        shake = hp(rng.standard_normal(n), 6000) * np.exp(-tt * 45) * 0.6
        return (x / n_bells + shake) * env(n, 0.002, 0.05)
    t = 0.6
    while t < 4.4: put(sleigh(), t, pan=0.35, gain=0.05); t += 0.5          # intro: suave, en negras
    t = 4.5
    while t < 27.9:                                                        # primeros planos: corcheas, acento en el tiempo
        k = int(round((t - 4.5) / 0.25))
        put(sleigh(5 if k % 2 else 8), t, pan=0.45 if k % 2 else 0.3, gain=0.035 if k % 2 else 0.06)
        t += 0.25
    def celesta(m, dur=1.6):
        n = int(dur * SR); tt = np.arange(n) / SR; f = hz(m)
        x = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 4.0 * tt) * np.exp(-tt * 6) + 0.12 * np.sin(2 * np.pi * f * 2.0 * tt)
        return x * np.exp(-tt * 3.2) * env(n, 0.002, 0.08)
    motif = [(0.0, 81), (0.25, 79), (0.5, 77), (0.75, 76), (1.0, 77), (1.5, 74)]   # motivo original, descendente
    for start in (1.0, 9.0, 17.5, 26.0):
        for dt, m in motif: put(celesta(m), start + dt, pan=-0.35, gain=0.05)
    for i, m in enumerate([86, 90, 93, 98]): put(celesta(m, 2.4), 30.05 + i * 0.09, pan=-0.5 + 0.33 * i, gain=0.06)
    for k in range(16): put(sleigh(9), 30.0 + k * 0.125, pan=(-1) ** k * 0.4, gain=0.05 * (1 - k / 16))


# ---------------- reverb de sala grande ----------------
mix = np.stack([L, R], 1)
irn = int(2.8 * SR); it = np.arange(irn) / SR
ir = np.stack([rng.standard_normal(irn), rng.standard_normal(irn)], 1) * np.exp(-it * 2.4)[:, None]
ir = np.stack([lp(ir[:, 0], 5000), lp(ir[:, 1], 5000)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(hp(mix[:, 0], 150), ir[:, 0])[:N], fftconvolve(hp(mix[:, 1], 150), ir[:, 1])[:N]], 1)
out = mix * 0.82 + wet * 0.45
# compresión suave + pico a -1 dBFS + fundido final
out = np.tanh(out / np.max(np.abs(out)) * 1.6)
t = np.arange(N) / SR
out *= np.clip((D - t) / 1.4, 0, 1)[:, None] * np.clip(t / 0.08, 0, 1)[:, None]
out *= 10 ** (-1.0 / 20) / np.max(np.abs(out))
with wave.open(OUTWAV, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print("ok")
