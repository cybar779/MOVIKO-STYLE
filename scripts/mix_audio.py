# -*- coding: utf-8 -*-
"""
Deterministic procedural SFX + Ambience + VO Ducking + Loudnorm audio mixer.
Outputs public/audio/mix.wav (-14 LUFS, TP <= -1 dBTP).
"""

import os
import sys
import subprocess
import numpy as np
import wave

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "python-renderer"))
from config import VO_PATH, MIX_WAV_PATH, TOTAL_DURATION_SEC, FPS, RAW_SUBTITLES

SR = 48000
N_SAMPLES = int(round(TOTAL_DURATION_SEC * SR))


def rng(seed):
    return np.random.default_rng(seed)


def env_ad(n, attack_s=0.01, release_s=0.1):
    a = max(1, int(attack_s * SR))
    r = max(1, int(release_s * SR))
    e = np.ones(n, dtype=np.float32)
    e[:min(n, a)] = np.linspace(0.0, 1.0, min(n, a))
    if n > r:
        e[-r:] = np.linspace(1.0, 0.0, r)
    return e


def sfx_whoosh(dur=0.35, seed=1):
    n = int(dur * SR)
    noise = rng(seed).standard_normal(n).astype(np.float32)
    # Simple moving average lowpass sweep
    t = np.linspace(0, 1, n, dtype=np.float32)
    tone = np.sin(2 * np.pi * (180 + 420 * t) * t) * 0.25
    out = (noise * 0.18 + tone) * np.maximum(0.0, np.sin(np.pi * t)) ** 1.5
    return out * 0.35


def sfx_tick(seed=2):
    n = int(0.05 * SR)
    t = np.linspace(0, 0.05, n, dtype=np.float32)
    return np.sin(2 * np.pi * 1600 * t) * np.exp(-t * 95) * 0.22


def sfx_impact(freq=75.0, dur=0.45):
    n = int(dur * SR)
    t = np.linspace(0, dur, n, dtype=np.float32)
    f = freq * np.exp(-t * 3.0) + 32.0
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 6.5) * 0.55


def sfx_ting(freq=1760.0, dur=0.45):
    n = int(dur * SR)
    t = np.linspace(0, dur, n, dtype=np.float32)
    sig = np.sin(2 * np.pi * freq * t) + 0.4 * np.sin(2 * np.pi * freq * 2.0 * t)
    return sig * np.exp(-t * 7.5) * 0.28


def sfx_heartbeat(dur=0.55):
    n = int(dur * SR)
    t = np.linspace(0, dur, n, dtype=np.float32)
    b1 = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 18)
    t2 = np.maximum(0.0, t - 0.18)
    b2 = np.sin(2 * np.pi * 50 * t2) * np.exp(-t2 * 22) * (t >= 0.18)
    return (b1 + 0.7 * b2) * 0.45


def sfx_alien(dur=0.65):
    n = int(dur * SR)
    t = np.linspace(0, dur, n, dtype=np.float32)
    f = 520 + 180 * np.sin(2 * np.pi * 7.5 * t)
    return np.sin(2 * np.pi * f * t) * env_ad(n, 0.05, 0.25) * 0.22


def sfx_boing(dur=0.45):
    n = int(dur * SR)
    t = np.linspace(0, dur, n, dtype=np.float32)
    f = 220 + 260 * np.sin(2 * np.pi * 8.0 * t) * np.exp(-t * 4)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 5.0) * 0.35


def sfx_sad_trombone(dur=1.4):
    n = int(dur * SR)
    out = np.zeros(n, dtype=np.float32)
    notes = [(0.0, 0.32, 233.0), (0.34, 0.32, 220.0), (0.68, 0.32, 207.6), (1.02, 0.38, 196.0)]
    for s0, d, f in notes:
        i0, i1 = int(s0 * SR), min(n, int((s0 + d) * SR))
        t = np.linspace(0, d, i1 - i0, dtype=np.float32)
        vib = 1.0 + (0.025 * np.sin(2 * np.pi * 6 * t) if f < 200 else 0.0)
        sig = (np.sin(2 * np.pi * f * vib * t) + 0.35 * np.sin(4 * np.pi * f * t)) * env_ad(i1 - i0, 0.03, 0.12)
        out[i0:i1] += sig * 0.25
    return out


def add_mono(buf_l, buf_r, sig, start_s, gain=1.0, pan=0.0):
    i0 = int(start_s * SR)
    i1 = min(N_SAMPLES, i0 + len(sig))
    if i1 <= i0:
        return
    seg = sig[:i1 - i0] * gain
    lg = math.sqrt(max(0.0, (1.0 - pan) * 0.5))
    rg = math.sqrt(max(0.0, (1.0 + pan) * 0.5))
    buf_l[i0:i1] += seg * lg
    buf_r[i0:i1] += seg * rg


import math


def main():
    os.makedirs(os.path.dirname(MIX_WAV_PATH), exist_ok=True)
    # 1. Load VO (mono -> stereo centered)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VO_PATH, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    vo_arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    vo_l = np.zeros(N_SAMPLES, dtype=np.float32)
    vo_r = np.zeros(N_SAMPLES, dtype=np.float32)
    n_vo = min(N_SAMPLES, len(vo_arr))
    vo_l[:n_vo] = vo_arr[:n_vo]
    vo_r[:n_vo] = vo_arr[:n_vo]

    # 2. Ambience bed (continuous across all 78.5s -> zero >1s silence)
    amb_l = np.zeros(N_SAMPLES, dtype=np.float32)
    amb_r = np.zeros(N_SAMPLES, dtype=np.float32)
    r_amb = rng(42)
    pink = np.cumsum(r_amb.standard_normal(N_SAMPLES).astype(np.float32))
    pink = np.diff(pink, prepend=0.0)
    # Smooth room tone + subtle fan hum in classroom
    t_all = np.linspace(0, TOTAL_DURATION_SEC, N_SAMPLES, dtype=np.float32)
    fan_hum = 0.015 * np.sin(2 * np.pi * 110 * t_all) + 0.008 * np.sin(2 * np.pi * 220 * t_all)
    amb_base = pink * 0.012 + fan_hum
    # Flashback (18.85s..22.24s) low-pass + wobble
    fb0, fb1 = int(18.85 * SR), int(22.24 * SR)
    wobble = 0.5 + 0.5 * np.sin(2 * np.pi * 1.8 * t_all[fb0:fb1])
    amb_base[fb0:fb1] = np.convolve(amb_base[fb0:fb1], np.ones(25)/25.0, mode="same") * (0.7 + 0.3 * wobble)
    amb_l[:] = amb_base
    amb_r[:] = amb_base

    # 3. Cue sheet SFX
    sfx_l = np.zeros(N_SAMPLES, dtype=np.float32)
    sfx_r = np.zeros(N_SAMPLES, dtype=np.float32)

    add_mono(sfx_l, sfx_r, sfx_whoosh(0.40, 1), 0.05, 0.55)
    add_mono(sfx_l, sfx_r, sfx_impact(70, 0.40), 5.65, 0.55)
    add_mono(sfx_l, sfx_r, sfx_whoosh(0.30, 3), 8.85, 0.45)
    for sec in range(1, 76):
        if not (19 <= sec <= 22):
            add_mono(sfx_l, sfx_r, sfx_tick(sec), float(sec), 0.25)
    add_mono(sfx_l, sfx_r, sfx_whoosh(0.50, 5), 18.80, 0.50)  # flashback transition
    # Guru walking footsteps panning left -> right (22.3s .. 24.8s)
    for k, st in enumerate([22.4, 22.85, 23.3, 23.75, 24.2]):
        pan = -0.7 + k * 0.35
        add_mono(sfx_l, sfx_r, sfx_impact(95, 0.14), st, 0.35, pan=pan)
    add_mono(sfx_l, sfx_r, sfx_impact(65, 0.50), 25.35, 0.60)  # panic
    for hb in [25.8, 26.7, 27.6, 28.5, 29.4]:
        add_mono(sfx_l, sfx_r, sfx_heartbeat(), hb, 0.50)
    add_mono(sfx_l, sfx_r, sfx_alien(), 31.2, 0.55)
    add_mono(sfx_l, sfx_r, sfx_ting(1760, 0.45), 33.1, 0.55)
    add_mono(sfx_l, sfx_r, sfx_ting(1568, 0.30), 37.8, 0.40)
    add_mono(sfx_l, sfx_r, sfx_ting(1975, 0.35), 38.9, 0.45)
    add_mono(sfx_l, sfx_r, sfx_impact(60, 0.55), 44.41, 0.70)  # Guru shouts
    add_mono(sfx_l, sfx_r, sfx_boing(), 46.12, 0.50)
    add_mono(sfx_l, sfx_r, sfx_sad_trombone(), 73.7, 0.45)
    add_mono(sfx_l, sfx_r, sfx_whoosh(0.40, 9), 75.95, 0.50)
    add_mono(sfx_l, sfx_r, sfx_ting(1320, 0.80), 76.2, 0.45)

    # 4. Ducking: -7 dB (factor 0.45) on ambience+SFX when VO is active
    duck = np.ones(N_SAMPLES, dtype=np.float32)
    for cue in RAW_SUBTITLES:
        s0 = max(0, int((cue["start"] / FPS - 0.05) * SR))
        s1 = min(N_SAMPLES, int((cue["end"] / FPS + 0.15) * SR))
        duck[s0:s1] = 0.45
    # Smooth ducking envelope (~100ms)
    duck = np.convolve(duck, np.ones(int(0.08 * SR)) / int(0.08 * SR), mode="same")

    mix_l = vo_l + (amb_l + sfx_l) * duck
    mix_r = vo_r + (amb_r + sfx_r) * duck
    stereo = np.stack([mix_l, mix_r], axis=-1)
    peak = float(np.max(np.abs(stereo)))
    if peak > 0.95:
        stereo = stereo * (0.90 / peak)

    raw_wav = MIX_WAV_PATH + ".raw.wav"
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(raw_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # Normalize to -14 LUFS, TP <= -1.0 dBTP via ffmpeg loudnorm
    cmd = [
        "ffmpeg", "-y", "-i", raw_wav,
        "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
        "-ar", str(SR), "-ac", "2", MIX_WAV_PATH
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(res.stderr)
    os.remove(raw_wav)
    print(f"Generated {MIX_WAV_PATH} successfully.")


if __name__ == "__main__":
    main()
