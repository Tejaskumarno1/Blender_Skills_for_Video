"""Ep04 v4 SOUND DESIGN, synthesised locally with numpy (NO paid credits, no generated music). Writes Audio\\sfx_v4\\sfx_mix.wav
(one stereo bed: room tone + whooshes on the whips + impacts + footsteps + loop pings + lock click + neon buzz).
Timing comes from Scripts\\sfx_events.json written by build_ep04_v4.py, so every sound sits on its picture.
The room tone ducks at the LOWEST point (beats 20-21): the quiet is part of the drama. Music is NOT made (needs the owner's go).
  python make_sfx_ep04_v4.py"""
import json, os, math, wave
import numpy as np
R = r"D:\NotJustTej_Ep04_v2"; OUT = R + r"\Audio\sfx_v4"; os.makedirs(OUT, exist_ok=True)
SR = 44100; FPS = 24; ev = json.load(open(R + r"\Scripts\sfx_events.json")); F0 = ev["beats"]
total_f = F0[-1] + 12; N = int((total_f / FPS + 1.0) * SR); mix = np.zeros((N, 2), np.float32); rng = np.random.default_rng(11)
def lp(x, fc):                                   # FFT low-pass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > fc] = 0; return np.fft.irfft(X, len(x))
def hp(x, fc): return x - lp(x, fc)
def add(sig, t, gain=1.0, pan=0.0):
    i0 = int(t * SR)
    if i0 < 0 or i0 >= N: return
    n = min(len(sig), N - i0); l = gain * (1 - max(0, pan)); r = gain * (1 + min(0, pan))
    mix[i0:i0 + n, 0] += sig[:n] * l; mix[i0:i0 + n, 1] += sig[:n] * r
def env(n, a=0.01, d=0.3, p=2.0):
    t = np.arange(n) / SR; e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-t / d) ** p; return e.astype(np.float32)
def noise(n): return rng.standard_normal(n).astype(np.float32)
def whoosh(mag):
    n = int(SR * (0.30 + min(0.25, mag * 0.012))); t = np.arange(n) / SR; x = noise(n)
    bell = np.sin(np.pi * t / t[-1]) ** 2; band = hp(lp(x, 2400 + 3000 * 0), 300)
    sw = lp(x, 900) * (1 - t / t[-1]) + hp(lp(x, 5000), 1200) * (t / t[-1]); return (0.55 * band + 0.45 * sw) * bell
def thump(f0=72, f1=38, d=0.28, n=None):
    n = n or int(SR * d * 3); t = np.arange(n) / SR; ph = 2 * np.pi * (f1 * t + (f0 - f1) * d * (1 - np.exp(-t / d))); return np.sin(ph) * env(n, 0.002, d, 1.0)
def crack(d=0.12):
    n = int(SR * d * 4); return hp(noise(n), 1800) * env(n, 0.001, d, 1.0)
def reverb(x, delays=(0.047, 0.083, 0.131), g=(0.38, 0.26, 0.16)):
    y = np.zeros(len(x) + int(SR * 0.3), np.float32); y[:len(x)] += x
    for d, gg in zip(delays, g): k = int(SR * d); y[k:k + len(x)] += x * gg
    return y
def step():
    n = int(SR * 0.09); return (lp(noise(n), 900) * env(n, 0.001, 0.02, 1.0) * 0.9 + thump(110, 70, 0.04, n) * 0.8)
def ping(freq, d=0.9):
    n = int(SR * d * 3); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2.01 * t) + 0.15 * np.sin(2 * np.pi * freq * 3.02 * t)) * env(n, 0.003, d * 0.4, 1.0)
def tear():
    n = int(SR * 0.32); t = np.arange(n) / SR; x = hp(noise(n), 1500) * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 70 * t))); return x * env(n, 0.005, 0.2, 1.0)
def flutter(d=0.55):
    n = int(SR * d); t = np.arange(n) / SR; x = hp(lp(noise(n), 6000), 800) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * (14 + 10 * t) * t))); return x * env(n, 0.01, d * 0.4, 1.0)
def buzz(d=1.0):
    n = int(SR * d); t = np.arange(n) / SR; saw = 2 * ((120 * t) % 1.0) - 1; return (0.5 * saw + 0.3 * np.sin(2 * np.pi * 240 * t)) * env(n, 0.004, d * 0.35, 1.0) * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * t))
def S_(*xs):
    n = max(len(x) for x in xs); o = np.zeros(n, np.float32)
    for x in xs: o[:len(x)] += x
    return o
def tcl(f): return (f - 1) / FPS
# --- room tone (ducked at the lowest point)
n = N; rt = lp(noise(n), 500) * 0.5 + 0.12 * np.sin(2 * np.pi * 60 * np.arange(n) / SR) + 0.05 * np.sin(2 * np.pi * 120 * np.arange(n) / SR)
g = np.ones(n, np.float32)
for fa, fb, lev in ((F0[19] - 6, F0[21] + 12, 0.30),):
    a, b = int(tcl(fa) * SR), int(tcl(fb) * SR); g[a:b] = lev; k = int(0.3 * SR); g[a - k:a] = np.linspace(1, lev, k); g[b:b + k] = np.linspace(lev, 1, k)
mix[:, 0] += rt * g * 0.05; mix[:, 1] += np.roll(rt, 900) * g * 0.05
# --- events
for f, mag in ev["whips"]: add(whoosh(mag), tcl(f) - 0.05, 0.55)
for f in ev["strikes"]: add(step(), tcl(f), 0.5, pan=rng.uniform(-0.2, 0.2))
add(reverb(S_(thump(60, 30, 0.45) * 1.0, crack(0.2) * 0.3)), tcl(1) + 0.02, 1.0)                         # the title hit on the hook frame
for f in ev["burst"]: add(flutter(), tcl(f), 0.5)
b = ev["bang"]; add(reverb(S_(thump(80, 36, 0.34) * 1.2, crack(0.15) * 0.9)), tcl(b), 1.0); add(flutter(0.8), tcl(b) + 0.05, 0.4)
fl = ev["fall"]; add(S_(thump(65, 34, 0.22) * 0.9, lp(noise(int(SR * 0.3)), 1200) * env(int(SR * 0.3), 0.01, 0.12, 1.0) * 0.4), tcl(fl), 0.95)
add(tear(), tcl(ev["tape"]), 0.7)
for k_, fr in enumerate(ev["tw"]): add(ping([523.25, 587.33, 659.25, 783.99, 880.0][k_ % 5]), tcl(fr), 0.38, pan=(k_ - 2) * 0.15)
add(ping(1046.5, 1.2), tcl(ev["tw"][4]) + 0.55 if ev["tw"] else 0, 0.25)
lk = ev["lock"]; add(hp(noise(int(SR * 0.04)), 2500) * env(int(SR * 0.04), 0.0005, 0.01, 1.0), tcl(lk) + 0.3, 0.8); add(hp(noise(int(SR * 0.05)), 1800) * env(int(SR * 0.05), 0.0005, 0.012, 1.0), tcl(lk) + 0.42, 0.7)
add(buzz(1.2), tcl(ev["neon"]), 0.5)
pk = float(np.abs(mix).max()); mix *= 0.8 / max(pk, 1e-6)                                              # peak ~ -2 dBFS before the VSE volume
rms = math.sqrt(float((mix ** 2).mean()))
with wave.open(OUT + r"\sfx_mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
print("SFX bed written: %.1f s, peak -2 dB, rms %.1f dBFS, whips %d, steps %d" % (N / SR, 20 * math.log10(rms + 1e-9), len(ev["whips"]), len(ev["strikes"])))
