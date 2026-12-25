#!/usr/bin/env python3
"""Imperial Hot Pot Tycoon: procedural audio (18 WAVs). Needs numpy + scipy only.

Usage: python3 generate_audio.py   -> ./wav, ./AUDIO_MANIFEST.md, ./ImperialHotPot_Audio_WAVs.zip
All sounds are synthesized from maths; no samples are loaded.
"""
import os, wave, zlib, zipfile
from functools import lru_cache
import numpy as np
from scipy.signal import butter, sosfilt, lfilter
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 44100
BPM = 108
BEAT = SR * 60 // BPM          # exactly 24500 samples, so the grid has no drift
BAR = BEAT * 4
BARS = 32
LOOP_N = BAR * BARS            # 3,136,000 samples = 71.111 s (both BGMs identical)
CEIL = 0.8905                  # just under -1.0 dBFS
PENTA = {"D", "E", "F#", "A", "B"}
SEMI = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7,
        "G#": 8, "A": 9, "A#": 10, "B": 11}
OUT = os.path.dirname(os.path.abspath(__file__))
TAU = 2 * np.pi

RNG = np.random.default_rng(0)


def seed(name):
    global RNG
    RNG = np.random.default_rng(zlib.crc32(name.encode()))


def hz(note):
    name, octv = note[:-1], int(note[-1])
    return 440.0 * 2 ** ((SEMI[name] + 12 * (octv + 1) - 69) / 12)


# ------------------------------------------------------------------ primitives
def T(dur):
    return np.arange(int(dur * SR)) / SR


def noise(n):
    return RNG.uniform(-1, 1, n)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, min(hi, SR * 0.45)], "bandpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def ramp(x, a=0.003, r=0.01):
    """Raised-cosine attack and release."""
    x = x.copy()
    na, nr = min(int(a * SR), len(x)), min(int(r * SR), len(x))
    if na:
        x[:na] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, na))
    if nr:
        x[-nr:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, nr))
    return x


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-12)


def modal(f, dur, ratios, amps, taus, attack=0.001):
    """Sum of decaying (possibly inharmonic) partials."""
    t = T(dur)
    y = np.zeros_like(t)
    for r, a, tau in zip(ratios, amps, taus):
        if f * r < 16000:
            y += a * np.sin(TAU * f * r * t + RNG.uniform(0, 0.3)) * np.exp(-t / tau)
    return ramp(y, attack, min(0.02, dur / 4))


# ------------------------------------------------------------------ instruments
@lru_cache(maxsize=None)
def ks(f, dur, t60, bright, damp=0.35, pick=0.18):
    """Karplus-Strong string; all-pass fractional delay keeps high notes in tune."""
    n = int(dur * SR)
    period = SR / f
    N = int(period - damp - 0.1)
    d = period - damp - N                       # 0.1 .. 1.1 samples
    C = (1 - d) / (1 + d)
    g = 10 ** (-3 / (t60 * f))
    a = np.zeros(N + 3)
    a[0], a[1] = 1, C
    a[N] += -g * (1 - damp) * C
    a[N + 1] += -g * ((1 - damp) + damp * C)
    a[N + 2] += -g * damp
    rng = np.random.default_rng(int(f * 100) % 100000)
    L = int(period) + 1
    burst = lp(rng.uniform(-1, 1, L + 64), min(bright, 16000), 1)[64:]
    burst -= burst.mean()
    k = max(1, int(L * pick))
    burst[k:] -= 0.7 * burst[:-k].copy()        # pluck-position comb
    x = np.zeros(n)
    x[:min(L, n)] = burst[:min(L, n)]
    y = lfilter([1, C], a, x)
    y = hp(y, min(f * 0.5, 200), 1)
    return norm(ramp(y, 0.0015, min(0.12, dur / 3)))


def guzheng(f, dur=1.6, bright=6500):
    y = ks(round(f, 3), dur, 2.2, bright, 0.3, 0.13)
    t = T(dur)[:len(y)]
    return y * 0.85 + 0.15 * ramp(np.sin(TAU * f * t) * np.exp(-t / 0.35), 0.003, 0.05)


def yangqin(f, dur=0.8):
    a = ks(round(f * 1.0025, 3), dur, 1.1, 7500, 0.25, 0.09)
    b = ks(round(f / 1.0025, 3), dur, 1.0, 6000, 0.3, 0.11)
    return 0.5 * (a + b)


def bass(f, dur=1.0):
    t = T(dur)
    body = ramp((np.sin(TAU * f * t) + 0.3 * np.sin(TAU * 2 * f * t)) * np.exp(-t / 0.45), 0.006, 0.08)
    return 0.55 * ks(round(f, 3), dur, 1.4, 1400, 0.5, 0.25)[:len(t)] + 0.55 * body


def vib_phase(f, t, rate, depth, delay, scoop=0.0, start=None):
    v = depth * np.clip((t - delay) / 0.25, 0, 1) * np.sin(TAU * rate * t)
    freq = f * (1 + v) * (1 - scoop * np.exp(-t / 0.025))
    if start:                                   # portamento from previous note
        freq *= (start / f) ** np.exp(-t / 0.045)
    return TAU * np.cumsum(freq) / SR, v


def dizi(f, dur):
    """Bamboo flute: harmonics, breath noise, a little membrane (dimo) buzz."""
    t = T(dur)
    ph, v = vib_phase(f, t, 5.4, 0.008, 0.14, scoop=0.018)
    y = sum(a * np.sin(k * ph) for k, a in enumerate([1, .42, .26, .10, .07], 1) if k * f < 11000)
    buzz = sum(np.sin(k * ph) for k in (5, 6, 7) if k * f < 9000)
    y = y + 0.022 * buzz * (1 + 0.5 * np.sin(ph))
    y *= 1 + 6 * v
    breath = bp(noise(len(t)), f * 0.9, f * 1.15, 1) * 0.55 + bp(noise(len(t)), 2500, 7000) * 0.035
    y += breath * (1 + 2.5 * np.exp(-t / 0.03))
    env = 1 - 0.18 * np.exp(-((t - dur) / (dur * 0.6)) ** 2)
    return ramp(y * env, 0.028, min(0.07, dur / 3)) * 0.6


def erhu(f, dur, prev=None):
    """Bowed two-string fiddle: saw-like harmonics shaped by body formants."""
    t = T(dur)
    ph, _ = vib_phase(f, t, 5.7, 0.009, 0.22, start=prev)
    y = np.zeros_like(t)
    for k in range(1, 16):
        fk = f * k
        if fk > 6000:
            break
        form = 0.35 + sum(g * np.exp(-((fk - c) / w) ** 2)
                          for c, w, g in ((520, 220, 1.0), (1150, 300, 0.8), (2700, 600, 0.35)))
        y += form / k ** 1.15 * np.sin(k * ph)
    y += bp(noise(len(t)), 1500, 4500) * 0.025
    swell = 0.8 + 0.2 * np.sin(np.pi * np.clip(t / dur, 0, 1))
    return norm(ramp(lp(y, 4200) * swell, 0.09, min(0.18, dur / 3))) * 0.7


def pad(f, dur):
    t = T(dur)
    y = sum(np.sin(TAU * f * d * t) + 0.18 * np.sin(TAU * 2 * f * d * t) for d in (0.997, 1.003))
    return ramp(y * 0.4, 0.35, 0.5)


def muyu(f=880.0, dur=0.16):
    t = T(dur)
    ph = TAU * np.cumsum(f * (1 + 0.12 * np.exp(-t / 0.008))) / SR
    y = np.sin(ph) * np.exp(-t / 0.035) + 0.35 * np.sin(2.41 * ph) * np.exp(-t / 0.014)
    y += bp(noise(len(t)), 1500, 4000) * np.exp(-t / 0.003) * 0.5
    return ramp(y, 0.0008, 0.02)


def shaker(accent=1.0):
    t = T(0.11)
    return ramp(bp(noise(len(t)), 4500, 9500) * np.exp(-t / 0.028), 0.012, 0.02) * accent


def drum():
    t = T(0.45)
    ph = TAU * np.cumsum(92 + 60 * np.exp(-t / 0.03)) / SR
    y = np.sin(ph) * np.exp(-t / 0.12) + 0.3 * np.sin(1.59 * ph) * np.exp(-t / 0.06)
    y += lp(noise(len(t)), 1800) * np.exp(-t / 0.012) * 0.45
    return ramp(y, 0.002, 0.05)


def bell(f, dur=0.8, tau=0.3):
    return modal(f, dur, [1, 2.0, 2.76, 5.40], [1, .12, .28, .10],
                 [tau, tau * .6, tau * .4, tau * .18], 0.0015)


def marimba(f, dur=0.3, tau=0.08):
    return modal(f, dur, [1, 3.93, 9.2], [1, .28, .08], [tau, tau * .25, tau * .1], 0.001)


# ------------------------------------------------------------------ circular mix
class Loop:
    """Stereo loop buffer: anything running past the end wraps into bar 1."""

    def __init__(self):
        self.dry = np.zeros((LOOP_N, 2))
        self.send = np.zeros((LOOP_N, 2))
        self.pitches = []

    def add(self, y, beat, gain, pan=0.0, send=1.0, jitter=0.0):
        start = int(round(beat * BEAT))
        if jitter and beat % 4:
            start += int(RNG.uniform(-jitter, jitter) * SR)
        idx = (start + np.arange(len(y))) % LOOP_N
        ang = (pan + 1) * np.pi / 4
        for ch, p in enumerate((np.cos(ang), np.sin(ang))):
            np.add.at(self.dry[:, ch], idx, y * gain * p)
            np.add.at(self.send[:, ch], idx, y * gain * p * send)

    def note(self, inst, name, beat, gain, pan=0.0, send=1.0, role="tone", **kw):
        self.pitches.append((role, name[:-1]))
        self.add(inst(hz(name), **kw), beat, gain, pan, send, jitter=0.004)


def schroeder_ir(delays, t60=1.5, dur=2.0):
    n = int(dur * SR)
    imp = np.zeros(n)
    imp[int(0.012 * SR)] = 1
    out = np.zeros(n)
    for D in delays:
        g = 10 ** (-3 * D / SR / t60)
        y = imp.copy()
        for s in range(D, n, D):
            e = min(s + D, n)
            y[s:e] += g * y[s - D:e - D]
        out += y
    for D, g in ((225, 0.7), (556, 0.7)):
        a = np.zeros(D + 1); a[0] = 1; a[D] = -g
        b = np.zeros(D + 1); b[0] = -g; b[D] = 1
        out = lfilter(b, a, out)
    out = lp(hp(out, 180), 6000, 1)
    return out / np.sqrt(np.sum(out ** 2))


IR_L = (1557, 1617, 1491, 1422)
IR_R = (1580, 1640, 1514, 1445)


def fft_filter(x, lo=38.0, hi=13000.0):
    """Zero-phase circular filter, so it cannot break the loop seam."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    h = (f / lo) ** 4 / (1 + (f / lo) ** 4) / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * h[:, None], len(x), axis=0)


def limit(x, target_db, win, mode, rms_fn, iters=8):
    """Soft-clip + look-ahead peak limiter, iterated until loudness hits target."""
    x = x / (np.max(np.abs(x)) + 1e-12)
    gain = 10 ** (target_db / 20) / rms_fn(x)
    for _ in range(iters):
        y = x * gain
        knee = 0.7
        over = np.abs(y) > knee
        y = np.where(over, np.sign(y) * (knee + 0.5 * np.tanh((np.abs(y) - knee) / 0.5)), y)
        env = np.abs(y) if y.ndim == 1 else np.abs(y).max(axis=1)
        env = maximum_filter1d(env, win, mode=mode)
        g = np.minimum(1, CEIL / (env + 1e-12))
        g = uniform_filter1d(g, win, mode=mode)
        y = y * (g if y.ndim == 1 else g[:, None])
        gain *= 10 ** ((target_db - 20 * np.log10(rms_fn(y))) / 20)
    return np.clip(y, -CEIL, CEIL)


def rms(x):
    return float(np.sqrt(np.mean(x ** 2)))


def master_loop(L, wet):
    rev = np.zeros_like(L.send)
    for ch, d in enumerate((IR_L, IR_R)):
        ir = schroeder_ir(d)
        rev[:, ch] = np.fft.irfft(np.fft.rfft(L.send[:, ch]) * np.fft.rfft(ir, LOOP_N), LOOP_N)
    rev *= rms(L.send) / rms(rev)
    x = fft_filter((1 - wet) * L.dry + wet * rev)
    y = limit(x, -14.5, 441, "wrap", rms)
    y -= y.mean(axis=0)
    # Nudge the last 96 samples so the wrap-around step is tiny.
    k = 96
    d = y[0] - y[-1]
    step = np.clip(d, -0.002, 0.002)
    y[-k:] += (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k)))[:, None] * (d - step)
    y -= y.mean(axis=0)
    return y * (CEIL / np.abs(y).max())


# ------------------------------------------------------------------ composition
CHORDS = {  # root, fifth (bass) and a pentatonic-only upper voicing
    "D":  ("D3", "A3", ["D4", "F#4", "A4", "B4"]),
    "Bm": ("B2", "F#3", ["B3", "D4", "F#4", "B4"]),
    "G":  ("G2", "D3", ["B3", "D4", "E4", "A4"]),   # G lives in the bass only
    "A":  ("A2", "E3", ["A3", "B3", "E4", "A4"]),   # sus2 voicing: no C#
}
A_PROG = ["D", "Bm", "G", "A"] * 2
B_PROG = ["D", "A", "Bm", "G"] * 2
C_PROG = ["Bm", "G", "D", "A", "G", "D", "A", "A"]
PROG = A_PROG + B_PROG + A_PROG + C_PROG


def bars(*lines):
    """'F#5:.5 -:1 ...' -> [(note|None, beats)], each bar checked to be 4 beats."""
    out = []
    for i, line in enumerate(lines):
        notes = [(None if n == "-" else n, float(d)) for n, d in (s.split(":") for s in line.split())]
        assert abs(sum(d for _, d in notes) - 4) < 1e-9, (i, line)
        out.append(notes)
    return out


HOOK_A = bars(
    "F#5:.5 A5:.5 B5:1 A5:.5 F#5:.5 A5:1",
    "B5:.5 D6:.5 B5:.5 A5:.5 F#5:1.5 -:.5",
    "B5:1 A5:.5 B5:.5 D6:1 B5:.5 A5:.5",
    "E5:.5 F#5:.5 A5:.5 B5:.5 A5:1.5 -:.5",
    "F#5:.5 A5:.5 B5:1 A5:.5 F#5:.5 A5:1",
    "B5:.5 D6:.5 E6:.5 D6:.5 B5:1.5 -:.5",
    "D6:1 B5:.5 A5:.5 B5:.5 A5:.5 F#5:.5 E5:.5",
    "F#5:.5 E5:.5 F#5:.5 A5:.5 E5:1.5 -:.5")
PART_B = bars(
    "A5:1.5 F#5:.5 D5:1 E5:.5 F#5:.5",
    "E5:2 -:.5 A5:.5 B5:.5 A5:.5",
    "F#5:1.5 A5:.5 B5:1 D6:1",
    "B5:2 A5:.5 F#5:.5 E5:1",
    "A5:1.5 B5:.5 D6:1 E6:.5 F#6:.5",
    "E6:2 D6:.5 B5:.5 A5:1",
    "D6:1 B5:.5 A5:.5 F#5:1 A5:1",
    "B5:.5 A5:.5 F#5:.5 E5:.5 D5:1 -:1")
HOOK_A2 = HOOK_A[:3] + bars("E5:.5 F#5:.5 A5:.5 B5:.5 D6:1.5 -:.5") + HOOK_A[4:7] + bars(
    "F#5:.5 A5:.5 B5:.5 D6:.5 E6:1.5 -:.5")
PART_C = bars(
    "D6:.5 B5:.5 F#5:.5 B5:.5 D6:.5 E6:.5 D6:1",
    "B5:.5 A5:.5 B5:.5 D6:.5 B5:2",
    "F#6:1 E6:.5 D6:.5 A5:1 B5:.5 D6:.5",
    "E6:1.5 D6:.5 B5:.5 A5:.5 E5:1",
    "D6:.5 D6:.5 B5:.5 D6:.5 E6:1 D6:1",
    "A5:.5 B5:.5 A5:.5 F#5:.5 A5:2",
    "B5:.5 A5:.5 F#5:.5 E5:.5 F#5:.5 A5:.5 B5:.5 D6:.5",
    "E6:1 -:3")
MELODY = HOOK_A + PART_B + HOOK_A2 + PART_C
GLISS = ["D4", "E4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "B5", "D6"]


def theme():
    seed("theme")
    L = Loop()
    for i, (chord, mel) in enumerate(zip(PROG, MELODY)):
        t0 = i * 4
        root, fifth, voicing = CHORDS[chord]
        sect = i // 8                                   # 0=A 1=B 2=A' 3=C
        pos = 0.0
        for name, d in mel:
            if name:
                if sect == 3 and i < 26:                # guzheng takes the lead
                    L.note(guzheng, name, t0 + pos, 0.42, 0.05, role="melody", dur=1.4)
                else:
                    L.note(dizi, name, t0 + pos, 0.30, 0.05, 1.2, role="melody",
                           dur=d * 60 / BPM * 0.96)
                    if sect == 2 and pos % 1 == 0:      # A': guzheng doubles below
                        low = name[:-1] + str(int(name[-1]) - 1)
                        L.note(guzheng, low, t0 + pos, 0.16, -0.35, dur=1.2)
            pos += d
        L.note(bass, root, t0, 0.34, 0, 0.15, role="bass", dur=1.1)
        L.note(bass, fifth, t0 + 2, 0.27, 0, 0.15, role="bass", dur=0.9)
        L.note(bass, root, t0 + 3.5, 0.18, 0, 0.15, role="bass", dur=0.35)
        for k, n in enumerate(voicing[:3]):             # rolled guzheng chord
            L.note(guzheng, n, t0 + k * 0.06, 0.13, -0.4, dur=1.8, bright=4500)
        for k, idx in enumerate((1, 2, 3, 2)):          # yangqin off-beats
            n = voicing[idx]
            up = n[:-1] + str(int(n[-1]) + 1)
            L.note(yangqin, up, t0 + k + 0.5, 0.11 if sect != 1 else 0.085, 0.45)
        for b in (0, 2):
            L.add(drum(), t0 + b, 0.22 if b == 0 else 0.15, 0, 0.3)
        for b in (1, 3):
            L.add(muyu(hz("A5")), t0 + b, 0.11, 0.25, 0.8)
        if i % 2:
            L.add(muyu(hz("D6")), t0 + 3.5, 0.07, 0.3, 0.8)
        for k in range(8):
            L.add(shaker(1.0 if k % 2 else 0.55), t0 + k / 2, 0.055, -0.25, 0.4)
        if i % 8 == 7:                                  # turnaround glissando
            for k, n in enumerate(GLISS):
                L.note(guzheng, n, t0 + 2.5 + k * 0.135, 0.10 + 0.01 * k, -0.5 + k * 0.09, dur=1.3)
        if i % 8 == 0:
            L.note(bell, "D6", t0, 0.07, 0.5, dur=1.4, tau=0.5)
    return L


ERHU = bars(
    "F#4:2 A4:2", "B4:3 A4:1", "B4:2 D5:2", "E5:3 -:1",
    "F#5:2 E5:1 D5:1", "B4:4", "D5:2 B4:1 A4:1", "E4:3 -:1",
    "A4:3 F#4:1", "E4:2 A4:2", "B4:2 D5:1 F#5:1", "D5:2 B4:2",
    "A4:2 D5:2", "E5:3 B4:1", "D5:2 F#5:2", "E5:2 B4:1 -:1",
    "F#4:2 A4:2", "B4:2 D5:1 B4:1", "A4:2 B4:2", "A4:3 -:1",
    "D5:2 F#5:2", "E5:1 D5:1 B4:2", "B4:2 A4:1 F#4:1", "E4:3 -:1",
    "F#4:2 B4:2", "D5:3 B4:1", "A4:2 D5:2", "E5:3 -:1",
    "D5:2 E5:2", "F#5:3 D5:1", "E5:2 B4:2", "A4:2 E4:1 -:1")


def night():
    seed("night")
    L = Loop()
    prev = None
    for i, (chord, mel) in enumerate(zip(PROG, ERHU)):
        t0 = i * 4
        root, fifth, voicing = CHORDS[chord]
        pos = 0.0
        for name, d in mel:
            if name:
                L.note(erhu, name, t0 + pos, 0.22, 0.1, 1.4, role="melody",
                       dur=d * 60 / BPM * 1.02, prev=prev)
                prev = hz(name)
            else:
                prev = None
            pos += d
        L.note(bass, root, t0, 0.26, 0, 0.15, role="bass", dur=2.0)
        L.note(bass, fifth, t0 + 2, 0.16, 0, 0.15, role="bass", dur=1.4)
        for n in voicing[:3]:
            L.note(pad, n, t0, 0.030, 0.0, 1.5, dur=4 * 60 / BPM + 0.4)
        for k, n in enumerate(voicing):                 # shimmering rolls
            L.note(guzheng, n, t0 + k * 0.11, 0.17, -0.45 + 0.15 * k, 1.3, dur=2.4, bright=3800)
        for k, idx in enumerate((3, 2, 1)):
            n = voicing[idx]
            L.note(guzheng, n[:-1] + str(int(n[-1]) + 1), t0 + 2 + k * 0.5, 0.07,
                   0.4, 1.4, dur=1.6, bright=4200)
        for b in (1, 3):
            L.add(muyu(hz("D5"), 0.2), t0 + b, 0.13, 0.2, 1.0)
        L.add(drum(), t0, 0.12, 0, 0.3)
        if i % 2 == 0:                                  # wind chimes
            for k, n in enumerate(RNG.choice(["D6", "E6", "F#6", "A6", "B6"], 4, replace=False)):
                L.note(bell, str(n), t0 + 2.5 + k * 0.22, 0.030,
                       float(RNG.uniform(-0.8, 0.8)), 1.8, dur=1.6, tau=0.5)
    return L


# ------------------------------------------------------------------ SFX toolkit
class Sfx:
    def __init__(self, dur):
        self.n = int(dur * SR)
        self.x = np.zeros(self.n)

    def add(self, y, at=0.0, gain=1.0):
        s = int(at * SR)
        e = min(self.n, s + len(y))
        if e > s:
            self.x[s:e] += y[:e - s] * gain


def svf_sweep(x, freqs, q=1.4):
    """Band-pass with a moving centre frequency (state-variable filter)."""
    low = band = 0.0
    out = np.empty_like(x)
    fs = 2 * np.sin(np.pi * np.minimum(freqs, 7000) / SR)
    for i, (s, f) in enumerate(zip(x.tolist(), fs.tolist())):
        low += f * band
        high = s - low - band / q
        band += f * high
        out[i] = band
    return out


def whoosh(dur, f0, f1, peak=0.45):
    t = T(dur)
    u = t / dur
    env = np.where(u < peak, np.sin(np.pi / 2 * np.minimum(u / peak, 1)) ** 1.5,
                   np.cos(np.pi / 2 * (u - peak) / (1 - peak)) ** 2)
    return norm(svf_sweep(noise(len(t)), f0 * (f1 / f0) ** u) * env)


def bubble(f0, dur=0.07, rise=1.6):
    t = T(dur)
    ph = TAU * np.cumsum(f0 * (1 + rise * t / dur)) / SR
    return ramp(np.sin(ph) * np.exp(-t / (dur * 0.38)), 0.004, dur * 0.3)


def sizzle(dur, rate=90):
    t = T(dur)
    hiss = bp(noise(len(t)), 3000, 9500)
    flutter = np.abs(lp(noise(len(t)), 45))
    y = hiss * (0.45 + 0.55 * flutter / flutter.max())
    for _ in range(int(rate * dur)):
        at = RNG.integers(0, len(t) - 300)
        pop = bp(noise(300), RNG.uniform(1500, 3500), 8000) * np.exp(-np.arange(300) / RNG.uniform(20, 70))
        y[at:at + 300] += pop * RNG.uniform(0.5, 1.8)
    return norm(y)


def coin(f):
    y = modal(f, 0.22, [1, 2.32, 3.9], [1, .45, .2], [0.07, 0.035, 0.018], 0.0006)
    y[:220] += bp(noise(220), 4000, 10000) * np.exp(-np.arange(220) / 40) * 0.4
    return y


def clack(f=1150):
    t = T(0.07)
    y = modal(f, 0.07, [1, 2.13, 3.4], [1, .5, .25], [0.011, 0.007, 0.004], 0.0004)
    return y + bp(noise(len(t)), 1200, 5000) * np.exp(-t / 0.0025) * 0.8


def clink(f):
    return modal(f, 0.28, [1, 1.83, 2.71, 3.9], [1, .5, .3, .12], [0.07, 0.045, 0.025, 0.012], 0.0005)


def thump(f=85, dur=0.3):
    t = T(dur)
    ph = TAU * np.cumsum(f * (1 + 1.2 * np.exp(-t / 0.02))) / SR
    y = np.sin(ph) * np.exp(-t / 0.08) + 0.35 * np.sin(2.3 * ph) * np.exp(-t / 0.03)
    return ramp(y + lp(noise(len(t)), 2500) * np.exp(-t / 0.01) * 0.7, 0.001, 0.05)


def gong(f, dur, bend=0.06, tau=0.8):
    """Opera gong: inharmonic partials that bloom and bend upward."""
    t = T(dur)
    y = np.zeros_like(t)
    for i, (r, a) in enumerate(zip([1, 1.48, 2.03, 2.74, 3.41, 4.17, 5.33, 6.8],
                                   [1, .7, .65, .5, .4, .3, .2, .12])):
        fr = f * r * (1 + bend * (1 - np.exp(-t / (0.22 + 0.02 * i))))
        ph = TAU * np.cumsum(fr) / SR
        bloom = 1 - 0.75 * np.exp(-t / (0.015 + 0.012 * i))
        shimmer = 1 + 0.18 * np.sin(TAU * (3.1 + 0.9 * i) * t)
        y += a * bloom * shimmer * np.sin(ph + i) * np.exp(-t / (tau / (1 + 0.18 * i)))
    return ramp(y, 0.002, 0.05)


def cymbal(dur, tau=0.45):
    t = T(dur)
    y = bp(noise(len(t)), 5000, 12000)
    for f in (3150, 4270, 5390, 6610, 7930):
        y += 0.12 * np.sin(TAU * f * t + RNG.uniform(0, TAU))
    return norm(ramp(y * np.exp(-t / tau), 0.006, 0.05))


def master_sfx(x, wet=0.10):
    ir = schroeder_ir(IR_L, t60=0.6, dur=0.8)
    rev = np.convolve(x, ir)[:len(x)]
    rev *= rms(x) / (rms(rev) + 1e-12)
    x = hp((1 - wet) * x + wet * rev, 70)
    n = len(x)
    w = ramp(np.ones(n), 0.0008, 0.022)
    win = min(int(0.4 * SR), n)

    def loud(y):                                 # max RMS over a 400 ms window
        return float(np.sqrt(uniform_filter1d(y ** 2, win, mode="constant").max()))

    y = limit(x, -10.0, 221, "constant", loud, 14) * w
    y -= w * (y.sum() / w.sum())                 # zero DC, ends stay at zero
    y *= min(1.0, CEIL / np.abs(y).max())
    y[0] = y[-1] = 0.0
    return y


# ------------------------------------------------------------------ 16 SFX
def ui_click():
    s = Sfx(0.11)
    s.add(clack(1180), 0, 1.0); s.add(marimba(hz("A5"), 0.11, 0.035), 0.004, 0.8)
    return s.x


def ui_modal_open():
    s = Sfx(0.28)
    s.add(clack(900), 0, 0.15); s.add(whoosh(0.17, 900, 4500, 0.35), 0, 0.55)
    s.add(bell(hz("A5"), 0.2, 0.08), 0.03, 0.7); s.add(bell(hz("D6"), 0.18, 0.09), 0.10, 0.8)
    return s.x


def ui_modal_close():
    s = Sfx(0.22)
    s.add(whoosh(0.14, 3200, 700, 0.25), 0, 0.35); s.add(marimba(hz("D6"), 0.15, 0.04), 0, 0.8)
    s.add(marimba(hz("A5"), 0.15, 0.045), 0.065, 0.85); s.add(clack(650), 0.068, 0.3)
    return s.x


def cash_collect():
    s = Sfx(0.46)
    s.add(clack(1500), 0, 0.6); s.add(bell(hz("A6"), 0.25, 0.09), 0.015, 0.4)
    for k, n in enumerate(["D6", "F#6", "A6", "D7"]):
        s.add(coin(hz(n)), 0.04 + 0.052 * k, 0.75)
    for _ in range(7):
        s.add(coin(hz(str(RNG.choice(["D7", "E7", "F#7", "A7"])))), RNG.uniform(0.18, 0.33), 0.18)
    s.add(bell(hz("D7"), 0.22, 0.1), 0.22, 0.35)
    return s.x


def pad_unlock():
    s = Sfx(0.82)
    s.add(thump(90), 0, 1.0); s.add(clack(620), 0.004, 0.6)
    for k, n in enumerate(["D4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "D6"]):
        s.add(guzheng(hz(n), 0.6), 0.09 + 0.038 * k, 0.33 + 0.02 * k)
    s.add(gong(hz("D4"), 0.42, 0.02, 0.35), 0.40, 0.35)
    for k, n in enumerate(["D6", "A6"]):
        s.add(bell(hz(n), 0.38, 0.16), 0.43 + 0.05 * k, 0.3)
    return s.x


def auto_merge():
    s = Sfx(1.30)
    s.add(whoosh(0.55, 400, 5000, 0.8), 0, 0.3)
    t = T(0.55)
    swirl = sum(np.sin(TAU * np.cumsum(f * (1 + 1.0 * t / 0.55)) / SR + 2 * np.sin(TAU * 11 * t))
                for f in (hz("D4"), hz("A4")))
    s.add(ramp(swirl * (0.25 + 0.75 * t / 0.55), 0.004, 0.08), 0, 0.14)
    for n, at in zip(["D5", "E5", "F#5", "A5", "B5"], [0.04, 0.20, 0.33, 0.44, 0.53]):
        s.add(bell(hz(n), 0.35, 0.11), at, 0.5)
    s.add(thump(110, 0.25), 0.64, 0.5)
    for n, g in zip(["D5", "F#5", "A5", "D6", "F#6"], [.5, .4, .4, .4, .2]):
        s.add(bell(hz(n), 0.66, 0.35), 0.64, g)
        s.add(guzheng(hz(n), 0.66), 0.64, g * 0.45)
    s.add(cymbal(0.6, 0.18), 0.64, 0.12)
    return s.x


def wok_sizzle():
    s = Sfx(0.78)
    t = T(0.78)
    s.add(sizzle(0.78) * (0.55 + 0.45 * np.exp(-((t - 0.25) / 0.2) ** 2)), 0, 0.6)
    s.add(thump(150, 0.12), 0, 0.35)
    s.add(whoosh(0.22, 700, 2600), 0.20, 0.35)
    for at, g in ((0.36, 0.75), (0.47, 0.3)):
        s.add(modal(hz("D5"), 0.3, [1, 1.62, 2.41, 3.83, 5.2], [1, .8, .6, .35, .2],
                    [.09, .07, .05, .03, .02], 0.0006), at, g * 0.45)
    return s.x


def cook_perfect():
    s = Sfx(1.00)
    s.add(clack(800), 0, 0.3)
    s.add(whoosh(0.42, 180, 2400, 0.3), 0, 0.9); s.add(thump(70, 0.3), 0.02, 0.45)
    t = T(0.6)
    s.add(sizzle(0.6, 70) * np.exp(-t / 0.28), 0.05, 0.32)
    for k, n in enumerate(["D5", "F#5", "A5", "D6"]):
        at = 0.24 + 0.10 * k
        s.add(bell(hz(n), 1.0 - at, 0.22), at, 0.6)
        s.add(marimba(hz(n), 0.3, 0.1), at, 0.4)
    return s.x


def soup_pour():
    s = Sfx(0.76)
    t = T(0.64)
    stream = bp(noise(len(t)), 350, 2200) * (0.7 + 0.3 * np.sin(TAU * 13 * t))
    s.add(ramp(stream, 0.004, 0.14), 0, 0.28)
    for k in range(34):
        at = 0.0 if k == 0 else RNG.uniform(0, 0.55)
        f = 260 + 620 * at / 0.55 + RNG.uniform(-60, 160)
        s.add(bubble(f, RNG.uniform(0.04, 0.085)), at, RNG.uniform(0.25, 0.6))
    s.add(ramp(np.sin(TAU * hz("D4") * t) * np.exp(-t / 0.3), 0.02, 0.1), 0, 0.16)
    for k, n in enumerate(["A6", "D7"]):
        s.add(bell(hz(n), 0.22, 0.09), 0.52 + 0.05 * k, 0.22)
    return s.x


def table_clear():
    s = Sfx(0.56)
    for at, f, g in ((0.0, 1760, .8), (0.075, 2093, .65), (0.14, 2349, .55)):
        s.add(clink(f), at, g); s.add(thump(220, 0.07), at, 0.2)
    s.add(whoosh(0.23, 1400, 5200, 0.5), 0.17, 0.5)
    s.add(bell(hz("A6"), 0.2, 0.07), 0.33, 0.4); s.add(bell(hz("D7"), 0.17, 0.08), 0.39, 0.45)
    return s.x


def perk_chime():
    s = Sfx(0.50)
    for at, n in ((0.0, "F#6"), (0.13, "A6")):
        s.add(bell(hz(n), 0.5 - at, 0.17), at, 0.8)
        s.add(bell(hz(n) * 1.003, 0.5 - at, 0.14), at, 0.3)
    return s.x


def bian_lian_gong():
    s = Sfx(2.20)
    at, gap = 0.0, 0.085
    for k in range(7):                                  # accelerating ban roll
        s.add(clack(1350), at, 0.35 + 0.08 * k)
        at += gap; gap *= 0.84
    hit = at + 0.02
    s.add(thump(75, 0.4), hit, 0.7)
    s.add(gong(hz("A3"), 2.2 - hit, 0.085, 0.75), hit, 0.75)
    s.add(gong(hz("E5"), 0.9, 0.11, 0.3), hit, 0.22)
    s.add(cymbal(2.2 - hit, 0.42), hit, 0.38)
    return s.x


def noodle_dance():
    s = Sfx(0.90)
    for k, at in enumerate((0.0, 0.17, 0.34)):
        s.add(whoosh(0.20, 600 + 250 * k, 3200 + 500 * k, 0.4), at, 0.45)
        s.add(marimba(hz(["D5", "F#5", "A5"][k]), 0.2, 0.05), at, 0.35)
    for k, n in enumerate(["A5", "B5", "D6", "B5", "D6", "E6", "D6", "E6"]):
        s.add(dizi(hz(n), 0.055), 0.45 + 0.038 * k, 0.55)
    s.add(dizi(hz("F#6"), 0.12), 0.754, 0.55)
    for k, n in enumerate(["D6", "A6", "D7"]):
        s.add(bell(hz(n), 0.18, 0.08), 0.72 + 0.025 * k, 0.3)
    return s.x


def sauce_mix():
    s = Sfx(0.66)
    for at, f in ((0.0, 1397), (0.14, 1568), (0.28, 1760)):
        s.add(clink(f), at, 0.75); s.add(clack(700), at, 0.2)
    t = T(0.4)
    swirl = svf_sweep(noise(len(t)), 900 + 500 * np.sin(TAU * 5.5 * t), 3.0)
    s.add(ramp(norm(swirl), 0.08, 0.12), 0.07, 0.28)
    for k in range(9):
        s.add(bubble(RNG.uniform(350, 700), 0.045), 0.1 + 0.038 * k, 0.2)
    s.add(bell(hz("D7"), 0.23, 0.09), 0.43, 0.45)
    return s.x


def reward_claim():
    s = Sfx(1.10)
    s.add(bubble(220, 0.09, 3.0), 0, 0.9); s.add(clack(750), 0, 0.5)
    s.add(whoosh(0.22, 600, 5000, 0.2), 0.01, 0.35)
    for k in range(20):
        s.add(coin(hz(str(RNG.choice(["D6", "E6", "F#6", "A6", "B6", "D7"])))),
              0.08 + 0.033 * k + RNG.uniform(0, 0.02), 0.22 * (1 - k / 30))
    for n, at, d in (("D5", .12, .2), ("F#5", .23, .2), ("A5", .34, .2), ("B5", .45, .2), ("D6", .58, .5)):
        s.add(dizi(hz(n), d if n != "D6" else 0.45), at, 0.4)
        s.add(guzheng(hz(n), 0.5), at, 0.35)
    for n in ("D5", "F#5", "A5"):
        s.add(bell(hz(n), 0.5, 0.25), 0.58, 0.3)
    return s.x


def customer_dip():
    s = Sfx(0.45)
    s.add(bubble(230, 0.11, 1.9), 0, 1.0)
    t = T(0.14)
    s.add(bp(noise(len(t)), 900, 4500) * np.exp(-t / 0.025), 0.008, 0.35)
    for k in range(5):
        s.add(bubble(RNG.uniform(450, 900), 0.04), 0.05 + 0.024 * k, 0.25)
    s.add(bell(hz("A5"), 0.3, 0.09), 0.13, 0.55); s.add(bell(hz("D6"), 0.23, 0.11), 0.22, 0.65)
    return s.x


SFX = [  # filename, builder, min s, max s
    ("sfx_ui_click", ui_click, .08, .12), ("sfx_ui_modal_open", ui_modal_open, .22, .30),
    ("sfx_ui_modal_close", ui_modal_close, .18, .24), ("sfx_cash_collect", cash_collect, .35, .50),
    ("sfx_pad_unlock", pad_unlock, .65, .85), ("sfx_auto_merge_5to1", auto_merge, 1.10, 1.40),
    ("sfx_cook_wok_sizzle", wok_sizzle, .65, .90), ("sfx_cook_perfect", cook_perfect, .85, 1.10),
    ("sfx_soup_pour", soup_pour, .65, .85), ("sfx_table_clear", table_clear, .45, .65),
    ("sfx_perk_chime", perk_chime, .40, .55), ("sfx_bian_lian_gong", bian_lian_gong, 1.80, 2.40),
    ("sfx_noodle_dance", noodle_dance, .75, 1.00), ("sfx_sauce_mix", sauce_mix, .55, .75),
    ("sfx_reward_claim", reward_claim, .90, 1.20), ("sfx_customer_dip", customer_dip, .35, .50),
]


# ------------------------------------------------------------------ output, audit
def write_wav(path, x):
    pcm = np.round(x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1 if x.ndim == 1 else 2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def db(v):
    return 20 * np.log10(v + 1e-12)


def audit(path, lo, hi, is_loop):
    with wave.open(path, "rb") as w:
        ch, width, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        x = np.frombuffer(w.readframes(n), "<i2").reshape(n, ch) / 32768.0
    mono = np.abs(x).max(axis=1)
    win = min(int(0.4 * SR), n)
    r = dict(name=os.path.basename(path), dur=n / SR, ch=ch, mb=os.path.getsize(path) / 1e6,
             peak=db(mono.max()), rms=db(rms(x)), dc=float(np.abs(x.mean(axis=0)).max()))
    r["loud"] = r["rms"] if is_loop else max(
        db(np.sqrt(uniform_filter1d(x[:, c] ** 2, win, mode="constant").max())) for c in range(ch))
    fails = []
    if (width, rate) != (2, SR): fails.append("format")
    if not lo - 1e-3 <= r["dur"] <= hi + 1e-3: fails.append("duration")
    if r["mb"] >= 20: fails.append("size")
    if mono.max() > 0.891: fails.append("peak")
    if r["dc"] > 1e-3: fails.append("dc")
    if is_loop:
        r["seam"] = float(np.abs(x[-1] - x[0]).max())
        if r["seam"] >= 0.005: fails.append("seam")
        if ch != 2 or n != LOOP_N: fails.append("grid")
        if not -15.05 <= r["rms"] <= -13.95: fails.append("loudness")
    else:
        r["lead"] = int(np.argmax(mono > 0.01)) / SR * 1000
        r["end"] = float(mono[-1])
        if r["lead"] >= 5: fails.append("lead-in")
        if r["end"] != 0: fails.append("tail")
        if not -11.05 <= r["loud"] <= -8.95: fails.append("loudness")
    r["fails"] = fails
    return r


def manifest(rows):
    L = ["# Imperial Hot Pot Tycoon: audio manifest", "",
         "44,100 Hz, 16-bit PCM WAV. Original procedural synthesis, no samples.",
         "Values below are measured from the written files.", "",
         "## Music loops (stereo, D, 108 BPM, 32 bars, identical length)", "",
         "| File | Seconds | MB | Peak dBFS | RMS dBFS | Seam step | Checks |",
         "|---|---|---|---|---|---|---|"]
    for r in rows[:2]:
        L.append(f"| {r['name']} | {r['dur']:.3f} | {r['mb']:.1f} | {r['peak']:.2f} | {r['rms']:.2f} | "
                 f"{r['seam']:.4f} | {', '.join(r['fails']) or 'pass'} |")
    L += ["", "## Sound effects (mono)", "",
          "Loudness = highest RMS over a 400 ms window (the whole file if shorter). "
          "Whole-file RMS is lower on sounds with long decays.", "",
          "| File | Seconds | Peak dBFS | Loudness dB | File RMS dB | Lead-in ms | Checks |",
          "|---|---|---|---|---|---|---|"]
    for r in rows[2:]:
        L.append(f"| {r['name']} | {r['dur']:.3f} | {r['peak']:.2f} | {r['loud']:.2f} | {r['rms']:.2f} | "
                 f"{r['lead']:.2f} | {', '.join(r['fails']) or 'pass'} |")
    L += ["", "## Pitch and harmony", "",
          "Melodies, chords, chimes and bass are in D E F# A B, with one exception: the G chord has a "
          "G bass note (the requested D-Bm-G-A progression needs it). The A chord is voiced A-B-E, "
          "so there is no C#. Some SFX clinks, gong partials and percussion are unpitched or inharmonic.", "",
          "Form (both tracks, same chord under every bar): bars 1-8 A, 9-16 B, 17-24 A', 25-32 C.", "",
          "## Upload and use in Roblox", "",
          "1. Upload each file through the Creator Hub or the Studio Asset Manager, then wait for moderation.",
          "2. Put each asset ID in `AudioController.SoundIds` under its filename key, as `rbxassetid://ID`.",
          "3. Set `Looped = true` on the two BGM sounds only.",
          "4. Start both BGMs together and crossfade with `Volume`, so they stay on the same bar.",
          "5. Listen to each loop point in game: Roblox re-encodes uploads.", ""]
    with open(os.path.join(OUT, "AUDIO_MANIFEST.md"), "w") as f:
        f.write("\n".join(L))


def main():
    wav = os.path.join(OUT, "wav")
    os.makedirs(wav, exist_ok=True)
    rows = []
    for name, build, wet in (("bgm_imperial_hotpot_theme", theme, 0.18),
                             ("bgm_night_market_lanterns", night, 0.22)):
        loop = build()
        bad = [(r, p) for r, p in loop.pitches if p not in PENTA and not (r == "bass" and p == "G")]
        assert not bad, bad[:5]
        path = os.path.join(wav, name + ".wav")
        write_wav(path, master_loop(loop, wet))
        rows.append(audit(path, 71.1, 80.0, True))
    for name, build, lo, hi in SFX:
        seed(name)
        path = os.path.join(wav, name + ".wav")
        write_wav(path, master_sfx(build()))
        rows.append(audit(path, lo, hi, False))
    manifest(rows)
    with zipfile.ZipFile(os.path.join(OUT, "ImperialHotPot_Audio_WAVs.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for r in rows:
            z.write(os.path.join(wav, r["name"]), "wav/" + r["name"])
        z.write(os.path.abspath(__file__), "generate_audio.py")
        z.write(os.path.join(OUT, "AUDIO_MANIFEST.md"), "AUDIO_MANIFEST.md")
    for r in rows:
        print(f"{r['name']:34s} {r['dur']:7.3f}s peak {r['peak']:6.2f} loud {r['loud']:6.2f} "
              f"rms {r['rms']:6.2f} {r.get('seam', r.get('lead')):.4f} {r['fails'] or 'OK'}")


if __name__ == "__main__":
    main()
