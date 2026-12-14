"""Act 2 SFX + area music (original, CC0). Reuses synth_sfx / synth_music.
Usage: python3 synth_act2.py <sfx_out> <music_out>
"""
import sys, os
import numpy as np
from scipy import signal
SFX_OUT, MUS_OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], SFX_OUT]
import synth_sfx as S
import synth_music as M
from synth_sfx import (noise, env, bp, lp, hp, mix, sat, room, sweep_sine, whoosh, t_, SR,
                       punch, slam, grab, galv, bell, moving_filter_noise)
S.OUT = SFX_OUT
os.makedirs(MUS_OUT, exist_ok=True)
R = np.random.default_rng
save = S.save


def water(rng, dur, amt=1.0):
    """Splash + bubbles."""
    spl = bp(noise(dur, rng), 400, 4000) * env(dur, 0.005, dur / 5)
    bub = np.zeros(int(dur * SR))
    for _ in range(int(30 * dur)):
        p = rng.integers(0, len(bub) - 2000)
        f = rng.uniform(300, 1200)
        bub[p:p + 2000] += sweep_sine(2000 / SR, f, f * 1.8, -8) * env(2000 / SR, 0.001, 0.008) * rng.uniform(.1, .4)
    return mix(spl, bub) * amt


def rattle(rng, dur, n=30, lo=800, hi=3500):
    x = np.zeros(int(dur * SR))
    for _ in range(n):
        p = rng.integers(0, len(x) - 600)
        x[p:p + 600] += bp(noise(600 / SR, rng), lo, hi) * env(600 / SR, 0.0001, 0.003) * rng.uniform(.2, 1)
    return x


def voice(rng, dur, f_path, formants, vib=5.5, rough=0.0):
    """Crude formant voice: saw source along f_path (list of Hz), bandpassed."""
    n = int(dur * SR)
    f = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(f_path)), f_path)
    f = f * (1 + 0.02 * np.sin(2 * np.pi * vib * t_(dur))) * (1 + rough * 0.05 * lp(rng.standard_normal(n), 40) * 20)
    src = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR)
    out = sum(bp(src, fc * 0.85, fc * 1.15) * a for fc, a in formants)
    return out * env(dur, dur * 0.1, dur / 2.5)


def chirps(rng, dur, n, f0=2500, f1=4500):
    x = np.zeros(int(dur * SR))
    for _ in range(n):
        p = rng.integers(0, len(x) - 4000)
        f = rng.uniform(f0, f1)
        c = np.sin(2 * np.pi * np.cumsum(f + 600 * np.sin(2 * np.pi * 30 * t_(0.09))) / SR) * env(0.09, 0.005, 0.03)
        x[p:p + len(c)] += c * rng.uniform(.3, 1)
    return x


def fire(rng, dur):
    roar = lp(noise(dur, rng), 900) * env(dur, dur * 0.2, dur / 2)
    return mix(roar, rattle(rng, dur, int(40 * dur), 2000, 7000) * 0.4, whoosh(rng, dur, 200, 1500) * 0.5)


def charge(rng, dur):
    t = t_(dur)
    tone = np.sin(2 * np.pi * np.cumsum(80 + 900 * (t / dur) ** 2) / SR) * (t / dur) * 0.6
    return mix(tone, galv(rng, dur) * (0.3 + t / dur)) * env(dur, dur * 0.8, dur)


def coins(rng):
    x = np.zeros(int(0.8 * SR))
    for i in range(6):
        b = bell(rng.uniform(2200, 3400), 0.35, rng, 0.8) * rng.uniform(.3, 1)
        p = int((0.02 + i * 0.05 + rng.uniform(0, .03)) * SR)
        x[p:p + len(b)] += b[: len(x) - p]
    return room(x, 0.4, 0.2, rng)


def gulps(rng):
    x = np.zeros(int(1.1 * SR))
    for i in range(3):
        g = mix(lp(noise(0.12, rng), 500) * env(0.12, 0.01, 0.03), sweep_sine(0.12, 180, 90, 20) * env(0.12, 0.005, 0.04) * 0.6)
        p = int(i * 0.3 * SR)
        x[p:p + len(g)] += g
    return mix(x, np.concatenate([np.zeros(int(0.95 * SR)), bell(880, 0.6, rng, 0.2) * 0.2]))


def sfx():
    for i in range(4):
        rng = R(200 + i)
        save(f'creature_step_{i}', mix(lp(noise(0.08, rng), 250) * env(0.08, 0.002, 0.015),
                                      bp(noise(0.06, rng), 1500, 5000) * env(0.06, 0.001, 0.01) * 0.15), -14)
    save('drowned_bargeman_grapple', mix(grab(R(210)), water(R(211), 0.4, 0.5)), -2)
    rng = R(212)
    d = 0.9
    scrape = bp(noise(d, rng), 250, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t_(d))) * env(d, 0.05, 0.4)
    save('drowned_bargeman_drag', mix(scrape, water(rng, d, 0.4)), -3)
    rng = R(213)
    shimmer = sum(np.sin(2 * np.pi * f * t_(0.7)) for f in (660, 667, 990, 1002)) * (0.5 + 0.5 * np.sin(2 * np.pi * 12 * t_(0.7)))
    save('river_wraith_phase', room(mix(whoosh(rng, 0.7, 3000, 300)[::-1], shimmer * env(0.7, 0.2, 0.25) * 0.2), 0.8, 0.4, rng), -4)
    save('river_wraith_strike', room(mix(whoosh(R(214), 0.18, 1200, 5000), bell(1800, 0.5, R(214), 0.5) * 0.3), 0.5, 0.3), -3)
    for i in range(2):
        save(f'imp_slash_{i}', mix(whoosh(R(215 + i), 0.1, 2000, 6000), rattle(R(217 + i), 0.08, 6, 3000, 8000) * 0.3), -4)
    save('possessed_drinker_throw', whoosh(R(220), 0.25, 400, 2500, 0.3), -5)
    rng = R(221)
    glass = np.zeros(int(0.8 * SR))
    for _ in range(18):
        b = bell(rng.uniform(2500, 6000), rng.uniform(.1, .3), rng, 1.0) * rng.uniform(.1, .6)
        p = rng.integers(0, int(0.15 * SR))
        glass[p:p + len(b)] += b
    save('bottle_shatter', room(mix(hp(noise(0.05, rng), 2000) * env(0.05, 0.0005, 0.01), glass * 0.6), 0.3, 0.2, rng), -2)
    save('wolf_bite', sat(mix(hp(noise(0.01, R(222)), 3000) * env(0.01, 0.0002, 0.002), punch(R(223), 0.3) * 0.7), 2.0), -2)
    save('wolf_howl', room(voice(R(224), 2.2, [380, 620, 700, 650, 480], [(500, 1), (900, .5), (2500, .2)]), 1.5, 0.4), -4)
    for i in range(3):
        save(f'plague_rat_squeak_{i}', chirps(R(225 + i), 0.4, 3), -12)
    save('plague_rat_bite', mix(hp(noise(0.008, R(228)), 3500) * env(0.008, 0.0002, 0.002), rattle(R(228), 0.05, 5, 1500, 5000) * .5), -6)
    rng = R(229)
    d = 1.6
    hiss = lp(hp(noise(d, rng), 200), 3000) * env(d, 0.5, 0.6)
    save('plague_sailor_miasma', room(mix(hiss, water(rng, d, 0.25) * 0.5, sweep_sine(d, 70, 50, 1) * env(d, 0.3, 0.6) * 0.4), 0.8, 0.3, rng), -6)
    save('bone_fence', room(mix(rattle(R(230), 0.5, 40), punch(R(231), 0.2) * 0.5), 0.3, 0.2), -3)
    # Baba Yaga's hut
    save('baba_yaga_hut_stomp', slam(R(240)))
    rng = R(241)
    creak = lp(hp(signal.sawtooth(2 * np.pi * np.cumsum(45 + 25 * t_(0.5)) / SR), 200), 1800) * env(0.5, 0.05, 0.2)
    save('baba_yaga_hut_hop', mix(creak * 0.5, whoosh(rng, 0.5, 200, 1200, 0.8)), -3)
    save('baba_yaga_hut_land', mix(slam(R(242)), rattle(R(243), 0.6, 30) * 0.4))
    save('baba_yaga_bone_trap', room(mix(rattle(R(244), 0.6, 50, 600, 3000) * np.linspace(0.3, 1, int(0.6 * SR)), punch(R(245), 0.6)), 0.4, 0.2), -2)
    save('baba_yaga_witch_fire', room(fire(R(246), 0.9), 0.5, 0.2), -2)
    # Orlok
    rng = R(250)
    save('orlok_shadowstep', room(mix(whoosh(rng, 0.5, 4000, 200)[::-1] * 0.7, sweep_sine(0.6, 120, 30, 6) * env(0.6, 0.01, 0.2)), 1.0, 0.4, rng), -3)
    for i in range(3):
        save(f'orlok_claw_{i}', mix(whoosh(R(251 + i), 0.12, 1500, 5000), bp(noise(0.15, R(251 + i)), 2500, 7000) * env(0.15, 0.002, 0.04) * 0.5), -3)
    save('orlok_rat_summon', room(mix(chirps(R(255), 1.2, 14), sweep_sine(1.2, 60, 40, 1) * env(1.2, 0.2, 0.5) * 0.5, rattle(R(256), 1.2, 60, 500, 2500) * 0.2), 0.8, 0.3), -4)
    rng = R(257)
    save('orlok_hiss', room(mix(bp(noise(1.0, rng), 2000, 8000) * env(1.0, 0.05, 0.3),
                                voice(rng, 1.0, [90, 80, 70], [(300, 1), (700, .5)], 3, 1.0) * 0.6), 0.8, 0.3, rng), -3)
    # Bride
    t = t_(2.0)
    hum = sum(np.sin(2 * np.pi * 60 * k * t) / k for k in (1, 2, 3, 5)) * (0.8 + 0.2 * np.sin(2 * np.pi * 4 * t))
    save('bride_tether', mix(hum * 0.6, galv(R(260), 2.0) * 0.2), -6)  # loopable (no envelope)
    shriek = voice(R(261), 1.3, [700, 1150, 1050, 900], [(800, 1), (1200, .8), (2900, .5)], 7, 1.0)
    save('bride_shriek', room(sat(shriek, 3.0), 1.0, 0.35), -2)
    save('bride_berserk', room(sat(mix(voice(R(262), 1.8, [500, 1300, 800], [(700, 1), (1100, .8), (3000, .4)], 9, 2.0), galv(R(263), 1.8) * 0.6), 3.0), 1.0, 0.3), -1)
    save('victor_rod_channel', room(charge(R(264), 2.5), 0.8, 0.3), -3)
    save('shop_purchase', coins(R(270)), -6)
    save('elixir_drink', gulps(R(271)), -6)


# ---------------------------------------------------------------- music
def area(name, root, chords, bpm, bars, arp=0.0, drums=0.0, bowed_mel=None, bells=0, wind_amt=0.08, water_amt=0.0, cutoff=1000, seed=0):
    M.rng = np.random.default_rng(seed)
    T = M.Track(bars, bpm)
    b = T.beat
    dur_all = bars * 4 * b
    for m in (root - 24, root - 17):
        T.add(0, M.saw_ens(M.mtof(m), dur_all + 1, 6, 0.008, 300) * M.adsr(int((dur_all + 1) * SR), 2.0, 2.0), 0, 0.3)
    for bar in range(0, bars, 2):
        ch = chords[(bar // 2) % len(chords)]
        d = 8 * b + 0.6
        for k, m in enumerate(ch):
            T.add(bar * 4, M.saw_ens(M.mtof(m), d, 5, 0.01, cutoff) * M.adsr(int(d * SR), 1.2, 1.0), [-0.5, 0, 0.5, 0.2][k % 4], 0.15)
        T.add(bar * 4, M.bowed(M.mtof(ch[0] - 12), d, 800), 0, 0.28)
        if arp and bar >= 4:
            notes = ch + [ch[0] + 12]
            for bb in range(2):
                for e in range(8):
                    if M.rng.random() < 1 - arp:
                        continue
                    T.add((bar + bb) * 4 + e * 0.5, M.pluck(M.mtof(notes[[0, 1, 2, 1, 3, 2, 1, 2][e]] + 12), 1.2, 0.5), 0.35, 0.2)
    if drums:
        for bar in range(4, bars):
            T.add(bar * 4, M.drum(), 0, 0.8 * drums)
            T.add(bar * 4 + 2.5, M.drum(90, 50, 0.4, 0.4), 0.2, 0.4 * drums)
            if drums > 0.6:
                T.add(bar * 4 + 0.5, M.drum(60, 38, 0.5), 0, 0.5 * drums)
                for e in (1, 3):
                    T.add(bar * 4 + e, M.drum(220, 160, 0.12, 0.9), -0.3, 0.15)
    if bowed_mel:
        pos = (bars // 2) * 4
        for m, d in bowed_mel:
            if m:
                T.add(pos, M.bowed(M.mtof(m), d * b + 0.3, 2200), -0.2, 0.3)
            pos += d
    for k in range(bells):
        T.add(k * bars * 4 / max(bells, 1), M.bell(M.mtof(root + 12), 6.0), 0.6, 0.15)
    T.add(0, M.wind(dur_all), 0, wind_amt)
    if water_amt:
        T.add(0, hp(M.wind(dur_all), 1500), 0.3, water_amt)
    T.render(os.path.join(MUS_OUT, name + '_loop.wav'), 3.0, 0.35)


def music():
    # Rhine: river journey, A minor, flowing harpsichord.
    area('rhine', 57, [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 56, 59]], 92, 24, arp=0.85, drums=0.5,
         bowed_mel=[(69, 2), (67, 1), (65, 1), (64, 4), (62, 2), (64, 2), (60, 4)], water_amt=0.12, seed=1)
    # Leipzig: Auerbach's cellar, Faust's city. G minor, busy, driving.
    area('leipzig', 55, [[55, 58, 62], [51, 55, 58], [53, 57, 60], [50, 54, 57]], 104, 24, arp=0.95, drums=0.9,
         bowed_mel=[(67, 1), (69, 1), (70, 2), (69, 1), (67, 1), (66, 2), (67, 4)], bells=2, cutoff=1400, seed=2)
    # Baba Yaga's forest: E phrygian, ritual frame drums, sparse.
    area('yaga_forest', 52, [[52, 55, 59], [53, 57, 60], [52, 55, 59], [50, 53, 57]], 80, 24, arp=0.35, drums=0.7,
         bowed_mel=[(64, 3), (65, 1), (64, 4), (62, 2), (60, 2), (59, 4)], wind_amt=0.14, cutoff=800, seed=3)
    # Baltic port: F minor, ship bells, heavy.
    area('baltic_port', 53, [[53, 56, 60], [49, 53, 56], [51, 55, 58], [48, 52, 55]], 88, 24, arp=0.5, drums=0.8,
         bowed_mel=[(65, 2), (63, 2), (61, 2), (60, 2), (61, 4), (60, 4)], bells=3, water_amt=0.08, seed=4)
    # Orkney: bleak isle where the Bride is built. B minor, slow, mostly wind.
    area('orkney', 47, [[47, 50, 54], [43, 47, 50], [45, 49, 52], [42, 46, 49]], 72, 16, arp=0.25, drums=0.3,
         bowed_mel=[(59, 4), (57, 2), (55, 2), (54, 8)], wind_amt=0.2, cutoff=700, seed=5)


sfx()
music()
print('done')
