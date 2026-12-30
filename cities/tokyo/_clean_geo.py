"""One-off clean-up of cities/tokyo/geo.json (then city.json geo.manual = true, so the Preview action keeps it).
The terrain tiles give Tokyo's flat, built-up waterfront as a speckle of 0–5 m cells, so the generated map had
hundreds of fake ponds and the Sumida (not area-mapped as a named river in OSM) was missing. Here:
  1. majority filter (removes single-cell specks), 2. water bodies < MIN_LAKE_KM2 not connected to the bay -> land,
  3. land specks < MIN_ISLE_KM2 in the bay -> water, 4. the Sumida and the lower Arakawa carved as rivers along the
  sourced bridge points (≈ in between, research.md "Geography"), 5. sd/elevation recomputed.
Run once: python3 cities/tokyo/_clean_geo.py"""
import base64, json, math, os, sys
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from geo_common import signed_distance  # noqa: E402

KZ = 110.574
MIN_LAKE_KM2, MIN_ISLE_KM2 = 0.25, 0.03
# Sumida: Senju Ōhashi, (≈ bend), Azuma, Ryōgoku, Shin-Ōhashi, Eitai, (≈ mouth west of Tsukishima)
SUMIDA = [(35.7800, 139.7250), (35.7600, 139.7500), (35.7480, 139.7720), (35.7440, 139.7880), (35.7394, 139.7976), (35.7330, 139.8060), (35.7230, 139.8060),
          (35.7101, 139.7989), (35.7000, 139.7950), (35.6943, 139.7887), (35.6875, 139.7921), (35.6763, 139.7876),
          (35.6680, 139.7800), (35.6620, 139.7750), (35.6560, 139.7720), (35.6500, 139.7680), (35.6430, 139.7640)]
ARAKAWA = [(35.7800, 139.7250), (35.7700, 139.7700), (35.7620, 139.8000), (35.7520, 139.8150), (35.7440, 139.8290), (35.7300, 139.8400),
           (35.7085, 139.8415), (35.6880, 139.8500), (35.6650, 139.8480), (35.6450, 139.8480)]
RIVERS = [(SUMIDA, 170), (ARAKAWA, 420)]


def clean(L, lat0, lon0):
    nx, nz, cell = L['nx'], L['nz'], L['cell_km']
    sd = np.frombuffer(base64.b64decode(L['sd_b64']), '<i2').reshape(nz, nx).astype(float)
    el = np.frombuffer(base64.b64decode(L['elev_b64']), '<i2').reshape(nz, nx).astype(float)
    land = sd > 0
    land = ndimage.median_filter(land.astype(np.uint8), size=5).astype(bool)
    cell_km2 = cell * cell
    lab, n = ndimage.label(~land)
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    for i, s in enumerate(sizes, start=1):
        if i not in edge and s * cell_km2 < MIN_LAKE_KM2:
            land[lab == i] = True
    lab, n = ndimage.label(land)
    sizes = ndimage.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    for i, s in enumerate(sizes, start=1):
        if s * cell_km2 < MIN_ISLE_KM2:
            land[lab == i] = False
    k = 111.32 * math.cos(math.radians(lat0))
    img = Image.new('L', (nx, nz), 0); dr = ImageDraw.Draw(img)
    for path, w in RIVERS:
        pts = [(((lon - lon0) * k - L['x0']) / cell, (-(lat - lat0) * KZ - L['z0']) / cell) for lat, lon in path]
        dr.line(pts, fill=1, width=max(1, int(round(w / 1000 / cell))), joint='curve')
    land &= ~np.array(img, dtype=bool)
    sd2 = signed_distance(land, cell)
    el2 = np.where(land, np.maximum(el, 0.5), np.minimum(el, -1))
    L['sd_b64'] = base64.b64encode(np.clip(np.round(sd2), -32000, 32000).astype('<i2').tobytes()).decode()
    L['elev_b64'] = base64.b64encode(np.clip(np.round(el2), -500, 4000).astype('<i2').tobytes()).decode()
    return float(land.mean())


gp = os.path.join(HERE, 'geo.json')
g = json.load(open(gp))
if g.get('meta', {}).get('cleaned'):
    sys.exit('geo.json already cleaned')
lat0, lon0 = g['origin']
print('full land', clean(g, lat0, lon0))
print('core land', clean(g['core'], lat0, lon0))
g['meta']['cleaned'] = 'cities/tokyo/_clean_geo.py'
json.dump(g, open(gp, 'w'), separators=(',', ':'))
