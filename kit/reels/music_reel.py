"""Música original para los reels del test de perfil: colchón de cuerdas, arpegio suave, campana y golpe grave en cada corte, cierre en Re mayor.
Uso: music_reel.py salida.wav DURACION "corte1,corte2,..."   (cortes en segundos, sin el 0 ni el final)"""
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve
OUT = sys.argv[1]; D = float(sys.argv[2]); CUTS = [float(x) for x in sys.argv[3].split(",") if x]
SR = 48000; N = int(SR * D); rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
def put(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig)); s = sig[:j - i] * gain
    L[i:j] += s * np.cos((pan + 1) * np.pi / 4) * 1.41; R[i:j] += s * np.sin((pan + 1) * np.pi / 4) * 1.41
def lp(x, fc, order=2): return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)
def saw(f, n, ph=0.0): return 2 * ((f * np.arange(n) / SR + ph) % 1.0) - 1
def env(n, a, r):
    e = np.ones(n); na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na: e[:na] = np.linspace(0, 1, na) ** 1.5
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** 1.2
    return e
CH = {'Dm': [38, 45, 50, 53, 57, 62], 'Bb': [34, 41, 46, 50, 53, 58], 'F': [41, 48, 53, 57, 60, 65], 'C': [36, 43, 48, 52, 55, 60],
      'Gm': [31, 38, 43, 46, 50, 55], 'A': [33, 40, 45, 49, 52, 57], 'D': [38, 45, 50, 54, 57, 62, 66]}
edges = [0.0] + CUTS + [D]; names = ['Dm', 'Bb', 'F', 'C', 'Gm', 'A']
plan = [(edges[i], edges[i + 1], 'D' if i == len(edges) - 2 else names[i % len(names)]) for i in range(len(edges) - 1)]
# colchón de cuerdas
for a, b, name in plan:
    n = int((b - a + 0.9) * SR)
    for k, m in enumerate(CH[name]):
        v = np.zeros(n)
        for det in (-0.12, 0.0, 0.11): v += saw(hz(m) * 2 ** (det / 12), n, rng.random())
        v = lp(v, 750 + 500 * (name == 'D') + 250 * (k > 3), 2) * env(n, 1.4 if a == 0 else 0.6, 0.9)
        put(v * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * np.arange(n) / SR + k)), a, pan=-0.6 + 1.2 * k / (len(CH[name]) - 1), gain=(0.05 if m < 45 else 0.034) * (1.4 if name == 'D' else 1.0))
# arpegio suave (corcheas a 100 pulsos por minuto), desde el primer corte
def pluck(m, dur=0.5, bright=1700):
    n = int(dur * SR); x = saw(hz(m), n) + 0.5 * saw(hz(m + 12), n, 0.3)
    return lp(x, bright, 2) * np.exp(-np.arange(n) / SR * 7) * env(n, 0.004, 0.05)
step = 0.3; pat = [2, 3, 4, 5, 4, 3]
for a, b, name in plan:
    if a == 0: continue
    t = a; k = 0; tones = CH[name]
    while t < b - 0.02:
        m = tones[pat[k % len(pat)] % len(tones)] + 12
        put(pluck(m, bright=1500 + 600 * (name == 'D')), t, pan=0.35 * np.sin(k * 1.3), gain=0.10 * (1.0 if k % 2 == 0 else 0.7)); t += step; k += 1
# golpe grave y campana en cada corte
def boom():
    n = int(1.3 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-tt * 18)) / SR) * np.exp(-tt * 3.6) + lp(rng.standard_normal(n), 700) * np.exp(-tt * 30) * 0.5
def bell(m, dur=2.6):
    n = int(dur * SR); tt = np.arange(n) / SR; f = hz(m)
    return sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt * d) for r, a, d in [(1, 1, 2.2), (2.76, .45, 3.4), (5.4, .22, 5.0), (8.9, .1, 7.0)]) * env(n, 0.003, 0.3)
put(boom(), 0.02, gain=0.32)
for i, c in enumerate(CUTS):
    last = i == len(CUTS) - 1
    put(boom(), c + 0.01, gain=0.42 if last else 0.3)
    put(bell(86 if last else [81, 77, 84, 79, 82][i % 5]), c, pan=0.2 if i % 2 else -0.2, gain=0.10 if last else 0.07)
# reverberación simple y salida
ir_n = int(1.7 * SR); ir = lp(rng.standard_normal(ir_n), 5000) * np.exp(-np.arange(ir_n) / SR * 3.2); ir /= np.sqrt(np.sum(ir ** 2))
L = L + 0.2 * fftconvolve(L, ir)[:N]; R = R + 0.2 * fftconvolve(R, ir[::-1] * 0.98)[:N]
fo = int(1.1 * SR); L[-fo:] *= np.linspace(1, 0, fo) ** 1.5; R[-fo:] *= np.linspace(1, 0, fo) ** 1.5
pk = max(np.abs(L).max(), np.abs(R).max()); g = 0.84 / pk
st = np.clip(np.stack([L, R], 1) * g, -1, 1)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
print("música", OUT, round(D, 2), "s · pico", round(float(np.abs(st).max()), 2), "· rms", round(float(np.sqrt(np.mean(st ** 2))), 3))
