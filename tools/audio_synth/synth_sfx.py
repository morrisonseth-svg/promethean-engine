"""Procedural SFX for The Promethean Engine. Everything here is synthesized
from scratch (numpy noise/oscillators), so output is original work, CC0.
Usage: python3 synth_sfx.py <out_dir>   (writes .wav; encode to .ogg after)
"""
import sys, os
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def t_(dur):
    return np.arange(int(dur * SR)) / SR


def env(dur, a=0.001, d=0.1, curve=1.0):
    t = t_(dur)
    e = np.minimum(t / max(a, 1e-5), 1.0) * np.exp(-np.maximum(t - a, 0) / d)
    n = max(1, len(t) // 5)  # smooth tail: no clicks when a layer ends
    e[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2
    return e ** curve


def noise(dur, rng):
    return rng.standard_normal(int(dur * SR))


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'lowpass', fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x)


def sweep_sine(dur, f0, f1, k=30.0):
    """Sine whose freq falls exponentially f0->f1 (rate k)."""
    t = t_(dur)
    f = f1 + (f0 - f1) * np.exp(-t * k)
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def moving_filter_noise(dur, f0, f1, rng, q=2.0):
    """Noise through a band whose centre moves f0->f1 (whooshes)."""
    n = noise(dur, rng)
    out = np.zeros_like(n)
    blk = 256
    zi = None
    centres = np.geomspace(f0, f1, len(n) // blk + 1)
    for i, c in enumerate(centres):
        s = slice(i * blk, (i + 1) * blk)
        if s.start >= len(n):
            break
        lo, hi = c / (1 + 1 / q), min(c * (1 + 1 / q), SR / 2 - 100)
        sos = signal.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos')
        if zi is None:
            zi = np.zeros((sos.shape[0], 2))
        out[s], zi = signal.sosfilt(sos, n[s], zi=zi)
    return out


def pad(x, n):
    return np.pad(x, (0, max(0, n - len(x))))[:n] if n else x


def mix(*parts):
    n = max(len(p) for p in parts)
    return sum(pad(p, n) for p in parts)


def sat(x, drive=2.0):
    return np.tanh(x * drive) / np.tanh(drive)


def room(x, rt=0.25, wet=0.15, rng=None):
    rng = rng or np.random.default_rng(7)
    ir = rng.standard_normal(int(rt * SR)) * np.exp(-t_(rt) / (rt / 6.9))
    ir = lp(ir, 5000)
    y = signal.fftconvolve(x, ir)[: len(x) + len(ir)]
    y = y / (np.max(np.abs(y)) + 1e-9) * np.max(np.abs(x))
    return mix(x, y * wet)


def finish(x, peak_db=-1.0, fade=0.004):
    x = x - np.mean(x)
    n = int(fade * SR)
    if len(x) > n:
        x[-n:] *= np.linspace(1, 0, n)
    # trim silence tail
    thr = 10 ** (-60 / 20) * np.max(np.abs(x))
    idx = np.where(np.abs(x) > thr)[0]
    x = x[: idx[-1] + 1] if len(idx) else x
    return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)


def save(name, x, peak_db=-1.0):
    x = finish(x, peak_db)
    wavfile.write(os.path.join(OUT, name + '.wav'), SR, (x * 32767).astype(np.int16))


# ---------------------------------------------------------------- combat
def punch(rng, heavy=0.0):
    """Bare-fist hit on corpse flesh. heavy 0..1 scales body and crunch."""
    d = 0.18 + 0.25 * heavy
    click = hp(noise(0.006, rng), 2500) * env(0.006, 0.0002, 0.0015) * 0.9
    body = sweep_sine(d, 190 + 40 * rng.random(), 42 - 8 * heavy, 28) * env(d, 0.0008, 0.05 + 0.07 * heavy)
    meat = bp(noise(0.12, rng), 250, 1800) * env(0.12, 0.0005, 0.022 + 0.015 * heavy)
    slap = bp(noise(0.03, rng), 1500, 5500) * env(0.03, 0.0002, 0.006)
    crunch = np.zeros(1)
    if heavy > 0:
        g = np.zeros(int(0.09 * SR))
        for _ in range(int(14 * heavy) + 4):  # bone crackle grains
            p = rng.integers(0, len(g) - 300)
            g[p:p + 300] += hp(noise(300 / SR, rng), 1800) * env(300 / SR, 0.0001, 0.0015) * rng.uniform(0.3, 1)
        crunch = g * 0.6 * heavy
    x = mix(click * 0.8, body * (1.1 + 0.4 * heavy), meat * 0.9, slap * 0.45, crunch)
    return room(sat(x, 2.5 + 2 * heavy), 0.18, 0.12, rng)


def whoosh(rng, dur=0.16, f0=600, f1=2600, low=0.0):
    a = moving_filter_noise(dur, f0, f1, rng, q=1.5) * np.hanning(int(dur * SR)) ** 1.5
    lo = lp(noise(dur, rng), 300) * np.hanning(int(dur * SR)) * low
    return mix(a, lo)


def slam(rng):
    boom = sweep_sine(0.9, 120, 30, 9) * env(0.9, 0.001, 0.22)
    sub = np.sin(2 * np.pi * 38 * t_(0.9)) * env(0.9, 0.01, 0.3)
    thud = lp(noise(0.4, rng), 600) * env(0.4, 0.0005, 0.06)
    crack = punch(rng, 1.0)
    debris = np.zeros(int(0.7 * SR))
    for _ in range(25):
        p = rng.integers(int(0.03 * SR), len(debris) - 2000)
        debris[p:p + 2000] += bp(noise(2000 / SR, rng), 800, 4000) * env(2000 / SR, 0.0002, 0.004) * rng.uniform(0.05, 0.35) * (1 - p / len(debris))
    x = mix(boom * 1.2, sub * 0.6, thud * 0.8, crack * 0.9, debris)
    return room(sat(x, 2.0), 0.6, 0.25, rng)


def grab(rng):
    grip = bp(noise(0.12, rng), 150, 900) * env(0.12, 0.003, 0.03)
    squelch = sweep_sine(0.12, 420, 140, 25) * env(0.12, 0.002, 0.03) * 0.5
    cloth = bp(noise(0.08, rng), 2000, 6000) * env(0.08, 0.001, 0.015) * 0.3
    return room(sat(mix(grip, squelch, cloth), 1.8), 0.15, 0.1, rng)


def hurt(rng):
    """Player takes a hit: dull blow + galvanic seam spit + low groan tone."""
    blow = punch(rng, 0.4)
    t = t_(0.35)
    groan = signal.sawtooth(2 * np.pi * np.cumsum(110 - 40 * t) / SR) * env(0.35, 0.01, 0.12)
    groan = lp(groan, 700) * 0.35
    zap = galv(rng, 0.12) * 0.35
    return sat(mix(blow, groan, zap), 2.2)


def galv(rng, dur=0.4):
    """Electrical crackle (Galvanic)."""
    t = t_(dur)
    buzz = signal.square(2 * np.pi * (100 + 30 * rng.standard_normal()) * t + 3 * np.sin(2 * np.pi * 37 * t)) * 0.3
    crack = np.zeros(len(t))
    for _ in range(int(80 * dur)):
        p = rng.integers(0, len(t) - 400)
        crack[p:p + 400] += hp(noise(400 / SR, rng), 3000) * env(400 / SR, 0.0001, 0.002) * rng.uniform(0.2, 1)
    gate = (rng.random(len(t) // 200 + 1) > 0.35).repeat(200)[: len(t)]
    return mix(bp(buzz, 80, 3000) * gate, crack) * env(dur, 0.002, dur / 3)


def discharge(rng):
    t = t_(0.7)
    rise = np.sin(2 * np.pi * np.cumsum(200 + 1800 * t) / SR) * np.exp(-t * 4) * 0.25
    boom = sweep_sine(0.7, 160, 40, 12) * env(0.7, 0.001, 0.15)
    return room(sat(mix(galv(rng, 0.7) * 1.2, boom, rise), 2.5), 0.4, 0.2, rng)


def enemy_death(rng):
    tear = bp(noise(0.35, rng), 300, 2500) * env(0.35, 0.002, 0.08)
    wet = sweep_sine(0.3, 300, 70, 14) * env(0.3, 0.002, 0.08) * 0.6
    collapse = lp(noise(0.5, rng), 400) * env(0.5, 0.06, 0.12) * 0.7
    collapse = np.concatenate([np.zeros(int(0.12 * SR)), collapse])
    fizz = galv(rng, 0.3) * 0.25
    return room(sat(mix(tear, wet, collapse, fizz), 2.0), 0.4, 0.2, rng)


def player_death(rng):
    d = 2.6
    t = t_(d)
    boom = sweep_sine(d, 90, 25, 3) * env(d, 0.002, 0.7)
    drone = sum(signal.sawtooth(2 * np.pi * np.cumsum(f * (1 - 0.35 * t / d)) / SR) for f in (55, 55.6, 82.4))
    drone = lp(drone, 500) * env(d, 0.3, 0.9) * 0.25
    spark = galv(rng, 1.2) * 0.3
    beat = np.zeros(len(t))
    for i, p in enumerate((0.35, 0.95, 1.7)):  # last fading heartbeats
        s = int(p * SR)
        hb = sweep_sine(0.25, 70, 40, 20) * env(0.25, 0.002, 0.05) * (0.8 - 0.25 * i)
        beat[s:s + len(hb)] += hb
    return room(sat(mix(boom, drone, spark, beat, punch(rng, 1.0)), 1.8), 1.5, 0.35, rng)


def telegraph(rng, boss=False):
    """Bright rising warning ping: readable over combat."""
    d = 0.45 if boss else 0.3
    t = t_(d)
    f0 = 520 if boss else 880
    f = f0 * (1 + 0.5 * np.minimum(t / (d * 0.6), 1))
    tone = sum(np.sin(2 * np.pi * np.cumsum(f * r) / SR) / (i + 1) for i, r in enumerate((1, 2.01, 3.03)))
    tone *= env(d, 0.01, d / 2.5)
    shk = moving_filter_noise(d, 1500, 6000, rng) * env(d, 0.005, d / 4) * 0.4
    x = mix(tone * 0.6, shk)
    if boss:
        x = mix(x, sweep_sine(d, 90, 45, 6) * env(d, 0.01, 0.2) * 0.6)
    return room(x, 0.5, 0.25, rng)


def bell(freq, dur, rng, bright=1.0):
    t = t_(dur)
    parts = [(1, 1), (2.0, .6), (2.76, .5 * bright), (5.4, .3 * bright), (8.93, .15 * bright)]
    return sum(a * np.sin(2 * np.pi * freq * r * t) * np.exp(-t * (1.5 + r) / dur * 2) for r, a in parts)


def boss_phase(rng):
    return room(mix(bell(65, 3.0, rng) * 0.8, sweep_sine(3.0, 80, 30, 2) * env(3.0, 0.002, 0.8)), 2.0, 0.4, rng)


def ichor(rng):
    x = mix(bell(1320 * rng.uniform(0.97, 1.03), 0.5, rng, 0.4) * 0.6,
            np.concatenate([np.zeros(int(0.05 * SR)), bell(1980, 0.4, rng, 0.3) * 0.3]))
    return room(x, 0.6, 0.3, rng)


def ui_click(rng, f=1800, d=0.05):
    return mix(bp(noise(d, rng), f * 0.6, f * 1.6) * env(d, 0.0003, 0.006),
               np.sin(2 * np.pi * f / 2 * t_(d)) * env(d, 0.0005, 0.01) * 0.4)


def ui_select(rng):
    a = mix(ui_click(rng, 1400), np.concatenate([np.zeros(int(0.04 * SR)), bell(660, 0.5, rng, 0.3) * 0.5]))
    return room(a, 0.5, 0.25, rng)


def ui_back(rng):
    return room(mix(ui_click(rng, 900), sweep_sine(0.15, 400, 200, 15) * env(0.15, 0.002, 0.04) * 0.4), 0.4, 0.2, rng)


def ui_open(rng):
    return room(mix(whoosh(rng, 0.25, 300, 1200) * 0.6, bell(440, 0.8, rng, 0.3) * 0.3), 0.6, 0.3, rng)


R = np.random.default_rng
if __name__ == '__main__':
    for i in range(4):
        save(f'hit_light_{i}', punch(R(10 + i), 0.0))
        save(f'hit_heavy_{i}', punch(R(20 + i), 1.0))
        save(f'whiff_{i}', whoosh(R(30 + i), 0.14 + 0.02 * i, 700, 3000), -6)
    for i in range(3):
        save(f'dash_{i}', whoosh(R(40 + i), 0.2, 300, 2200, low=0.6), -4)
        save(f'grab_{i}', grab(R(50 + i)), -3)
        save(f'hurt_{i}', hurt(R(60 + i)))
        save(f'enemy_death_{i}', enemy_death(R(70 + i)), -2)
        save(f'ichor_{i}', ichor(R(80 + i)), -10)
    save('slam', slam(R(90)))
    save('throw', whoosh(R(91), 0.3, 200, 1500, low=1.0), -3)
    save('throw_impact', punch(R(92), 0.7))
    save('discharge', discharge(R(93)))
    save('player_death', player_death(R(94)))
    save('telegraph', telegraph(R(95)), -4)
    save('telegraph_boss', telegraph(R(96), True), -2)
    save('boss_phase', boss_phase(R(97)))
    save('ui_move', ui_click(R(98)), -12)
    save('ui_select', ui_select(R(99)), -6)
    save('ui_back', ui_back(R(100)), -8)
    save('ui_open', ui_open(R(101)), -8)
    print('done')
