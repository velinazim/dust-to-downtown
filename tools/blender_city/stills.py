"""Stills with the overlay drawn on + one contact sheet: python3 tools/blender_city/stills.py <scene> <frames> <out>"""
import json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import Info, overlay  # noqa: E402

sc, fr, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
info = Info(json.load(open(os.path.join(sc, 'meta.json'))))
ims = []
for f in sorted(os.listdir(fr)):
    if not f.endswith('.png'):
        continue
    n = int(f[2:7])
    im = Image.open(os.path.join(fr, f)).convert('RGBA').resize((1920, 1080))
    im.alpha_composite(overlay(info, n / info.fps))
    im = im.convert('RGB')
    im.save(os.path.join(out, f.replace('.png', '.jpg')), quality=90)
    ims.append(im)
if ims:
    cols = 2
    rows = (len(ims) + 1) // 2
    sheet = Image.new('RGB', (cols * 960, rows * 540))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((960, 540)), ((i % cols) * 960, (i // cols) * 540))
    sheet.save(os.path.join(out, 'sheet.jpg'), quality=88)
