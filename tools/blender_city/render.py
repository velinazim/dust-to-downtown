"""Render the detailed city timelapse with Blender (bpy, Cycles) from the data of build.py.

  python3 tools/blender_city/render.py <scenedir> <outdir> [--frames 0,300,900 | --start J --step N]
          [--samples 16] [--res 100]

Every frame: set the year (one value shared by all node trees), move the camera, render <outdir>/f_00000.png.
"""
import argparse
import json
import math
import os
import time

import bpy
import numpy as np

YEAR_NODES = []  # (node) whose default value is the current year


# ---------------------------------------------------------------- timeline + camera
class Timeline:
    def __init__(self, meta):
        cfg = meta['config']
        self.fps = cfg['fps']
        self.total = cfg['seconds']
        self.hold0 = cfg.get('hold_start_s', 1.5)
        self.hold1 = cfg.get('hold_end_s', 5.0)
        self.years = np.array(meta['timeline']['years'])
        self.frac = np.array(meta['timeline']['frac'])
        self.cam = cfg.get('camera', {})

    def year(self, t):
        u = np.clip((t - self.hold0) / (self.total - self.hold0 - self.hold1), 0, 1)
        return float(np.interp(u, self.frac, self.years))

    def camera(self, t):
        c = self.cam
        keys = np.array(c.get('dist_keys', [[0, 1500], [15, 1900], [32, 2900], [48, 4000], [60, 4600]]), float)
        d = float(np.interp(t, keys[:, 0], keys[:, 1]))
        ek = np.array(c.get('el_keys', [[0, 40], [60, 34]]), float)
        el = math.radians(float(np.interp(t, ek[:, 0], ek[:, 1])))
        az = math.radians(c.get('az0', 200) + (c.get('az1', 280) - c.get('az0', 200)) * (t / self.total))
        tk = np.array(c.get('target_keys', [[0, 0, 0], [60, 0, -300]]), float)
        tx = float(np.interp(t, tk[:, 0], tk[:, 1]))
        ty = float(np.interp(t, tk[:, 0], tk[:, 2]))
        pos = (tx + d * math.cos(el) * math.sin(az), ty - d * math.cos(el) * math.cos(az), d * math.sin(el))
        return pos, (tx, ty, 0.0)


# ---------------------------------------------------------------- helpers
def hexc(h, a=1.0):
    h = h.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    # sRGB -> linear
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), a)


def mesh_from(name, V, T):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    nl = len(T)
    me.loops.add(nl * 3)
    me.loops.foreach_set('vertex_index', np.asarray(T, np.int32).ravel())
    me.polygons.add(nl)
    me.polygons.foreach_set('loop_start', np.arange(0, nl * 3, 3, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(nl, 3, np.int32))
    me.update(calc_edges=True)
    me.validate(verbose=False)
    return me


def points_mesh(name, x, y, z):
    me = bpy.data.meshes.new(name)
    n = len(x)
    me.vertices.add(n)
    me.vertices.foreach_set('co', np.c_[x, y, z].astype(np.float32).ravel())
    me.update()
    return me


def add_attr(me, name, vals, domain='POINT'):
    vals = np.asarray(vals, np.float32)
    if vals.ndim == 2:
        vals = np.where(vals <= 0.04045, vals / 12.92, ((vals + 0.055) / 1.055) ** 2.4)  # sRGB -> linear
        a = me.attributes.new(name, 'FLOAT_VECTOR', domain)
        a.data.foreach_set('vector', vals[:, :3].ravel())
    else:
        a = me.attributes.new(name, 'FLOAT', domain)
        a.data.foreach_set('value', vals.ravel())


def obj(name, me, mats=()):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    for m in mats:
        o.data.materials.append(m)
    return o


def mat_basic(name, nodes_fn):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Roughness'].default_value = 0.85
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    nodes_fn(nt, bsdf)
    return m


def attr_node(nt, name, kind='GEOMETRY'):
    a = nt.nodes.new('ShaderNodeAttribute')
    a.attribute_name = name
    a.attribute_type = kind
    return a


def year_value(nt):
    v = nt.nodes.new('ShaderNodeValue')
    v.label = 'YEAR'
    YEAR_NODES.append(v)
    return v


def math_node(nt, op, a=None, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def mix_col(nt, fac, c1, c2):
    n = nt.nodes.new('ShaderNodeMix')
    n.data_type = 'RGBA'
    for sock, v in ((n.inputs[0], fac), (n.inputs[6], c1), (n.inputs[7], c2)):
        if isinstance(v, (tuple, list)):
            sock.default_value = v
        elif isinstance(v, (int, float)):
            sock.default_value = v
        else:
            nt.links.new(v, sock)
    return n.outputs[2]


# ---------------------------------------------------------------- geometry nodes
def gn_tree(name):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = ng.nodes.new('NodeGroupInput')
    go = ng.nodes.new('NodeGroupOutput')
    yv = ng.nodes.new('ShaderNodeValue')
    yv.label = 'YEAR'
    YEAR_NODES.append(yv)
    return ng, gi, go, yv.outputs[0]


def gmath(ng, op, a, b=None):
    n = ng.nodes.new('ShaderNodeMath')
    n.operation = op
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            ng.links.new(x, n.inputs[i])
    return n.outputs[0]


def named(ng, name, dtype='FLOAT'):
    n = ng.nodes.new('GeometryNodeInputNamedAttribute')
    n.data_type = dtype
    n.inputs['Name'].default_value = name
    return n.outputs['Attribute']


def alive(ng, Y, rise):
    """selection Y in [yin, yout) and growth 0..1"""
    yin, yout = named(ng, 'yin'), named(ng, 'yout')
    a = gmath(ng, 'GREATER_THAN', Y, yin)
    b = gmath(ng, 'LESS_THAN', Y, yout)
    sel = gmath(ng, 'MULTIPLY', a, b)
    g = gmath(ng, 'DIVIDE', gmath(ng, 'SUBTRACT', Y, yin), rise)
    g = gmath(ng, 'MINIMUM', gmath(ng, 'MAXIMUM', g, 0.0), 1.0)
    return sel, g


def gn_mesh_grow(o, rise):
    """faces with yin <= Y < yout stay; roof vertices rise from the ground over `rise` years."""
    ng, gi, go, Y = gn_tree('grow_' + o.name)
    sel, g = alive(ng, Y, rise)
    dele = ng.nodes.new('GeometryNodeDeleteGeometry')
    dele.domain = 'POINT'
    notsel = gmath(ng, 'SUBTRACT', 1.0, sel)
    ng.links.new(gi.outputs[0], dele.inputs['Geometry'])
    ng.links.new(notsel, dele.inputs['Selection'])
    sp = ng.nodes.new('GeometryNodeSetPosition')
    ng.links.new(dele.outputs[0], sp.inputs['Geometry'])
    # offset z = -top * h * (1 - g)
    dz = gmath(ng, 'MULTIPLY', gmath(ng, 'MULTIPLY', named(ng, 'top'), named(ng, 'h')), gmath(ng, 'SUBTRACT', g, 1.0))
    comb = ng.nodes.new('ShaderNodeCombineXYZ')
    ng.links.new(dz, comb.inputs['Z'])
    ng.links.new(comb.outputs[0], sp.inputs['Offset'])
    ng.links.new(sp.outputs[0], go.inputs[0])
    mod = o.modifiers.new('grow', 'NODES')
    mod.node_group = ng


def gn_mesh_appear(o):
    ng, gi, go, Y = gn_tree('appear_' + o.name)
    yin = named(ng, 'yin')
    dele = ng.nodes.new('GeometryNodeDeleteGeometry')
    dele.domain = 'FACE'
    ng.links.new(gi.outputs[0], dele.inputs['Geometry'])
    ng.links.new(gmath(ng, 'GREATER_THAN', yin, Y), dele.inputs['Selection'])
    ng.links.new(dele.outputs[0], go.inputs[0])
    o.modifiers.new('appear', 'NODES').node_group = ng


def gn_instances(o, coll, rise, scale_mode, colour_attrs):
    """instance the children of `coll` (picked by 'var') on the points of o."""
    ng, gi, go, Y = gn_tree('inst_' + o.name)
    sel, g = alive(ng, Y, rise)
    ci = ng.nodes.new('GeometryNodeCollectionInfo')
    ci.inputs['Collection'].default_value = coll
    ci.inputs['Separate Children'].default_value = True
    ci.inputs['Reset Children'].default_value = True
    iop = ng.nodes.new('GeometryNodeInstanceOnPoints')
    ng.links.new(gi.outputs[0], iop.inputs['Points'])
    ng.links.new(sel, iop.inputs['Selection'])
    ng.links.new(ci.outputs[0], iop.inputs['Instance'])
    iop.inputs['Pick Instance'].default_value = True
    vi = ng.nodes.new('ShaderNodeMath'); vi.operation = 'ROUND'
    ng.links.new(named(ng, 'var'), vi.inputs[0])
    ng.links.new(vi.outputs[0], iop.inputs['Instance Index'])
    rot = ng.nodes.new('ShaderNodeCombineXYZ')
    ng.links.new(named(ng, 'rot'), rot.inputs['Z'])
    ng.links.new(rot.outputs[0], iop.inputs['Rotation'])
    sc = ng.nodes.new('ShaderNodeCombineXYZ')
    if scale_mode == 'xyz':
        ng.links.new(named(ng, 'sx'), sc.inputs['X'])
        ng.links.new(named(ng, 'sy'), sc.inputs['Y'])
        ng.links.new(gmath(ng, 'MULTIPLY', named(ng, 'sz'), g), sc.inputs['Z'])
    else:
        s = gmath(ng, 'MULTIPLY', named(ng, 's'), gmath(ng, 'ADD', gmath(ng, 'MULTIPLY', g, 0.8), 0.2))
        for k in 'XYZ':
            ng.links.new(s, sc.inputs[k])
    ng.links.new(sc.outputs[0], iop.inputs['Scale'])
    last = iop.outputs[0]
    for a in colour_attrs:
        st = ng.nodes.new('GeometryNodeStoreNamedAttribute')
        st.data_type = 'FLOAT_VECTOR'
        st.domain = 'INSTANCE'
        st.inputs['Name'].default_value = a
        ng.links.new(last, st.inputs['Geometry'])
        # the point attribute is carried to the instance by Instance on Points
        ng.links.new(named(ng, a, 'FLOAT_VECTOR'), st.inputs['Value'])
        last = st.outputs[0]
    ng.links.new(last, go.inputs[0])
    o.modifiers.new('inst', 'NODES').node_group = ng


# ---------------------------------------------------------------- prototypes
def proto_collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    c.hide_render = True
    c.hide_viewport = True
    return c


def proto_obj(coll, name, V, F, mats, fmat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set('material_index', np.array(fmat, np.int32))
    me.update()
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    return o


def house_protos(mwall, mroof):
    c = proto_collection('HOUSES')
    # unit footprint 1x1, wall height 1, gable roof rising 0.45 above (scaled by sz)
    def gable(hip=False):
        V = [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0), (-.5, -.5, 1), (.5, -.5, 1), (.5, .5, 1), (-.5, .5, 1)]
        F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        fm = [0, 0, 0, 0]
        o = 0.08  # eaves overhang
        if not hip:
            V += [(-.5 - o, -.5 - o, .95), (.5 + o, -.5 - o, .95), (.5 + o, .5 + o, .95), (-.5 - o, .5 + o, .95), (-.5 - o, 0, 1.55), (.5 + o, 0, 1.55)]
            F += [(8, 9, 13, 12), (10, 11, 12, 13), (8, 12, 11), (9, 10, 13)]
            fm += [1, 1, 0, 0]
        else:
            V += [(-.5 - o, -.5 - o, .95), (.5 + o, -.5 - o, .95), (.5 + o, .5 + o, .95), (-.5 - o, .5 + o, .95), (-.18, 0, 1.4), (.18, 0, 1.4)]
            F += [(8, 9, 13, 12), (10, 11, 12, 13), (8, 12, 11), (9, 10, 13)]
            fm += [1, 1, 1, 1]
        return V, F, fm
    V, F, fm = gable(False)
    proto_obj(c, 'h_wood', V, F, [mwall, mroof], fm)
    V, F, fm = gable(True)
    proto_obj(c, 'h_stone', V, F, [mwall, mroof], fm)
    return c


def tree_protos(mtree, mtrunk):
    c = proto_collection('TREES')
    # deciduous: low-poly blob crown on a trunk (radius ~3.2 m, height ~9 m)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=3.4, location=(0, 0, 6.3))
    crown = bpy.context.active_object
    crown.scale = (1, 1, 0.85)
    bpy.ops.object.transform_apply(scale=True)
    bm_v = [tuple(v.co) for v in crown.data.vertices]
    bm_f = [tuple(p.vertices) for p in crown.data.polygons]
    bpy.data.objects.remove(crown)
    # jitter crown verts for a lumpy look
    rng = np.random.default_rng(3)
    bm_v = [(x * rng.uniform(.88, 1.1), y * rng.uniform(.88, 1.1), z + rng.uniform(-.25, .25)) for x, y, z in bm_v]
    n0 = len(bm_v)
    trunk_v = [(-.3, -.3, 0), (.3, -.3, 0), (.3, .3, 0), (-.3, .3, 0), (-.3, -.3, 3.6), (.3, -.3, 3.6), (.3, .3, 3.6), (-.3, .3, 3.6)]
    trunk_f = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    V = bm_v + trunk_v
    F = bm_f + [tuple(i + n0 for i in f) for f in trunk_f]
    proto_obj(c, 't_round', V, F, [mtree, mtrunk], [0] * len(bm_f) + [1] * 4)
    # conifer: two stacked cones
    V, F = [], []
    def cone(z0, r, h, k=9):
        b = len(V)
        for i in range(k):
            a = 2 * math.pi * i / k
            V.append((r * math.cos(a), r * math.sin(a), z0))
        V.append((0, 0, z0 + h))
        for i in range(k):
            F.append((b + i, b + (i + 1) % k, b + k))
        F.append(tuple(b + i for i in range(k))[::-1])
    cone(1.6, 2.9, 6.0)
    cone(5.0, 2.1, 5.5)
    nf = len(F)
    b = len(V)
    V += [(-.25, -.25, 0), (.25, -.25, 0), (.25, .25, 0), (-.25, .25, 0), (-.25, -.25, 1.8), (.25, -.25, 1.8), (.25, .25, 1.8), (-.25, .25, 1.8)]
    F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]
    proto_obj(c, 't_conifer', V, F, [mtree, mtrunk], [0] * nf + [1] * 4)
    return c


def dome_protos(mdome, mdrum):
    c = proto_collection('DOMES')
    # onion dome of radius 1 on a drum: profile revolved
    prof = [(0.62, 0.0), (0.62, 1.3), (0.8, 1.45), (1.0, 1.85), (0.98, 2.2), (0.8, 2.55), (0.45, 2.9), (0.15, 3.25), (0.04, 3.6), (0.0, 3.9)]
    k = 14
    V, F, fm = [], [], []
    for (r, z) in prof:
        for i in range(k):
            a = 2 * math.pi * i / k
            V.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(k):
            a, b = j * k + i, j * k + (i + 1) % k
            F.append((a, b, b + k, a + k))
            fm.append(1 if j == 0 else 0)
    proto_obj(c, 'dome', V, F, [mdome, mdrum], fm)
    return c


# ---------------------------------------------------------------- scene
def build(sd, meta):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    cfg = meta['config']

    # ---- materials
    def m_ground(nt, b):
        Y = year_value(nt)
        by = attr_node(nt, 'by')
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 0.004
        nz.inputs['Detail'].default_value = 3
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.35
        ramp.color_ramp.elements[0].color = hexc('#6f9445')
        ramp.color_ramp.elements[1].position = 0.7
        ramp.color_ramp.elements[1].color = hexc('#93a957')
        nt.links.new(nz.outputs['Fac'], ramp.inputs[0])
        # fine field / meadow variation
        nz2 = nt.nodes.new('ShaderNodeTexNoise')
        nz2.inputs['Scale'].default_value = 0.03
        nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
        grass = mix_col(nt, math_node(nt, 'MULTIPLY', nz2.outputs['Fac'], 0.35), ramp.outputs[0], hexc('#b3b46a'))
        # settled ground: (Y - by)/15 clamp -> earthy yard colour; later urban grey
        f = math_node(nt, 'DIVIDE', math_node(nt, 'SUBTRACT', Y.outputs[0], by.outputs['Fac']), 15.0, clamp=True)
        urb = math_node(nt, 'DIVIDE', math_node(nt, 'SUBTRACT', Y.outputs[0], 1880.0), 80.0, clamp=True)
        yard = mix_col(nt, urb, hexc('#b7a57a'), hexc('#a8a397'))
        col = mix_col(nt, math_node(nt, "MULTIPLY", f, 0.45), grass, yard)
        nt.links.new(col, b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.95
    mground = mat_basic('ground', m_ground)

    def m_water(nt, b):
        b.inputs['Base Color'].default_value = hexc('#3e8fb4')
        b.inputs['Roughness'].default_value = 0.12
        b.inputs['Specular IOR Level'].default_value = 0.35
    mwater = mat_basic('water', m_water)

    def m_street(nt, b):
        Y = year_value(nt)
        f = math_node(nt, 'DIVIDE', math_node(nt, 'SUBTRACT', Y.outputs[0], 1860.0), 70.0, clamp=True)
        nt.links.new(mix_col(nt, f, hexc('#c2aa7f'), hexc('#8e8c86')), b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = 0.9
    mstreet = mat_basic('street', m_street)

    def m_attr(name, kind, rough=0.8):
        def fn(nt, b):
            a = attr_node(nt, name, kind)
            nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
            b.inputs['Roughness'].default_value = rough
        return fn
    mbld = mat_basic('bld', m_attr('col', 'GEOMETRY'))
    mhwall = mat_basic('hwall', m_attr('wall', 'INSTANCER'))
    mhroof = mat_basic('hroof', m_attr('roof', 'INSTANCER'))
    mtree = mat_basic('tree', m_attr('col', 'INSTANCER', 0.9))
    mtrunk = mat_basic('trunk', lambda nt, b: b.inputs['Base Color'].__setattr__('default_value', hexc('#5a4632')))
    mdome = mat_basic('dome', m_attr('col', 'INSTANCER', 0.35))
    mdrum = mat_basic('drum', lambda nt, b: b.inputs['Base Color'].__setattr__('default_value', hexc('#ece6d8')))

    # ---- terrain
    t = np.load(os.path.join(sd, 'terrain.npz'))
    gx, z, by = t['x'], t['z'], t['by']
    n = len(gx)
    xx, yy = np.meshgrid(gx, gx)
    V = np.c_[xx.ravel(), yy.ravel(), z.ravel()]
    i = np.arange(n - 1)
    a = (i[:, None] * n + i[None, :]).ravel()
    T = np.r_[np.c_[a, a + 1, a + n + 1], np.c_[a, a + n + 1, a + n]]
    me = mesh_from('terrain', V, T)
    add_attr(me, 'by', by.ravel())
    me.shade_smooth() if hasattr(me, 'shade_smooth') else None
    obj('terrain', me, [mground])
    # far ground plane
    half = float(gx[-1])
    big = mesh_from('far', np.array([[-6 * half, -6 * half, -1.0], [6 * half, -6 * half, -1.0], [6 * half, 6 * half, -1.0], [-6 * half, 6 * half, -1.0]]), np.array([[0, 1, 2], [0, 2, 3]]))
    add_attr(big, 'by', np.full(4, 9999.0))
    obj('far', big, [mground])

    w = np.load(os.path.join(sd, 'water.npz'))
    if len(w['T']):
        obj('water', mesh_from('water', w['V'] + [0, 0, 0.6], w['T']), [mwater])

    s = np.load(os.path.join(sd, 'streets.npz'))
    if len(s['T']):
        me = mesh_from('streets', s['V'], s['T'])
        add_attr(me, 'yin', s['f_yin'], 'FACE')
        o = obj('streets', me, [mstreet])
        gn_mesh_appear(o)

    b = np.load(os.path.join(sd, 'buildings.npz'))
    if len(b['T']):
        me = mesh_from('buildings', b['V'], b['T'])
        for k in ('yin', 'yout', 'h', 'top'):
            add_attr(me, k, b['v_' + k])
        add_attr(me, 'col', b['f_col'], 'FACE')
        o = obj('buildings', me, [mbld])
        gn_mesh_grow(o, cfg.get('rise_years', 5.0))

    hc = house_protos(mhwall, mhroof)
    h = np.load(os.path.join(sd, 'houses.npz'))
    if len(h['x']):
        me = points_mesh('houses', h['x'], h['y'], h['z'] - 0.3)
        for k in ('rot', 'sx', 'sy', 'sz', 'yin', 'yout', 'var'):
            add_attr(me, k, h[k])
        add_attr(me, 'roof', h['roof']); add_attr(me, 'wall', h['wall'])
        o = obj('houses', me)
        gn_instances(o, hc, cfg.get('house_rise_years', 3.0), 'xyz', ['roof', 'wall'])

    tc = tree_protos(mtree, mtrunk)
    tr = np.load(os.path.join(sd, 'trees.npz'))
    me = points_mesh('trees', tr['x'], tr['y'], tr['z'] - 0.2)
    for k in ('rot', 's', 'yin', 'yout', 'var'):
        add_attr(me, k, tr[k])
    add_attr(me, 'col', tr['col'])
    o = obj('trees', me)
    gn_instances(o, tc, 12.0, 's', ['col'])

    dc = dome_protos(mdome, mdrum)
    D = np.load(os.path.join(sd, 'domes.npz'))['D']
    if len(D):
        me = points_mesh('domes', D[:, 0], D[:, 1], D[:, 2])
        add_attr(me, 's', D[:, 3]); add_attr(me, 'yin', D[:, 4] + 4); add_attr(me, 'yout', np.full(len(D), 9999.0))
        add_attr(me, 'rot', np.zeros(len(D))); add_attr(me, 'var', np.zeros(len(D)))
        add_attr(me, 'col', D[:, 5:8])
        o = obj('domes', me)
        gn_instances(o, dc, 3.0, 's', ['col'])

    # ---- light, world, camera
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = cfg.get('sun', 4.2)
    sun.angle = math.radians(3)
    sun.color = (1.0, 0.96, 0.9)
    so = bpy.data.objects.new('sun', sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(52), 0, math.radians(cfg.get('sun_az', 215)))
    world = bpy.data.worlds.new('w')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = hexc('#b9d3e6')
    bg.inputs['Strength'].default_value = cfg.get('sky', 1.1)
    cam = bpy.data.cameras.new('cam')
    cam.lens_unit = 'FOV'
    cam.angle = math.radians(cfg.get('fov', 34))
    cam.clip_start = 5
    cam.clip_end = 60000
    co = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(co)
    sc.camera = co
    # mist via world volume is too slow; a soft horizon comes from the far ground + sky
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:  # noqa: BLE001
        pass
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 1
    sc.cycles.transparent_max_bounces = 2
    sc.cycles.use_adaptive_sampling = True
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_depth = '8'
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = cfg.get('look', 'AgX - Punchy')
    except Exception:  # noqa: BLE001
        pass
    sc.view_settings.exposure = cfg.get('exposure', 0.15)
    return co


def look_at(o, pos, tgt):
    from mathutils import Vector
    o.location = pos
    d = Vector(tgt) - Vector(pos)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('scene')
    ap.add_argument('out')
    ap.add_argument('--frames', default='')
    ap.add_argument('--start', type=int, default=0)
    ap.add_argument('--step', type=int, default=1)
    ap.add_argument('--samples', type=int, default=16)
    ap.add_argument('--res', type=int, default=100)
    ap.add_argument('--threads', type=int, default=0)
    a = ap.parse_args()
    meta = json.load(open(os.path.join(a.scene, 'meta.json')))
    tl = Timeline(meta)
    t0 = time.time()
    co = build(a.scene, meta)
    sc = bpy.context.scene
    sc.cycles.samples = a.samples
    sc.render.resolution_percentage = a.res
    if a.threads:
        sc.render.threads_mode = 'FIXED'
        sc.render.threads = a.threads
    print(f'scene built {time.time() - t0:.1f}s', flush=True)
    os.makedirs(a.out, exist_ok=True)
    nfr = int(tl.total * tl.fps)
    frames = [int(x) for x in a.frames.split(',')] if a.frames else list(range(a.start, nfr, a.step))
    for f in frames:
        p = os.path.join(a.out, f'f_{f:05d}.png')
        if os.path.exists(p):
            continue
        t = f / tl.fps
        Y = tl.year(t)
        for nd in YEAR_NODES:
            nd.outputs[0].default_value = Y
        pos, tgt = tl.camera(t)
        look_at(co, pos, tgt)
        s = time.time()
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print(f'frame {f} year {Y:.1f} {time.time() - s:.1f}s', flush=True)


if __name__ == '__main__':
    main()
