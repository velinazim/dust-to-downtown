"""Overlay (year, era, population, title cards) on the Blender frames and encode the video.

  python3 tools/blender_city/assemble.py <scenedir> <framesdir> <out.mp4> [--music file.wav]
"""
import argparse
import json
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda n, s: ImageFont.truetype(os.path.join(HERE, 'fonts', n), s)


def fmt_pop(p):
    if p >= 1e6:
        return f'{p / 1e6:.1f} million'.replace('.0 ', ' ')
    if p >= 1e4:
        return f'{int(round(p, -3)):,}'
    return f'{int(round(p, -2)):,}'


class Info:
    def __init__(self, meta):
        cfg = meta['config']
        self.fps, self.total = cfg['fps'], cfg['seconds']
        self.hold0, self.hold1 = cfg.get('hold_start_s', 1.5), cfg.get('hold_end_s', 5.0)
        self.years = np.array(meta['timeline']['years'])
        self.frac = np.array(meta['timeline']['frac'])
        self.segs = meta['segments']
        self.name = meta['name']['en']

    def year(self, t):
        u = np.clip((t - self.hold0) / (self.total - self.hold0 - self.hold1), 0, 1)
        return float(np.interp(u, self.frac, self.years))

    def seg(self, y):
        k = 0
        for i, s in enumerate(self.segs):
            if s['year'] <= y:
                k = i
        return self.segs[k], k

    def pop(self, y):
        pts = []
        for i, s in enumerate(self.segs):
            if s.get('pop'):
                y1 = self.segs[i + 1]['year'] if i + 1 < len(self.segs) else 2026
                pts += [(s['year'], s['pop'][0]), (y1 - 0.01, s['pop'][1])]
        if not pts or y < pts[0][0] - 30:
            return None
        a = np.array(pts)
        return float(np.interp(y, a[:, 0], a[:, 1]))


def shadow_text(img, xy, text, font, fill=(255, 255, 255, 255), anchor='la', blur=6, alpha=150, spacing=0):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.text((xy[0] + 2, xy[1] + 3), text, font=font, fill=(0, 0, 0, alpha), anchor=anchor)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(sh)
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, anchor=anchor)


def overlay(info, t, W=1920, H=1080):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y = info.year(t)
    s, k = info.seg(y)
    # intro card
    if t < 4.2:
        a = int(255 * min(1, (4.2 - t) / 0.8)) if t > 3.4 else int(255 * min(1, t / 0.5))
        shadow_text(img, (W // 2, H // 2 - 40), info.name.upper(), F('Cinzel-Bold.ttf', 132), (255, 255, 255, a), 'mm', 10, int(a * 0.6))
        shadow_text(img, (W // 2, H // 2 + 70), '880 Years in 60 Seconds', F('Cormorant-Italic.ttf', 54), (255, 248, 230, a), 'mm', 8, int(a * 0.6))
    # end card
    if t > info.total - 4.0:
        a = int(255 * min(1, (t - (info.total - 4.0)) / 0.8))
        shadow_text(img, (W // 2, H // 2 - 30), f'{info.name.upper()} TODAY', F('Cinzel-Bold.ttf', 96), (255, 255, 255, a), 'mm', 10, int(a * 0.6))
        shadow_text(img, (W // 2, H // 2 + 60), 'Dust to Downtown', F('Cormorant-Italic.ttf', 46), (255, 248, 230, a), 'mm', 8, int(a * 0.6))
    # year (bottom left)
    yr = int(min(2026, round(y)))
    shadow_text(img, (64, H - 70), f'{yr}', F('Cinzel-Bold.ttf', 104), anchor='ls', blur=8, alpha=170)
    # era + city (top left)
    shadow_text(img, (66, 74), s['era']['en'].upper(), F('Cinzel-SemiBold.ttf', 24), (255, 250, 238, 235), 'ls', 5, 150)
    shadow_text(img, (64, 120), info.name, F('Cormorant-SemiBold.ttf', 46), anchor='ls', blur=6, alpha=160)
    # population (top right)
    p = info.pop(y)
    if p:
        shadow_text(img, (W - 64, 100), fmt_pop(p), F('Cormorant-SemiBold.ttf', 50), anchor='rs', blur=6, alpha=160)
        shadow_text(img, (W - 66, 134), 'POPULATION', F('Cinzel-SemiBold.ttf', 20), (255, 250, 238, 230), 'rs', 5, 150)
    shadow_text(img, (W - 64, H - 46), 'DUST TO DOWNTOWN', F('Cinzel-SemiBold.ttf', 18), (255, 255, 255, 150), 'rs', 4, 120)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scene')
    ap.add_argument('frames')
    ap.add_argument('out')
    ap.add_argument('--music', default='')
    a = ap.parse_args()
    meta = json.load(open(os.path.join(a.scene, 'meta.json')))
    info = Info(meta)
    n = int(info.total * info.fps)
    tmp = a.frames.rstrip('/') + '_ov'
    os.makedirs(tmp, exist_ok=True)
    last = None
    missing = []
    for f in range(n):
        p = os.path.join(a.frames, f'f_{f:05d}.png')
        if os.path.exists(p):
            last = p
        else:
            missing.append(f)
            p = last
        if p is None:
            continue
        im = Image.open(p).convert('RGBA')
        if im.size != (1920, 1080):
            im = im.resize((1920, 1080), Image.LANCZOS)
        im.alpha_composite(overlay(info, f / info.fps))
        im.convert('RGB').save(os.path.join(tmp, f'o_{f:05d}.jpg'), quality=95)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(info.fps), '-i', os.path.join(tmp, 'o_%05d.jpg')]
    if a.music and os.path.exists(a.music):
        cmd += ['-i', a.music, '-shortest', '-c:a', 'aac', '-b:a', '192k',
                '-af', f'afade=t=out:st={info.total - 3}:d=3']
    cmd += ['-c:v', 'libx264', '-preset', 'slow', '-crf', os.environ.get('CRF', '21'), '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out]
    subprocess.run(cmd, check=True)
    print('video', a.out, 'missing frames', len(missing), missing[:20])


if __name__ == '__main__':
    main()
