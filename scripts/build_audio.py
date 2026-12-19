#!/usr/bin/env python3
"""Bangun audio: bed + SFX (sintetis) + voice over milik pengguna (opsional).
Pakai: build_audio.py spec.json out.wav [--vo vo.wav] [--duration 29]
spec.audio = {"bed":{"type":"night|room|street|none","gain":0.5}, "duck":0.35,
              "sfx":[{"t":8.2,"type":"ring","dur":3,"gain":1}, ...]}
Tipe SFX: ring creak click heartbeat sting whoosh riser pop hit notify hush
"""
import json, sys, subprocess, wave, argparse, os
import numpy as np
SR = 44100

def lp(x, k): return np.convolve(x, np.ones(k) / k, mode='same')

def load_vo(path, n):
    tmp = path + '.tmp.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', str(SR),
                    '-af', 'loudnorm=I=-16:TP=-1.5', tmp], check=True)
    w = wave.open(tmp); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768; w.close(); os.remove(tmp)
    out = np.zeros(n); out[:min(n, len(a))] = a[:n]; return out

def build(spec, n, vo=None):
    A = spec.get('audio', {}); rng = np.random.default_rng(7)
    t = np.arange(n) / SR
    def env(a, b, fi=.05, fo=.1):
        e = ((t >= a) & (t < b)).astype(float)
        return e * np.clip((t - a) / max(fi, 1e-3), 0, 1) * np.clip((b - t) / max(fo, 1e-3), 0, 1)
    bed = A.get('bed', {'type': 'night', 'gain': .5}); bg = bed.get('gain', .5); kind = bed.get('type', 'night')
    mix = np.zeros(n)
    if kind != 'none':
        wind = lp(rng.standard_normal(n), 400) * 3 * (.6 + .4 * np.sin(t * .4))
        if kind == 'night':
            drone = np.sin(2 * np.pi * 55 * t) * .25 + np.sin(2 * np.pi * 82.4 * t) * .12
            cr = np.sin(2 * np.pi * 4300 * t) * (np.sin(2 * np.pi * 14 * t) > .6) * (np.sin(2 * np.pi * .7 * t) > -.2) * .05
            mix += (wind * .55 + drone * .35 + cr) * bg
        elif kind == 'room':
            mix += (lp(rng.standard_normal(n), 60) * 1.2 + np.sin(2 * np.pi * 50 * t) * .08) * bg
        elif kind == 'street':
            mix += (lp(rng.standard_normal(n), 120) * 2 * (.7 + .3 * np.sin(t * .9))) * bg
    def click(at, amp=.5):
        x = np.zeros(n); i = int(at * SR); L = int(.03 * SR)
        if i + L < n: x[i:i + L] = rng.standard_normal(L) * np.exp(-np.arange(L) / (SR * .004))
        return x * amp
    for s in A.get('sfx', []):
        a = s['t']; d = s.get('dur', 1); g = s.get('gain', 1); ty = s['type']; x = np.zeros(n)
        if ty == 'ring':
            ph = t % 1.6; pat = (ph < .12) | ((ph > .2) & (ph < .32)) | ((ph > .4) & (ph < .52))
            x = (np.sin(2 * np.pi * 1400 * t) + np.sin(2 * np.pi * 1100 * t)) * .5 * pat * env(a, a + d, .02, .2) * .35
        elif ty == 'creak':
            f = 300 + 120 * np.sin(2 * np.pi * 3 * (t - a)) + 60 * (t - a)
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(a, a + d, .15, .3) * .12 * (rng.standard_normal(n) * .3 + 1)
        elif ty == 'click': x = click(a, .5)
        elif ty == 'pop': x = click(a, .3)
        elif ty == 'heartbeat':
            tt = a; gap = .9
            while tt < a + d:
                for off, am in ((0, .9), (.22, .6)):
                    i = int((tt + off) * SR); L = int(.12 * SR)
                    if i + L < n: x[i:i + L] += np.sin(2 * np.pi * 60 * np.arange(L) / SR) * np.exp(-np.arange(L) / (SR * .03)) * am
                tt += gap; gap = max(.45, gap - .08)
            x *= .6
        elif ty == 'sting':
            fr = s.get('freq', 80); e = env(a, a + d, .01, d * .9)
            x = (np.sin(2 * np.pi * fr * t) + .4 * np.sin(2 * np.pi * fr * 1.5 * t)) * e * .35
        elif ty == 'hit':
            e = env(a, a + .5, .005, .45); x = (np.sin(2 * np.pi * 50 * t) * .8 + lp(rng.standard_normal(n), 8) * .4) * e * .6
        elif ty == 'whoosh':
            e = np.sin(np.pi * np.clip((t - a) / d, 0, 1)) * ((t >= a) & (t < a + d)); x = lp(rng.standard_normal(n), 30) * e * 1.2
        elif ty == 'riser':
            e = env(a, a + d, d * .9, .05); f = 200 + 900 * np.clip((t - a) / d, 0, 1) ** 2
            x = np.sin(2 * np.pi * np.cumsum(f) / SR) * e * .12 + lp(rng.standard_normal(n), 10) * e * .15
        elif ty == 'notify':
            e = env(a, a + .35, .005, .3); x = (np.sin(2 * np.pi * 880 * t) + np.sin(2 * np.pi * 1320 * t) * .6) * e * .25
        elif ty == 'hush':
            mix *= 1 - .9 * env(a, a + d, .3, .3); continue
        mix += x * g
    # voice over + ducking
    if vo is not None:
        w = lp(np.abs(vo), int(SR * .25)); duck = 1 - A.get('duck', .5) * np.clip(w * 12, 0, 1)
        mix = mix * duck + vo * 1.0
    mix *= np.clip(t / .4, 0, 1) * np.clip((n / SR - t) / .8, 0, 1)
    return mix / max(1e-6, np.max(np.abs(mix))) * .85

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('out')
    ap.add_argument('--vo'); ap.add_argument('--duration', type=float)
    a = ap.parse_args(); spec = json.load(open(a.spec)); dur = a.duration or spec.get('duration', 30)
    n = int(SR * dur); vo = load_vo(a.vo, n) if a.vo else None
    m = build(spec, n, vo); w = wave.open(a.out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((m * 32767).astype(np.int16).tobytes()); w.close()

if __name__ == '__main__': main()
