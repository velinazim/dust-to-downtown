"""Build the data for a detailed Blender city timelapse (pilot: Moscow, 60 s).

  python3 tools/blender_city/build.py <config.json> <osm.json.gz> <outdir>

Everything is in local metres (x east, y north) around config.center. Every object gets the year it appears
(yin) and the year it goes (yout), so the Blender side only needs the current year to show a frame:
  - terrain grid (elevation, built year per cell for the "settled ground" tint), water polygons
  - streets from the real OSM network, appearing when their district is settled (dirt first, paved later)
  - houses (wooden, then stone after 1812) on lots along the real streets, before the real buildings
  - the real OSM building footprints, rising at start_date (or an estimate from the district and height)
  - walls and towers from city.json, onion domes on churches, trees cleared as the city spreads
"""
import gzip
import json
import math
import os
import re
import sys

import mapbox_earcut as earcut
import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union

RNG = np.random.default_rng(1147)
NOW = 2026.0
NEVER = 9999.0


# ---------------------------------------------------------------- projection
class Proj:
    def __init__(self, lat0, lon0):
        self.lat0, self.lon0 = lat0, lon0
        self.kx = 111320.0 * math.cos(math.radians(lat0))
        self.ky = 110540.0

    def xy(self, lat, lon):
        return ((np.asarray(lon) - self.lon0) * self.kx, (np.asarray(lat) - self.lat0) * self.ky)

    def ll_list(self, pts):
        a = np.asarray(pts, float)
        x, y = self.xy(a[:, 0], a[:, 1])
        return np.stack([x, y], 1)


def geom_xy(P, g):
    """OSM 'geometry' list of {lat, lon} -> Nx2 local."""
    a = np.array([[p['lat'], p['lon']] for p in g if p], float)
    return P.ll_list(a) if len(a) else np.zeros((0, 2))


def osm_polys(P, el):
    """Polygons (shapely) of an OSM way / multipolygon relation."""
    if el['type'] == 'way':
        g = el.get('geometry') or []
        if len(g) < 4:
            return []
        xy = geom_xy(P, g)
        p = Polygon(xy)
        return [p if p.is_valid else p.buffer(0)]
    outers, inners = [], []
    for m in el.get('members', []):
        g = m.get('geometry') or []
        if len(g) < 2:
            continue
        ls = geom_xy(P, g)
        (outers if m.get('role') != 'inner' else inners).append(ls)
    # stitch member ways into rings
    def rings(parts):
        parts = [list(map(tuple, p)) for p in parts]
        out = []
        while parts:
            r = parts.pop(0)
            changed = True
            while r[0] != r[-1] and changed:
                changed = False
                for i, q in enumerate(parts):
                    if q[0] == r[-1]:
                        r += q[1:]; parts.pop(i); changed = True; break
                    if q[-1] == r[-1]:
                        r += q[::-1][1:]; parts.pop(i); changed = True; break
            if len(r) >= 4:
                out.append(r)
        return out
    try:
        holes = [Polygon(r) for r in rings(inners)]
        res = []
        for r in rings(outers):
            p = Polygon(r)
            if not p.is_valid:
                p = p.buffer(0)
            for h in holes:
                if p.contains(h.representative_point()):
                    p = p.difference(h)
            res.append(p)
        return res
    except Exception:  # noqa: BLE001
        return []


def flat_polys(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, MultiPolygon):
        return list(g.geoms)
    return [x for x in getattr(g, 'geoms', []) if isinstance(x, Polygon)]


def tri_poly(p):
    """earcut a shapely polygon (with holes) -> (verts Nx2, tris Mx3)."""
    rings = [np.asarray(p.exterior.coords)[:-1]] + [np.asarray(r.coords)[:-1] for r in p.interiors]
    rings = [r for r in rings if len(r) >= 3]
    if not rings:
        return np.zeros((0, 2)), np.zeros((0, 3), np.int64)
    v = np.concatenate(rings).astype(np.float64)
    ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    t = earcut.triangulate_float64(v, ends).reshape(-1, 3)
    return v, t.astype(np.int64)


# ---------------------------------------------------------------- terrain
def load_terrain(geo, P, half):
    import base64
    core = geo['core']
    nx, nz = core['nx'], core['nz']
    e = np.frombuffer(base64.b64decode(core['elev_b64']), '<i2').astype(np.float32).reshape(nz, nx)
    sd = np.frombuffer(base64.b64decode(core['sd_b64']), '<i2').astype(np.float32).reshape(nz, nx)
    cell = core['cell_km'] * 1000.0
    # grid coords are km relative to geo origin with z = south? find out from x0/z0 + origin
    olat, olon = geo['origin']
    gx = (core['x0'] * 1000.0 + np.arange(nx) * cell)
    gz = (core['z0'] * 1000.0 + np.arange(nz) * cell)
    # engine convention: x east, z south (three.js) -> y north = -z
    ox, oy = P.xy(olat, olon)
    X = gx + ox
    Y = -gz + oy
    return X, Y, e, sd


def sample_grid(X, Y, A, x, y):
    """bilinear sample of A (rows along Y, cols along X) at points."""
    fx = (np.asarray(x) - X[0]) / (X[1] - X[0])
    fy = (np.asarray(y) - Y[0]) / (Y[1] - Y[0])
    fx = np.clip(fx, 0, len(X) - 1.001)
    fy = np.clip(fy, 0, len(Y) - 1.001)
    i0, j0 = fy.astype(int), fx.astype(int)
    ty, tx = fy - i0, fx - j0
    a = A[i0, j0] * (1 - tx) + A[i0, j0 + 1] * tx
    b = A[i0 + 1, j0] * (1 - tx) + A[i0 + 1, j0 + 1] * tx
    return a * (1 - ty) + b * ty


# ---------------------------------------------------------------- settlement timing
class Settle:
    """built_year(x, y): when the city.json districts reach a point (min over districts), and density there."""

    def __init__(self, city, P, half, cell=20.0):
        self.cell = cell
        self.half = half
        n = int(2 * half / cell) + 1
        self.ax = np.linspace(-half, half, n)
        xx, yy = np.meshgrid(self.ax, self.ax)
        by = np.full(xx.shape, NEVER, np.float32)
        dens = np.zeros(xx.shape, np.float32)
        self.dpolys = []
        for d in city['districts']:
            if d.get('density', 0) <= 0.02:
                continue
            poly = Polygon(P.ll_list(d['poly']))
            for h in d.get('holes') or []:
                poly = poly.difference(Polygon(P.ll_list(h)))
            if not poly.is_valid:
                poly = poly.buffer(0)
            inside = shapely.contains_xy(poly, xx.ravel(), yy.ravel()).reshape(xx.shape)
            if not inside.any():
                continue
            gx, gy = P.xy(*d.get('grow_from', d['poly'][0]))
            dist = np.hypot(xx - gx, yy - gy)
            bx = np.asarray(shapely.get_coordinates(poly))
            dmax = max(np.hypot(*(bx - [gx, gy]).T).max(), 50.0)
            yr = d['from'] + (d['to'] - d['from']) * np.clip(dist / dmax, 0, 1) ** 0.85
            m = inside & (yr < by)
            by[m] = yr[m]
            dens[inside] = np.maximum(dens[inside], d['density'])
            self.dpolys.append((d, poly))
        self.by, self.dens = by, dens

    def at(self, x, y, what='by'):
        A = self.by if what == 'by' else self.dens
        i = np.clip(np.round((np.asarray(y) + self.half) / self.cell).astype(int), 0, len(self.ax) - 1)
        j = np.clip(np.round((np.asarray(x) + self.half) / self.cell).astype(int), 0, len(self.ax) - 1)
        return A[i, j]


# ---------------------------------------------------------------- helpers
def parse_year(s):
    if not s:
        return None
    m = re.search(r'(1[0-9]{3}|20[0-2][0-9])', str(s))
    return float(m.group(1)) if m else None


def num(s):
    try:
        return float(str(s).split(';')[0].replace('m', '').strip())
    except Exception:  # noqa: BLE001
        return None


def hexrgb(h):
    h = h.lstrip('#')
    return [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]


def pick(pal, n):
    cols = np.array([hexrgb(c) for c, _ in pal])
    w = np.array([w for _, w in pal], float)
    idx = RNG.choice(len(pal), n, p=w / w.sum())
    jit = RNG.uniform(0.92, 1.06, (n, 1))
    return np.clip(cols[idx] * jit, 0, 1)


class MeshAcc:
    """accumulates triangles with per-vertex and per-face attributes."""

    def __init__(self, vattrs=(), fattrs=()):
        self.V, self.T = [], []
        self.va = {k: [] for k in vattrs}
        self.fa = {k: [] for k in fattrs}
        self.n = 0

    def add(self, V, T, vat, fat):
        if len(T) == 0:
            return
        self.V.append(np.asarray(V, np.float32))
        self.T.append(np.asarray(T, np.int64) + self.n)
        nv, nf = len(V), len(T)
        for k in self.va:
            v = np.asarray(vat[k], np.float32)
            self.va[k].append(np.full(nv, float(v)) if v.ndim == 0 else v)
        for k in self.fa:
            v = np.asarray(fat[k], np.float32)
            if v.ndim == 0 or v.shape[0] != nf:
                v = np.broadcast_to(v, (nf,) + v.shape).copy()
            self.fa[k].append(v)
        self.n += nv

    def save(self, path, **extra):
        if not self.V:
            np.savez_compressed(path, V=np.zeros((0, 3), np.float32), T=np.zeros((0, 3), np.int32))
            return
        d = dict(V=np.concatenate(self.V), T=np.concatenate(self.T).astype(np.int32))
        for k, v in self.va.items():
            d['v_' + k] = np.concatenate(v).astype(np.float32)
        for k, v in self.fa.items():
            d['f_' + k] = np.concatenate(v).astype(np.float32)
        d.update(extra)
        np.savez_compressed(path, **d)
        return len(d['V']), len(d['T'])


def extrude(poly, z0, h, roof_h=0.0):
    """prism (walls + flat roof [+ low hip]) of a shapely polygon. Returns V (N,3), T, top-flag per vertex,
    face kind (0 wall, 1 roof)."""
    pv, pt = tri_poly(poly)
    if len(pt) == 0:
        return None
    n = len(pv)
    Vb = np.c_[pv, np.full(n, z0)]
    Vt = np.c_[pv, np.full(n, z0 + h)]
    V = [Vt]
    T = [pt[:, ::-1] * 0 + pt]  # roof tris (ccw from earcut ok upward? fix orientation below)
    kind = [np.ones(len(pt))]
    top = [np.ones(n)]
    # walls per ring
    rings = [np.asarray(poly.exterior.coords)[:-1]] + [np.asarray(r.coords)[:-1] for r in poly.interiors]
    base = n
    for r in rings:
        m = len(r)
        if m < 2:
            continue
        a = r
        b = np.roll(r, -1, 0)
        q = np.concatenate([np.c_[a, np.full(m, z0)], np.c_[b, np.full(m, z0)], np.c_[b, np.full(m, z0 + h)], np.c_[a, np.full(m, z0 + h)]])
        idx = np.arange(m)
        t1 = np.stack([base + idx, base + m + idx, base + 2 * m + idx], 1)
        t2 = np.stack([base + idx, base + 2 * m + idx, base + 3 * m + idx], 1)
        V.append(q)
        T += [t1, t2]
        kind += [np.zeros(m), np.zeros(m)]
        top.append(np.r_[np.zeros(2 * m), np.ones(2 * m)])
        base += 4 * m
    return np.concatenate(V), np.concatenate(T), np.concatenate(top), np.concatenate(kind)


# ---------------------------------------------------------------- main
def main():
    cfg_path, osm_path, out = sys.argv[1:4]
    cfg = json.load(open(cfg_path))
    os.makedirs(out, exist_ok=True)
    city = json.load(open(f"cities/{cfg['slug']}/city.json"))
    geo = json.load(open(f"cities/{cfg['slug']}/geo.json"))
    with gzip.open(osm_path, 'rt') as f:
        osm = json.load(f)
    lat0, lon0 = cfg['center']
    P = Proj(lat0, lon0)
    BH = cfg['build_half_km'] * 1000.0
    GH = cfg['ground_half_km'] * 1000.0
    TH = cfg.get('trees_half_km', cfg['ground_half_km']) * 1000.0
    vex = cfg.get('vertical_exaggeration', 1.3)
    log = {}

    # ---- terrain
    X, Y, E, SD = load_terrain(geo, P, GH)
    gx = np.arange(-GH, GH + 1, cfg.get('terrain_cell_m', 40.0))
    gxx, gyy = np.meshgrid(gx, gx)
    elev = sample_grid(X, Y, E, gxx, gyy)
    sdg = sample_grid(X, Y, SD, gxx, gyy)
    # water polygons from OSM (river, ponds) + river lines buffered
    water = []
    for el in osm['water']:
        tags = el.get('tags', {})
        if 'waterway' in tags:
            g = el.get('geometry') or []
            if len(g) >= 2:
                w = {'river': 40, 'canal': 18, 'stream': 5}.get(tags['waterway'], 6)
                if tags['waterway'] == 'river' and el.get('id') and 'Москва' in tags.get('name', '') :
                    w = 120
                water.append(LineString(geom_xy(P, g)).buffer(w / 2))
            continue
        water += osm_polys(P, el)
    water = [w for w in water if w.area > 30]
    WATER = unary_union(water).intersection(Polygon([(-GH, -GH), (GH, -GH), (GH, GH), (-GH, GH)]))
    log['water_km2'] = round(WATER.area / 1e6, 2)
    in_water = shapely.contains_xy(WATER, gxx.ravel(), gyy.ravel()).reshape(gxx.shape)
    near_w = shapely.contains_xy(WATER.buffer(60), gxx.ravel(), gyy.ravel()).reshape(gxx.shape)
    wl = float(np.percentile(elev[in_water], 30)) if in_water.any() else float(elev.min())
    z = (elev - wl) * vex
    z = np.maximum(z, 0.8)
    z[near_w] = np.minimum(z[near_w], 3.0)
    z[in_water] = -8.0
    # smooth a bit
    from scipy.ndimage import gaussian_filter
    z = gaussian_filter(z, 2.5)
    z[in_water] = np.minimum(z[in_water], -4.0)
    ZX, ZY, ZZ = gx, gx, z

    def zat(x, y):
        return sample_grid(ZX, ZY, ZZ, x, y)

    S = Settle(city, P, GH)
    by_grid = S.at(gxx, gyy).astype(np.float32)
    np.savez_compressed(os.path.join(out, 'terrain.npz'), x=gx.astype(np.float32), z=z.astype(np.float32),
                        by=by_grid, water_level=np.float32(0.0))
    wm = MeshAcc()
    for p in flat_polys(WATER):
        v, t = tri_poly(p)
        if len(t):
            wm.add(np.c_[v, np.zeros(len(v))], t, {}, {})
    log['water_tris'] = wm.save(os.path.join(out, 'water.npz'))

    # ---- open spaces (no houses): city.json open spaces + water + squares
    opens = [Polygon(P.ll_list(o['poly'])) for o in city.get('open_spaces', [])]
    OPEN = unary_union([o.buffer(0) for o in opens] + [WATER.buffer(8)])

    # ---- streets
    widths = {'motorway': 26, 'trunk': 24, 'primary': 18, 'secondary': 14, 'tertiary': 11, 'residential': 7,
              'unclassified': 7, 'living_street': 6, 'pedestrian': 8, 'service': 4.5}
    st = MeshAcc(vattrs=(), fattrs=('yin', 'cls'))
    street_lines = []
    for el in osm['roads']:
        tags = el.get('tags', {})
        hw = tags.get('highway')
        if hw not in widths or tags.get('tunnel') in ('yes', 'building_passage') or tags.get('bridge') == 'yes' and hw == 'service':
            continue
        xy = geom_xy(P, el.get('geometry') or [])
        if len(xy) < 2:
            continue
        if np.abs(xy).max() > GH:
            xy = xy[(np.abs(xy) <= GH).all(1)]
            if len(xy) < 2:
                continue
        w = widths[hw]
        is_bridge = tags.get('bridge') in ('yes', 'viaduct')
        line = LineString(xy)
        # split into ~60 m pieces so streets grow with the city
        L = line.length
        k = max(1, int(L // 60))
        for i in range(k):
            seg = shapely.ops.substring(line, L * i / k, L * (i + 1) / k)
            mid = seg.interpolate(0.5, normalized=True)
            yb = float(S.at(mid.x, mid.y))
            if yb >= NEVER:
                # outside every district: roads appear with the modern city
                yb = 1930.0 if hw in ('primary', 'trunk', 'secondary', 'motorway') else 1960.0
            if hw in ('motorway', 'trunk') and yb < 1930:
                yb = max(yb, 1935.0) if hw == 'motorway' else yb
            if hw == 'service':
                yb = max(yb, 1880.0)
            if is_bridge:
                yb = max(yb, 1880.0 if hw in ('footway', 'pedestrian') else 1700.0)
            poly = seg.buffer(w / 2, cap_style='flat')
            for p in flat_polys(poly):
                v, t = tri_poly(p)
                if len(t):
                    zz = zat(v[:, 0], v[:, 1]) + 0.25 + (0.1 if hw in ('primary', 'trunk', 'secondary') else 0)
                    if is_bridge:
                        zz = np.maximum(zz, 7.0)
                    st.add(np.c_[v, zz], t, {}, {'yin': yb, 'cls': list(widths).index(hw)})
            if hw != 'service':
                street_lines.append((seg, w, yb, hw))
    log['street_tris'] = st.save(os.path.join(out, 'streets.npz'))
    log['street_pieces'] = len(street_lines)
    STREETS = shapely.STRtree([s[0] for s in street_lines])
    street_w = np.array([s[1] for s in street_lines])

    # ---- real buildings
    bld = []  # (poly, yin, h, kind, tags)
    church_kw = ('church', 'cathedral', 'chapel')
    for el in osm['buildings']:
        tags = el.get('tags', {})
        for p in osm_polys(P, el):
            if p.is_empty or p.area < 12:
                continue
            c = p.centroid
            if abs(c.x) > BH or abs(c.y) > BH:
                continue
            lv = num(tags.get('building:levels'))
            h = num(tags.get('height'))
            btype = tags.get('building', 'yes')
            if h is None:
                if lv:
                    h = lv * 3.3 + 1.5
                else:
                    h = {'house': 8, 'detached': 8, 'garage': 3.5, 'garages': 3.5, 'shed': 3, 'kiosk': 3, 'roof': 5,
                         'church': 18, 'cathedral': 28, 'chapel': 10, 'industrial': 10, 'warehouse': 9,
                         'apartments': 20, 'commercial': 16, 'office': 18, 'retail': 8}.get(btype, 13)
            h = float(np.clip(h, 2.5, 380))
            yr = parse_year(tags.get('start_date') or tags.get('building:start_date') or tags.get('construction_date'))
            by = float(S.at(c.x, c.y))
            if yr is None:
                d = math.hypot(c.x, c.y)
                yr = 1880 + 55 * min(d / 4000, 1) + RNG.normal(0, 14)
                if h > 26:
                    yr = max(yr, 1952 + RNG.uniform(0, 30))
                if h > 60:
                    yr = max(yr, 1985 + RNG.uniform(0, 30))
                if btype in ('garage', 'garages', 'shed', 'kiosk'):
                    yr = max(yr, 1960 + RNG.uniform(0, 40))
                if by < NEVER:
                    yr = max(yr, by + 25)
                yr = min(yr, 2023)
            is_church = btype in church_kw or tags.get('amenity') == 'place_of_worship' and tags.get('religion', 'christian') == 'christian'
            bld.append((p, float(yr), h, btype, is_church, tags))
    log['buildings'] = len(bld)
    log['buildings_dated'] = sum(1 for b in bld if parse_year(b[5].get('start_date')))

    # Kremlin towers (OSM) give the real outline of the brick Kremlin wall
    kc = P.xy(55.7517, 37.6175)
    ktow = [b for b in bld if 'башня' in (b[5].get('name', '') or '').lower() and math.hypot(b[0].centroid.x - kc[0], b[0].centroid.y - kc[1]) < 520]
    kpath = None
    if len(ktow) >= 12:
        order = ['боровицк', 'водовзвод', 'благовещ', 'тайницк', 'первая безым', 'вторая безым', 'петровск',
                 'беклемиш', 'константино', 'набатн', 'царск', 'спасск', 'сенатск', 'никольск', 'угловая арсен',
                 'средняя арсен', 'троицк', 'комендант', 'оружейн']
        seq = []
        for key in order:
            for b in ktow:
                if key in (b[5].get('name', '') or '').lower():
                    seq.append((b[0].centroid.x, b[0].centroid.y))
                    break
        kpath = np.array(seq + seq[:1]) if len(seq) >= 15 else None
    log['kremlin_towers_osm'] = len(ktow)
    ktow_ids = set(id(b) for b in ktow)
    # palettes by era
    def wall_cols(yrs, hs, n):
        out_c = np.zeros((n, 3))
        eras = [
            (0, 1850, [('#efe6cf', 3), ('#e8c77f', 3), ('#dfa593', 1), ('#c9d8b4', 1), ('#f3eee2', 2)]),
            (1850, 1925, [('#e6c170', 3), ('#de9f8c', 2), ('#b9cf9c', 1), ('#efe7d6', 3), ('#b0533a', 2), ('#cf8463', 1)]),
            (1925, 1960, [('#cbb79a', 3), ('#d6c3a0', 2), ('#bfae94', 2), ('#e1d6c2', 1), ('#b77d5f', 1)]),
            (1960, 1995, [('#cfccc4', 4), ('#e4e1da', 3), ('#b9b6ae', 2), ('#d8c9b4', 1)]),
            (1995, 3000, [('#9fb0bc', 2), ('#d9d2c4', 3), ('#b5a493', 2), ('#7f95a6', 1), ('#e6e1d8', 2)]),
        ]
        for a, b, pal in eras:
            m = (yrs >= a) & (yrs < b)
            if m.any():
                out_c[m] = pick(pal, int(m.sum()))
        return out_c

    def roof_cols(yrs, n):
        out_c = np.zeros((n, 3))
        old = yrs < 1925
        out_c[old] = pick([('#4f7a4c', 3), ('#6e6f6c', 2), ('#9a4b34', 3), ('#7d8580', 1)], int(old.sum()))
        out_c[~old] = pick([('#5f605e', 4), ('#77746e', 3), ('#4e5a55', 1), ('#8a8680', 1)], int((~old).sum()))
        return out_c

    yrs = np.array([b[1] for b in bld])
    hs = np.array([b[2] for b in bld])
    wcol = wall_cols(yrs, hs, len(bld))
    rcol = roof_cols(yrs, len(bld))
    bm = MeshAcc(vattrs=('yin', 'yout', 'h', 'top'), fattrs=('col',))
    domes = []  # x, y, z, r, yin, colour
    dome_pal = [('#d6a93a', 4), ('#4f7d5a', 3), ('#3c5e8f', 1), ('#b8bcc0', 1), ('#2f3a3f', 1)]
    for i, (p, yr, h, btype, is_church, tags) in enumerate(bld):
        c = p.centroid
        z0 = float(zat(c.x, c.y)) - 0.5
        nm = tags.get('name', '') or ''
        bell = 'олокольн' in nm or btype == 'bell_tower' or tags.get('tower:type') == 'bell_tower'
        H = h
        if id(bld[i]) in ktow_ids:
            yk = yr if parse_year(tags.get('start_date')) else 1485.5 + RNG.uniform(0, 10)
            body = max(min(H * 0.6, 40.0), 14.0)
            r = extrude(p.simplify(0.4), z0, body)
            if r is None:
                continue
            V, T, top, kind = r
            bm.add(V, T, {'yin': yk, 'yout': NEVER, 'h': body, 'top': top}, {'col': hexrgb('#b5533f')})
            mrr = np.asarray(p.minimum_rotated_rectangle.exterior.coords)[:4]
            cs = np.c_[mrr, np.full(4, z0 + body)]
            apex = np.array([[c.x, c.y, z0 + max(H, body + 10)]])
            bm.add(np.r_[cs, apex], np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]),
                   {'yin': yk, 'yout': NEVER, 'h': max(H, body + 10), 'top': np.ones(5)}, {'col': hexrgb('#3f6b4f')})
            continue
        if is_church or bell:
            body = H * (0.78 if bell else 0.5)
            body = min(body, 70.0 if bell else 24.0)
            h = max(body, 6.0)
        r = extrude(p.simplify(0.4), z0, h)
        if r is None:
            continue
        V, T, top, kind = r
        fc = np.where(kind[:, None] > 0.5, rcol[i], wcol[i])
        if is_church or bell:
            fc = np.where(kind[:, None] > 0.5, hexrgb('#6f8f6a'), hexrgb('#f1ebdf'))
        bm.add(V, T, {'yin': yr, 'yout': NEVER, 'h': h, 'top': top}, {'col': fc})
        if (is_church or bell) and p.area > 30:
            rr = float(np.clip((H - h) / 3.9, 1.8, 11.0)) if H > h + 4 else float(np.clip(math.sqrt(p.area) * 0.2, 2.0, 9.0))
            if bell:
                rr = float(np.clip(math.sqrt(p.area) * 0.32, 2.0, 7.0))
            col = pick(dome_pal, 1)[0]
            domes.append((c.x, c.y, z0 + h, rr, yr, *col))
            if p.area > 300 and not bell:
                mrr = p.minimum_rotated_rectangle
                pts = np.asarray(mrr.exterior.coords)[:4]
                multi = 'Василия' in nm or 'Покрова' in nm
                for q in pts:
                    qq = c.x + (q[0] - c.x) * 0.5, c.y + (q[1] - c.y) * 0.5
                    cc = pick(dome_pal + [('#c0392b', 2), ('#2e86c1', 2)], 1)[0] if multi else col
                    domes.append((qq[0], qq[1], z0 + h, rr * (0.75 if multi else 0.55), yr, *cc))
    # ---- walls and towers from city.json
    wall_h = {'low': 6.0, 'mid': 9.0, 'high': 15.0}
    for w in city.get('walls', []):
        nm = w['name'].lower()
        path = LineString(kpath) if (kpath is not None and nm.startswith('kremlin')) else LineString(P.ll_list(w['path']))
        col = '#9b7a55' if ('timber' in nm or 'oak' in nm or 'earth' in nm) else '#ece6d6' if ('white' in nm) else '#b5533f' if 'brick' in nm else '#ddd3bd'
        if 'rampart' in nm:
            col = '#8f8a5c'
        h = wall_h.get(w.get('height', 'mid'), 9.0)
        thick = 4.0 if h < 10 else 6.0
        yout = float(w.get('removed', NEVER))
        L = path.length
        nseg = max(1, int(L // 18))
        for k in range(nseg):
            piece = shapely.ops.substring(path, L * k / nseg, min(L, L * (k + 1) / nseg + 1.5))
            for p in flat_polys(piece.buffer(thick / 2, cap_style='flat', join_style='mitre')):
                z0 = float(np.min(zat(*np.asarray(p.exterior.coords).T))) - 1
                r = extrude(p, z0, h + 1)
                if r:
                    V, T, top, kind = r
                    bm.add(V, T, {'yin': w['built'], 'yout': yout, 'h': h + 1, 'top': top}, {'col': hexrgb(col)})
        tm = w.get('towers_m', 0) or 0
        if kpath is not None and 'brick' in nm and nm.startswith('kremlin'):
            tm = 0
        if tm > 0:
            L = path.length
            n = max(3, int(L // tm))
            for k in range(n):
                q = path.interpolate(L * k / n)
                ts = thick * 2.9
                tp = Polygon([(q.x - ts / 2, q.y - ts / 2), (q.x + ts / 2, q.y - ts / 2), (q.x + ts / 2, q.y + ts / 2), (q.x - ts / 2, q.y + ts / 2)])
                th = h * (2.6 if 'brick' in nm else 1.6)
                z0 = float(zat(q.x, q.y)) - 1
                r = extrude(tp, z0, th)
                if r:
                    V, T, top, kind = r
                    bm.add(V, T, {'yin': w['built'], 'yout': yout, 'h': th, 'top': top}, {'col': hexrgb(col)})
                    # pyramid roof
                    apex = np.array([[q.x, q.y, z0 + th + ts * 1.6]])
                    cs = np.c_[np.asarray(tp.exterior.coords)[:4], np.full(4, z0 + th)]
                    VV = np.r_[cs, apex]
                    TT = np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]])
                    rc = '#4c6d55' if 'brick' in nm else '#7b5a3e'
                    bm.add(VV, TT, {'yin': w['built'], 'yout': yout, 'h': th, 'top': np.array([1, 1, 1, 1, 1.0])}, {'col': hexrgb(rc)})
    log['bld'] = bm.save(os.path.join(out, 'buildings.npz'))
    D = np.array(domes, np.float32).reshape(-1, 8)
    np.savez_compressed(os.path.join(out, 'domes.npz'), D=D)
    log['domes'] = len(D)

    # index of real buildings for house replacement
    bpolys = [b[0] for b in bld]
    BT = shapely.STRtree(bpolys)
    byin = yrs

    # ---- fires (one rebuild per house: the latest fire that covers it)
    fires = [(f['year'], Polygon(P.ll_list(f['poly'])).buffer(0)) for f in city.get('fires', [])]

    # ---- houses on lots along streets
    hx, hy, hrot, hw_, hd_, hh_, hyin, hyout, hvar = [], [], [], [], [], [], [], [], []
    occ = {}
    cellsz = 8.0

    def free(x, y):
        k = (int(x // cellsz), int(y // cellsz))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if (k[0] + dx, k[1] + dy) in occ:
                    return False
        return True

    def add_house(q, ang, yb):
        yin = max(yb, float(S.at(q.x, q.y))) + RNG.uniform(0, 12)
        hit = BT.query(q.buffer(4))
        if len(hit):
            yout = float(np.min(byin[hit]))
        else:
            hit = BT.query(q.buffer(18))
            yout = float(np.min(byin[hit])) if len(hit) else 1935.0 + RNG.uniform(0, 25)
        if yout <= yin + 3:
            return False
        occ[(int(q.x // cellsz), int(q.y // cellsz))] = 1
        wdt, dpt = RNG.uniform(9, 12.5), RNG.uniform(9, 12.5)
        hgt = RNG.uniform(6, 8.5)
        fire = None
        for fy, fp in fires:
            if yin < fy < yout and fp.contains(q):
                fire = fy
        segs = [(yin, yout)] if fire is None else [(yin, fire), (fire + RNG.uniform(1.5, 12), yout)]
        for a_, b_ in segs:
            if b_ - a_ < 1:
                continue
            stone = a_ >= 1780 or (a_ > 1600 and RNG.random() < 0.08)
            hx.append(q.x); hy.append(q.y); hrot.append(ang)
            hw_.append(wdt * (1.15 if stone else 1)); hd_.append(dpt); hh_.append(hgt * (1.5 if stone else 1))
            hyin.append(a_); hyout.append(b_); hvar.append(1 if stone else 0)
        return True

    KREM = Polygon(kpath) if kpath is not None else None
    order = RNG.permutation(len(street_lines))
    for si in order:
        seg, w, yb, hw = street_lines[si]
        if yb >= NEVER or yb > 1925:
            continue
        L = seg.length
        if L < 8:
            continue
        dens = float(S.at(seg.centroid.x, seg.centroid.y, 'dens'))
        pkeep = float(np.clip(0.35 + dens * 0.9, 0.4, 0.97))
        spacing = RNG.uniform(11, 15)
        for row in (0, 1):
            off = w / 2 + 5.5 + row * 13.0
            if row == 1:
                pkeep *= 0.55
            for side in (-1, 1):
                try:
                    par = seg.offset_curve(side * off)
                except Exception:  # noqa: BLE001
                    continue
                if par.is_empty or par.geom_type != 'LineString':
                    continue
                PL = par.length
                for t in np.arange(spacing / 2, PL, spacing):
                    if RNG.random() > pkeep:
                        continue
                    q = par.interpolate(t)
                    if abs(q.x) > BH or abs(q.y) > BH:
                        continue
                    if not free(q.x, q.y):
                        continue
                    if OPEN.contains(q):
                        continue
                    # not on another street
                    near = STREETS.query(q.buffer(6))
                    if any(street_lines[j][0].distance(q) < street_w[j] / 2 + 3 for j in near):
                        continue
                    q2 = par.interpolate(min(t + 1, PL))
                    ang = math.atan2(q2.y - q.y, q2.x - q.x)
                    add_house(q, ang, yb)
    # interior fill: settled ground far from any street (the Kremlin hill, back yards)
    sp = 15.0
    ax = np.arange(-BH, BH, sp)
    cx, cy = np.meshgrid(ax, ax)
    cx = (cx + RNG.uniform(-5, 5, cx.shape)).ravel()
    cy = (cy + RNG.uniform(-5, 5, cy.shape)).ravel()
    cb = S.at(cx, cy)
    cd = S.at(cx, cy, 'dens')
    m = (cb < 1900) & (RNG.random(len(cx)) < cd * 0.75)
    nfill = 0
    for x, y in zip(cx[m], cy[m]):
        if not free(x, y):
            continue
        q = Point(x, y)
        if OPEN.contains(q):
            continue
        near = STREETS.query(q.buffer(10))
        if any(street_lines[j][0].distance(q) < street_w[j] / 2 + 4 for j in near):
            continue
        j = STREETS.nearest(q)
        seg = street_lines[j][0]
        d = seg.project(q)
        p1, p2 = seg.interpolate(max(d - 1, 0)), seg.interpolate(min(d + 1, seg.length))
        ang = math.atan2(p2.y - p1.y, p2.x - p1.x) if seg.distance(q) < 80 else RNG.uniform(0, 3.14)
        if add_house(q, ang, float(S.at(x, y))):
            nfill += 1
    log['houses_fill'] = nfill
    hx, hy = np.array(hx), np.array(hy)
    n = len(hx)
    hvar = np.array(hvar)
    roofs = np.where(hvar[:, None] == 1,
                     pick([('#5b7553', 3), ('#9a4a35', 3), ('#76766f', 2)], n),
                     pick([('#8a5a3c', 3), ('#a0583b', 3), ('#6f5b4a', 2), ('#7e6e5c', 2)], n))
    walls = np.where(hvar[:, None] == 1,
                     pick([('#ece4d2', 3), ('#e2c68e', 3), ('#d8b0a0', 1)], n),
                     pick([('#8b6a4b', 3), ('#9c7b58', 2), ('#7a5e45', 2)], n))
    np.savez_compressed(os.path.join(out, 'houses.npz'), x=hx, y=hy, z=zat(hx, hy) if n else hx, rot=np.array(hrot),
                        sx=np.array(hw_), sy=np.array(hd_), sz=np.array(hh_), yin=np.array(hyin), yout=np.array(hyout),
                        var=hvar, roof=roofs, wall=walls)
    log['houses'] = n

    # ---- trees
    sp = cfg.get('tree_spacing_m', 11.0)
    ax = np.arange(-TH, TH, sp)
    txx, tyy = np.meshgrid(ax, ax)
    tx = (txx + RNG.uniform(-sp * 0.45, sp * 0.45, txx.shape)).ravel()
    ty = (tyy + RNG.uniform(-sp * 0.45, sp * 0.45, tyy.shape)).ravel()
    # forest field: smooth noise
    from scipy.ndimage import gaussian_filter as gf
    nf = gf(RNG.random((len(ax) // 8 + 2, len(ax) // 8 + 2)), 1.5)
    nf = (nf - nf.min()) / (nf.max() - nf.min())
    fi = np.clip((tyy.ravel() + TH) / (8 * sp), 0, nf.shape[0] - 1).astype(int)
    fj = np.clip((txx.ravel() + TH) / (8 * sp), 0, nf.shape[1] - 1).astype(int)
    forest = nf[fi, fj]
    prob = np.clip((forest - 0.35) * 2.2, 0.03, 0.95)
    keep = RNG.random(len(tx)) < prob
    tx, ty = tx[keep], ty[keep]
    ok = ~shapely.contains_xy(WATER.buffer(4), tx, ty)
    tx, ty = tx[ok], ty[ok]
    tby = S.at(tx, ty).astype(float)
    # parks / green areas (OSM) are replanted around 1830
    greens = []
    for el in osm.get('green', []):
        tg = el.get('tags', {})
        if tg.get('leisure') in ('pitch', 'golf_course'):
            continue
        greens += osm_polys(P, el)
    GREEN = unary_union([g.buffer(0) for g in greens if g.area > 200]) if greens else Polygon()
    in_green = shapely.contains_xy(GREEN, tx, ty) if not GREEN.is_empty else np.zeros(len(tx), bool)
    tyin = np.full(len(tx), -1e4)
    tyout = np.where(tby < NEVER, tby - RNG.uniform(0, 8, len(tx)), NEVER)
    # far from the core nothing is cleared before the 20th century districts
    # replanted parks: second instance
    rx, ry = tx[in_green], ty[in_green]
    ryin = np.maximum(tby[in_green] + 60, 1825) + RNG.uniform(0, 30, len(rx))
    keep2 = RNG.random(len(rx)) < 0.8
    rx, ry, ryin = rx[keep2], ry[keep2], ryin[keep2]
    # extra trees in green areas so parks read as parks
    gx2, gy2 = [], []
    for g in flat_polys(GREEN):
        if g.area < 2000:
            continue
        minx, miny, maxx, maxy = g.bounds
        k = int(g.area / 70)
        px = RNG.uniform(minx, maxx, k * 2)
        py = RNG.uniform(miny, maxy, k * 2)
        m = shapely.contains_xy(g, px, py)
        gx2 += list(px[m][:k]); gy2 += list(py[m][:k])
    gx2, gy2 = np.array(gx2), np.array(gy2)
    if len(gx2):
        m = (np.abs(gx2) < TH) & (np.abs(gy2) < TH)
        gx2, gy2 = gx2[m], gy2[m]
    g2yin = np.maximum(S.at(gx2, gy2).astype(float) + 60, 1830) + RNG.uniform(0, 40, len(gx2)) if len(gx2) else np.zeros(0)
    # courtyard and street trees of the 20th-century city: free ground between buildings and streets
    sp2 = 9.0
    a2 = np.arange(-BH, BH, sp2)
    qx, qy = np.meshgrid(a2, a2)
    qx = (qx + RNG.uniform(-3.5, 3.5, qx.shape)).ravel()
    qy = (qy + RNG.uniform(-3.5, 3.5, qy.shape)).ravel()
    m = RNG.random(len(qx)) < 0.33
    qx, qy = qx[m], qy[m]
    pts = shapely.points(qx, qy)
    bad = np.zeros(len(qx), bool)
    hitb = BT.query(shapely.buffer(pts, 3.0), predicate='intersects')[0]
    bad[hitb] = True
    hits = STREETS.query(shapely.buffer(pts, 6.0), predicate='intersects')[0]
    bad[hits] = True
    bad |= shapely.contains_xy(WATER.buffer(4), qx, qy)
    qx, qy = qx[~bad], qy[~bad]
    cyin = np.maximum(S.at(qx, qy).astype(float), 1890) + RNG.uniform(40, 90, len(qx))
    cyin = np.minimum(cyin, 2015)
    log['yard_trees'] = len(qx)
    rx, ry, ryin = np.r_[rx, qx], np.r_[ry, qy], np.r_[ryin, cyin]
    X_ = np.r_[tx, rx, gx2]
    Y_ = np.r_[ty, ry, gy2]
    YIN = np.r_[tyin, ryin, g2yin]
    YOUT = np.r_[tyout, np.full(len(rx) + len(gx2), NEVER)]
    m = YOUT > YIN + 2
    X_, Y_, YIN, YOUT = X_[m], Y_[m], YIN[m], YOUT[m]
    nt = len(X_)
    var = (RNG.random(nt) < 0.35).astype(np.int32)  # 1 = conifer
    sc = RNG.uniform(1.0, 1.6, nt)
    tcol = pick([('#3f6b2f', 3), ('#4d7a35', 3), ('#5d8a3c', 2), ('#35592a', 2), ('#6b8f45', 1)], nt)
    np.savez_compressed(os.path.join(out, 'trees.npz'), x=X_, y=Y_, z=zat(X_, Y_), yin=YIN, yout=YOUT, var=var, s=sc,
                        col=tcol, rot=RNG.uniform(0, 6.283, nt))
    log['trees'] = nt

    # ---- timeline (year <-> seconds) and camera
    segs = city['segments']
    yrs_k = np.array([s['from'] for s in segs] + [NOW])
    secs = np.array([s['seconds'] for s in segs])
    cum = np.r_[0, np.cumsum(secs)] / secs.sum()
    lin = (yrs_k - yrs_k[0]) / (NOW - yrs_k[0])
    mix = cfg.get('pacing_mix', 0.5)
    frac = mix * cum + (1 - mix) * lin
    meta = dict(config=cfg, log=log, timeline=dict(years=yrs_k.tolist(), frac=frac.tolist()),
                segments=[dict(year=s['from'], era=s['era'], title=s.get('title'), chapter=s.get('chapter'),
                               pop=s.get('population')) for s in segs],
                name=city['name'], intro=city.get('intro'))
    json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(log, indent=1))


if __name__ == '__main__':
    main()
