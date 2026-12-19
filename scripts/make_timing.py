#!/usr/bin/env python3
"""Ukur voice over milik pengguna -> timing per baris naskah.
Pakai: make_timing.py vo.(wav|mp3|m4a) naskah.txt timing.json [--noise -35] [--sil 0.25]
naskah.txt = satu baris per frasa/shot. Rekam dengan jeda >= 0.4 dtk antar baris agar terdeteksi.
"""
import sys, re, json, subprocess, argparse

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('vo'); ap.add_argument('script'); ap.add_argument('out')
    ap.add_argument('--noise', default='-35'); ap.add_argument('--sil', default='0.25'); a = ap.parse_args()
    lines = [l.strip() for l in open(a.script, encoding='utf-8') if l.strip()]
    D = dur(a.vo)
    r = subprocess.run(['ffmpeg', '-i', a.vo, '-af', f'silencedetect=noise={a.noise}dB:d={a.sil}', '-f', 'null', '-'], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    sil = list(zip(st, en + [D] * (len(st) - len(en))))
    segs = []; cur = 0.0
    for s0, s1 in sil:
        if s0 - cur > .12: segs.append([cur, s0])
        cur = s1
    if D - cur > .12: segs.append([cur, D])
    note = []
    while len(segs) > len(lines):  # gabung segmen dengan jeda terkecil
        i = min(range(len(segs) - 1), key=lambda k: segs[k + 1][0] - segs[k][1])
        segs[i][1] = segs[i + 1][1]; del segs[i + 1]; note.append('gabung segmen')
    while len(segs) < len(lines):  # pecah segmen terpanjang
        i = max(range(len(segs)), key=lambda k: segs[k][1] - segs[k][0]); m = (segs[i][0] + segs[i][1]) / 2
        segs.insert(i + 1, [m, segs[i][1]]); segs[i][1] = m; note.append('pecah segmen (jeda kurang jelas)')
    out = [{'i': i, 'text': lines[i], 't0': round(max(0, segs[i][0] - .05), 3), 't1': round(min(D, segs[i][1] + .1), 3)} for i in range(len(lines))]
    json.dump({'duration': D, 'lines': out, 'warnings': sorted(set(note))}, open(a.out, 'w'), ensure_ascii=False, indent=1)
    print(f'{len(lines)} baris, {D:.2f} dtk', ('| PERINGATAN: ' + ', '.join(sorted(set(note)))) if note else '| OK')

if __name__ == '__main__': main()
