"""Procedural music loops for The Promethean Engine (original, CC0).
Usage: python3 synth_music.py <out_dir>  -> act1_loop.wav, hub_loop.wav
Loops are seamless: the reverb/release tail is folded back onto the start.
"""
import sys, os
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1818)  # year Frankenstein was published


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, 'lowpass', fs=SR, output='sos'), x)


def hp(x, f, o=2):
    return signal.sosfilt(signal.butter(o, f, 'highpass', fs=SR, output='sos'), x)


def adsr(n, a, r):
    e = np.ones(n)
    na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


class Track:
    def __init__(self, bars, bpm, tail=6.0):
        self.beat = 60 / bpm
        self.n = int(bars * 4 * self.beat * SR)
        self.buf = np.zeros((self.n + int(tail * SR), 2))

    def add(self, start_beat, x, pan=0.0, gain=1.0):
        s = int(start_beat * self.beat * SR)
        e = min(len(self.buf), s + len(x))
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        self.buf[s:e, 0] += x[: e - s] * l * gain
        self.buf[s:e, 1] += x[: e - s] * r * gain

    def render(self, path, rt=3.5, wet=0.35, peak_db=-3.0):
        y = self.buf
        ir_n = int(rt * SR)
        t = np.arange(ir_n) / SR
        ir = np.stack([lp(rng.standard_normal(ir_n), 4500) * np.exp(-t / (rt / 6.9)) for _ in range(2)], 1)
        ir[: int(0.02 * SR)] = 0  # predelay
        wetsig = np.stack([signal.fftconvolve(y[:, c], ir[:, c])[: len(y)] for c in range(2)], 1)
        wetsig *= np.max(np.abs(y)) / (np.max(np.abs(wetsig)) + 1e-9)
        y = y + wetsig * wet
        out = y[: self.n].copy()
        tail = y[self.n:]
        out[: len(tail)] += tail  # fold tail onto start -> seamless loop
        out = np.tanh(out / np.max(np.abs(out)) * 1.2)
        out = out / np.max(np.abs(out)) * 10 ** (peak_db / 20)
        wavfile.write(path, SR, (out * 32767).astype(np.int16))


def saw_ens(freq, dur, voices=5, detune=0.012, cutoff=1400):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(signal.sawtooth(2 * np.pi * freq * (1 + detune * (v - voices // 2) / voices) * t + rng.random() * 6.28)
            for v in range(voices)) / voices
    return lp(x, cutoff, 2)


def pluck(freq, dur, bright=0.5, decay=0.996):
    """Karplus-Strong: harpsichord / lute-ish."""
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p)
    buf = lp(buf, 1000 + 7000 * bright, 1) if p > 20 else buf
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = decay * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out * adsr(n, 0.001, 0.05)


def bowed(freq, dur, cutoff=1800):
    n = int(dur * SR)
    t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(t / 0.6, 1)
    x = signal.sawtooth(2 * np.pi * np.cumsum(freq * vib) / SR) + 0.5 * signal.sawtooth(2 * np.pi * np.cumsum(freq * 1.003 * vib) / SR)
    x = lp(hp(x, 90), cutoff, 3)
    return x * adsr(n, 0.25, 0.4)


def drum(f0=70, f1=40, dur=0.6, noise_amt=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 25)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (dur / 4))
    x += lp(rng.standard_normal(n), 900) * np.exp(-t / 0.03) * noise_amt
    return np.tanh(x * 1.6)


def bell(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    return sum(a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t * (1 + r) / dur * 2)
               for r, a in [(1, 1), (2, .5), (2.76, .4), (5.4, .2), (8.93, .1)])


def wind(dur, amt=1.0):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    blk = 2048
    lfo = 500 + 350 * np.sin(np.linspace(0, 2 * np.pi * 3, n // blk + 1))  # 3 cycles: loops cleanly
    zi = np.zeros((2, 2))
    for i in range(n // blk + 1):
        s = slice(i * blk, (i + 1) * blk)
        if s.start >= n:
            break
        sos = signal.butter(2, [lfo[i] * 0.7, lfo[i] * 1.3], 'bandpass', fs=SR, output='sos')
        out[s], zi = signal.sosfilt(sos, x[s], zi=zi)
    return out * amt


# ------------------------------------------------------------------ Act 1
# Ingolstadt: anatomy theatre, crypts. D minor, 84 bpm, 24 bars.
def act1():
    T = Track(24, 84)
    b = T.beat
    D2, A2 = 38, 45
    prog = [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52]]  # Dm Bb Gm A
    roots = [38, 34, 31, 33]
    for bar in range(0, 24, 8):  # drone, re-struck every 8 bars, crossfaded
        for m in (D2 - 12, A2 - 12):
            T.add(bar * 4, saw_ens(mtof(m), 8 * 4 * b + 2, 6, 0.008, 300) * adsr(int((8 * 4 * b + 2) * SR), 1.5, 2.0), 0, 0.35)
    for bar in range(24):  # chord pad, 2 bars per chord
        if bar % 2:
            continue
        ci = (bar // 2) % 4
        dur = 8 * b + 0.6
        for k, m in enumerate(prog[ci]):
            T.add(bar * 4, saw_ens(mtof(m), dur, 5, 0.01, 1100 + 300 * (bar >= 8)) * adsr(int(dur * SR), 1.2, 1.0),
                  [-0.5, 0.0, 0.5][k], 0.16)
        T.add(bar * 4, bowed(mtof(roots[ci]), dur, 900), 0, 0.3)  # cello root
    # heartbeat drums from bar 4; driving 8ths from bar 12
    for bar in range(4, 24):
        T.add(bar * 4 + 0, drum(), 0, 0.9)
        T.add(bar * 4 + 0.5, drum(60, 38, 0.5), 0, 0.6)
        T.add(bar * 4 + 2.5, drum(90, 50, 0.4, 0.4), 0.2, 0.35)
        if bar >= 12:
            for e in range(8):
                if e % 2 or rng.random() < 0.3:
                    T.add(bar * 4 + e * 0.5, drum(220, 160, 0.12, 0.9), -0.3, 0.12 + 0.05 * rng.random())
    # harpsichord arpeggios bars 8..23
    pat = [0, 1, 2, 1, 2, 3, 2, 1]
    for bar in range(8, 24):
        ch = prog[(bar // 2) % 4]
        notes = ch + [ch[0] + 12]
        for e in range(8):
            if rng.random() < 0.15:
                continue
            m = notes[pat[e]] + 12
            T.add(bar * 4 + e * 0.5, pluck(mtof(m), 1.2, 0.6), 0.35, 0.22)
    # cello melody in the last third
    mel = [(62, 2), (60, 1), (58, 1), (57, 4), (58, 2), (57, 1), (55, 1), (57, 4),
           (62, 2), (64, 1), (65, 1), (64, 3), (61, 1), (62, 6), (57, 2)]
    pos = 16 * 4
    for m, d in mel:
        T.add(pos, bowed(mtof(m - 12), d * b + 0.3, 2200), -0.2, 0.32)
        pos += d
    for bar in (0, 8, 16):  # distant bell
        T.add(bar * 4, bell(mtof(50), 6.0), 0.6, 0.18)
    T.add(0, wind(24 * 4 * b), 0, 0.08)
    T.render(os.path.join(OUT, 'act1_loop.wav'), 3.5, 0.35)


# -------------------------------------------------------------------- hub
# The Ship hub: creaking timbers, Arctic cold, the Creature's only rest.
def hub():
    T = Track(16, 66, 8.0)
    b = T.beat
    prog = [[50, 53, 57, 60], [53, 57, 60, 64], [48, 52, 55, 62], [46, 50, 53, 57]]  # Dm7 Fmaj7 Cadd9 Bbmaj7
    for bar in range(0, 16, 2):
        ch = prog[(bar // 2) % 4]
        dur = 8 * b + 1.0
        for k, m in enumerate(ch):
            T.add(bar * 4, saw_ens(mtof(m - 12), dur, 4, 0.006, 700) * adsr(int(dur * SR), 2.0, 2.0),
                  [-0.6, -0.2, 0.2, 0.6][k], 0.12)
        T.add(bar * 4, bowed(mtof(ch[0] - 24), dur, 500), 0, 0.25)
    # music-box / lute melody (sparse, lonely)
    mel = [(69, 1.5), (67, .5), (65, 1), (64, 1), (65, 3), (None, 1), (72, 1.5), (69, .5), (67, 2), (None, 4),
           (69, 1.5), (70, .5), (69, 1), (67, 1), (65, 2), (64, 2), (62, 4), (None, 4)]
    pos = 8.0
    for rep in range(2):
        for m, d in mel:
            if m is not None and pos < 16 * 4:
                T.add(pos, pluck(mtof(m + 12 * (rep == 1 and 0)), 2.5, 0.35, 0.998), 0.3, 0.3)
                if rep:  # harmony on second pass
                    T.add(pos, pluck(mtof(m - 3), 2.5, 0.3, 0.998), -0.3, 0.15)
            pos += d
    # ship creaks: slow low groans
    for bar in (1, 5, 9, 13):
        n = int(1.6 * SR)
        t = np.arange(n) / SR
        creak = signal.sawtooth(2 * np.pi * np.cumsum(38 + 12 * np.sin(t * 2.3) + 3 * rng.standard_normal(n).cumsum() / 400) / SR)
        creak = lp(hp(creak, 200), 1500) * adsr(n, 0.4, 0.6)
        T.add(bar * 4 + 2, creak, rng.uniform(-0.7, 0.7), 0.05)
    T.add(0, wind(16 * 4 * b), 0, 0.14)
    T.render(os.path.join(OUT, 'hub_loop.wav'), 4.5, 0.45)




# ------------------------------------------------------------------- boss
# Crazed Victor: pipe-organ fury, anvil hits, driving 8ths. C minor, 126 bpm, 16 bars.
def organ(freq, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = sum(a * signal.square(2 * np.pi * freq * r * t, 0.5 if r == 1 else 0.3)
            for r, a in [(0.5, .5), (1, 1), (2, .5), (3, .25), (4, .2)])
    return lp(x, 2600, 2) * adsr(n, 0.02, 0.08)


def anvil(f=1800):
    return bell(f, 0.6) * 0.6 + np.concatenate([np.random.default_rng(3).standard_normal(400) * np.exp(-np.arange(400) / 60), np.zeros(int(0.6 * SR) - 400)]) * 0.4


def boss():
    T = Track(16, 126, 4.0)
    b = T.beat
    prog = [[48, 51, 55], [44, 48, 51], [46, 50, 53], [43, 47, 50]]  # Cm Ab Bb G
    for bar in range(16):
        ch = prog[(bar // 2) % 4]
        if bar % 2 == 0:
            for k, m in enumerate(ch):
                T.add(bar * 4, organ(mtof(m), 8 * b), [-0.4, 0, 0.4][k], 0.12)
            T.add(bar * 4, organ(mtof(ch[0] - 24), 8 * b), 0, 0.12)
        for e in range(8):  # driving bass 8ths
            T.add(bar * 4 + e * 0.5, bowed(mtof(ch[0] - 12), 0.5 * b, 1200) * 2.0, 0, 0.22)
        for q in (0, 1.5, 2, 3.5) if bar >= 2 else (0,):
            T.add(bar * 4 + q, drum(80, 42, 0.5, 0.3), 0, 0.8)
        if bar >= 2:
            T.add(bar * 4 + 1, drum(200, 120, 0.25, 1.0), 0.1, 0.45)
            T.add(bar * 4 + 3, drum(200, 120, 0.25, 1.0), 0.1, 0.45)
        if bar % 4 == 3:
            T.add(bar * 4 + 3, anvil(), 0.5, 0.3)
            T.add(bar * 4 + 3.5, anvil(1500), -0.5, 0.3)
    # frantic harpsichord 16ths from bar 8
    for bar in range(8, 16):
        ch = prog[(bar // 2) % 4]
        notes = [ch[0] + 24, ch[1] + 24, ch[2] + 24, ch[1] + 24]
        for s in range(16):
            T.add(bar * 4 + s * 0.25, pluck(mtof(notes[s % 4] + (12 if s % 8 == 0 else 0)), 0.4, 0.7), 0.4, 0.15)
    T.render(os.path.join(OUT, 'boss_loop.wav'), 2.0, 0.25)


if __name__ != '__main__':
    pass
elif len(sys.argv) > 2 and sys.argv[2] == 'boss':
    boss()

else:
    act1()
    hub()
    boss()
