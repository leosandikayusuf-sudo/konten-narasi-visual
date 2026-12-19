#!/usr/bin/env python3
"""Render video dari spec + world.svg (+ screen.svg) + voice over opsional.
Pakai: render.py --spec spec.json --world world.svg [--screen screen.svg] [--vo vo.wav --timing timing.json]
                 --out out.mp4 [--fps 60] [--blur 1] [--workers 2]
--blur N: render N sub-frame per frame lalu rata-ratakan (motion blur, lebih halus, lebih lambat).
Waktu di spec boleh berupa angka atau referensi baris VO: "L3" (awal baris 3), "L3e" (akhir), "L3+0.4", "END".
"""
import json, os, re, subprocess, sys, argparse, shutil, io
from multiprocessing import Pool
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(HERE, '..', 'engine')

def resolve(o, T, D):
    ref = re.compile(r'^(?:L(\d+)(e?)|END)([+-]\d*\.?\d+)?$')
    if isinstance(o, dict): return {k: resolve(v, T, D) for k, v in o.items()}
    if isinstance(o, list): return [resolve(v, T, D) for v in o]
    if isinstance(o, str):
        m = ref.match(o)
        if m:
            if o.startswith('END'): base = D
            else:
                if T is None: sys.exit(f'Referensi waktu "{o}" butuh --timing')
                ln = T['lines'][int(m.group(1))]; base = ln['t1'] if m.group(2) else ln['t0']
            return base + (float(m.group(3)) if m.group(3) else 0)
    return o

def autoline(spec, T, D):
    if T is None: return
    L = T['lines']; sh = spec['shots']
    for s in sh:
        if 'line' in s: s['t0'] = 0 if s is sh[0] else L[s['line']]['t0']
    for i, s in enumerate(sh): s['t1'] = sh[i + 1]['t0'] if i + 1 < len(sh) else D
    for sb in spec.get('subs', []):
        if 'line' in sb:
            l = L[sb['line']]; sb['t0'] = l['t0']; sb['t1'] = l['t1'] + .15; sb.setdefault('text', l['text'])

def worker(args):
    html, size, frames, fps, blur, shutter, outdir = args
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={'width': size[0], 'height': size[1]})
        pg.goto('file://' + html); pg.wait_for_timeout(600)
        for i in frames:
            if blur <= 1:
                pg.evaluate(f'render({i / fps})'); pg.screenshot(path=f'{outdir}/f{i:05d}.jpg', type='jpeg', quality=92)
            else:
                acc = None
                for j in range(blur):
                    off = ((j + .5) / blur - .5) * shutter / fps
                    pg.evaluate(f'render({max(0, i / fps + off)})')
                    im = np.asarray(Image.open(io.BytesIO(pg.screenshot(type='jpeg', quality=95))).convert('RGB'), dtype=np.float32)
                    acc = im if acc is None else acc + im
                Image.fromarray((acc / blur).astype(np.uint8)).save(f'{outdir}/f{i:05d}.jpg', quality=92)
        br.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--spec', required=True); ap.add_argument('--world', required=True); ap.add_argument('--screen')
    ap.add_argument('--vo'); ap.add_argument('--timing'); ap.add_argument('--out', required=True)
    ap.add_argument('--fps', type=int, default=60); ap.add_argument('--blur', type=int, default=1)
    ap.add_argument('--shutter', type=float, default=.6); ap.add_argument('--workers', type=int, default=2)
    ap.add_argument('--work', default=None); a = ap.parse_args()
    T = json.load(open(a.timing)) if a.timing else None
    spec = json.load(open(a.spec)); D0 = (T['duration'] + .8) if T else spec.get('duration', 30)
    spec = resolve(spec, T, D0); D = spec.get('duration', D0) if not T else D0
    autoline(spec, T, D); spec['duration'] = D
    work = a.work or os.path.splitext(a.out)[0] + '_work'; shutil.rmtree(work, ignore_errors=True); os.makedirs(work + '/fr')
    html = open(os.path.join(ENG, 'stage.html'), encoding='utf-8').read()
    html = html.replace('/*SPEC*/null', json.dumps(spec, ensure_ascii=False)).replace('<!--WORLD-->', open(a.world, encoding='utf-8').read())
    html = html.replace('<!--SCREEN-->', open(a.screen, encoding='utf-8').read() if a.screen else '')
    open(work + '/stage.html', 'w', encoding='utf-8').write(html)
    w, h = spec['size']
    Image.fromarray((np.random.default_rng(1).random((h, w)) * 255).astype('uint8'), 'L').save(work + '/grain.png')
    n = int(D * a.fps); idx = list(range(n)); chunks = [idx[k::a.workers] for k in range(a.workers)]
    with Pool(a.workers) as pool:
        pool.map(worker, [(os.path.abspath(work + '/stage.html'), spec['size'], c, a.fps, a.blur, a.shutter, os.path.abspath(work + '/fr')) for c in chunks])
    wav = work + '/audio.wav'
    cmd = [sys.executable, os.path.join(HERE, 'build_audio.py'), a.spec if not T else work + '/spec.resolved.json', wav, '--duration', str(D)]
    json.dump(spec, open(work + '/spec.resolved.json', 'w'), ensure_ascii=False)
    cmd[2] = work + '/spec.resolved.json'
    if a.vo: cmd += ['--vo', a.vo]
    subprocess.run(cmd, check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(a.fps), '-i', work + '/fr/f%05d.jpg', '-i', wav, '-c:v', 'libx264',
                    '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-af', 'loudnorm=I=-14:TP=-1.5',
                    '-shortest', '-movflags', '+faststart', a.out], check=True)
    print('selesai:', a.out, f'{D:.1f}s', a.fps, 'fps')

if __name__ == '__main__': main()
