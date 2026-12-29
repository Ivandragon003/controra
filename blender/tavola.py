"""La tavola di Controra: una scena, tre luci (pranzo, controra, sera).
Uso: blender -b -P tavola.py -- --state controra --cam wide --out out.png --res 1920x1080 --spp 96
1 unita' = 10 cm."""
import bpy, bmesh, math, random, sys, argparse
import numpy as np
from mathutils import Vector, Matrix, Euler

ap = argparse.ArgumentParser()
ap.add_argument('--state', default='controra')
ap.add_argument('--cam', default='wide')
ap.add_argument('--out', default='//out.png')
ap.add_argument('--res', default='960x540')
ap.add_argument('--spp', type=int, default=32)
ap.add_argument('--jobs', default='')   # "state|cam|WxH|file;..." per piu' immagini nello stesso processo
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])

random.seed(7); rng = np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
COL = S.collection

# ---------------------------------------------------------------- materiali
def mat(name, color=(.8, .8, .8), rough=.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    for k, v in kw.items():
        b.inputs[k.replace('_', ' ')].default_value = v
    return m, m.node_tree, b

def noise(nt, scale, detail=6, rough=.55, coord='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    nt.links.new(tc.outputs[coord], n.inputs['Vector']); return n

def bump(nt, b, src, strength=.3, dist=.02):
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength
    bp.inputs['Distance'].default_value = dist
    nt.links.new(src, bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal']); return bp

def ramp(nt, src, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1)
    nt.links.new(src, r.inputs['Fac']); return r

def image(name, arr):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, float_buffer=False)
    out = np.ones((h, w, 4), np.float32); out[..., :3] = arr
    im.pixels.foreach_set(out[::-1].ravel()); im.update(); im.pack(); return im

# riggiole smaltate: ogni mattonella ha il suo blu, fuga chiara, smalto ondulato
def riggiole():
    n, px = 12, 170
    N = n * px
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    ix, iy = (x // px).astype(int), (y // px).astype(int)
    fx, fy = (x % px) / px - .5, (y % px) / px - .5
    base = np.array([.012, .055, .30], np.float32)
    v = rng.normal(0, 1, (n, n))
    col = base[None, None] * (1 + .34 * v[iy, ix])[..., None]
    col[..., 1] *= (1 + .22 * rng.normal(0, 1, (n, n)))[iy, ix]
    d = np.maximum(np.abs(fx), np.abs(fy))
    edge = np.clip((d - .455) / .025, 0, 1)                       # lo smalto si assottiglia al bordo
    col = col * (1 - .1 * edge[..., None]) + np.array([.03, .10, .30]) * edge[..., None] * .5
    grout = np.clip((d - .489) / .004, 0, 1)[..., None]
    col = col * (1 - grout) + np.array([.34, .37, .40]) * grout
    hgt = 1 - np.clip((d - .44) / .06, 0, 1) ** 2
    tilt = rng.normal(0, 1, (2, n, n))
    hgt = hgt + .10 * (tilt[0][iy, ix] * fx + tilt[1][iy, ix] * fy)
    lin = np.clip(col, 0, 1)
    srgb = np.where(lin <= .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055)
    return image('riggiole', srgb), image('riggiole_h', np.repeat(np.clip(hgt * .8, 0, 1)[..., None], 3, 2)), grout

img_c, img_h, _ = riggiole(); img_h.colorspace_settings.name = 'Non-Color'
M_tile, nt, b = mat('Riggiole', rough=.16, Coat_Weight=.5, Coat_Roughness=.06)
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Scale'].default_value = (1 / 15.6, 1 / 15.6, 1)       # 12 mattonelle da 13 cm
nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
t1 = nt.nodes.new('ShaderNodeTexImage'); t1.image = img_c; t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = img_h
for t in (t1, t2): nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
nt.links.new(t1.outputs['Color'], b.inputs['Base Color'])
nz = noise(nt, 1.6, 3); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'
mx.inputs[1].default_value = .22; nt.links.new(nz.outputs['Fac'], mx.inputs[0]); nt.links.new(t2.outputs['Color'], mx.inputs[2])
bump(nt, b, mx.outputs[0], .55, .05)

M_plate, nt, b = mat('Ceramica', (.86, .85, .81), .13, Coat_Weight=.4)
n = noise(nt, 3, 3); bump(nt, b, n.outputs['Fac'], .06, .03)
M_rim, nt, b = mat('Filetto', (.015, .07, .34), .15, Coat_Weight=.4)

M_pasta, nt, b = mat('Spaghetti', rough=.38, Subsurface_Weight=.25, Coat_Weight=.30, Coat_Roughness=.2)
b.inputs['Subsurface Radius'].default_value = (.05, .025, .01)
n = noise(nt, 4.2, 8, .68); r = ramp(nt, n.outputs['Fac'], [(.34, (.88, .56, .20)), (.48, (.80, .27, .05)), (.62, (.50, .045, .010))])
nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
M_sugo, nt, b = mat('Sugo', (.52, .03, .008), .22, Subsurface_Weight=.3, Coat_Weight=.6)
b.inputs['Subsurface Radius'].default_value = (.08, .02, .01)
n = noise(nt, 9, 6); bump(nt, b, n.outputs['Fac'], .7, .06)
M_pom, nt, b = mat('Pomodoro', (.62, .022, .010), .16, Subsurface_Weight=.25, Coat_Weight=.5, Coat_Roughness=.04)
b.inputs['Subsurface Radius'].default_value = (.1, .02, .01)
n = noise(nt, 1.4, 3); r = ramp(nt, n.outputs['Fac'], [(.35, (.50, .012, .006)), (.7, (.80, .075, .012))]); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
M_picc, *_ = mat('Picciolo', (.06, .16, .02), .55)
M_basil, nt, b = mat('Basilico', (.045, .20, .015), .38, Subsurface_Weight=.2, Coat_Weight=.25)
b.inputs['Subsurface Radius'].default_value = (.03, .06, .01)
n = noise(nt, 7, 4); r = ramp(nt, n.outputs['Fac'], [(.3, (.03, .13, .01)), (.7, (.09, .30, .025))]); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])

M_lem, nt, b = mat('Limone', (.88, .60, .02), .33, Subsurface_Weight=.2, Coat_Weight=.25, Coat_Roughness=.2)
b.inputs['Subsurface Radius'].default_value = (.12, .08, .01)
v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 46
tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], v.inputs['Vector']); bump(nt, b, v.outputs['Distance'], .22, .012)
n = noise(nt, 1.2, 4); r = ramp(nt, n.outputs['Fac'], [(.3, (.80, .52, .015)), (.7, (.92, .68, .04))]); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])

def spicchi():
    N = 700; y, x = (np.mgrid[0:N, 0:N] / N - .5) * 2.0
    r = np.hypot(x, y); th = np.arctan2(y, x); k = 9
    s = np.abs(((th * k / (2 * np.pi)) % 1) - .5) * 2             # 1 = membrana
    memb = np.clip((s * 1.0 - (1 - .085 / np.maximum(r, .12))) / .05, 0, 1)
    ang = rng.normal(0, 1, 2600); strand = np.interp((th + np.pi) / (2 * np.pi) * 2600, np.arange(2600), ang)
    pulp = np.array([.90, .70, .10]) + .05 * strand[..., None] * np.array([1, 1.1, 1.6])
    white = np.array([.95, .90, .66]); peel = np.array([.93, .72, .05])
    w = np.maximum(memb, np.maximum(np.clip((r - .82) / .03, 0, 1), np.clip((.09 - r) / .03, 0, 1)))[..., None]
    c = pulp * (1 - w) + white * w; p = np.clip((r - .945) / .02, 0, 1)[..., None]
    return image('spicchi', np.clip(c * (1 - p) + peel * p, 0, 1))
M_cut, nt, b = mat('Spicchi', rough=.16, Subsurface_Weight=.25, Coat_Weight=.7, Coat_Roughness=.05)
b.inputs['Subsurface Radius'].default_value = (.15, .1, .02)
tc = nt.nodes.new('ShaderNodeTexCoord'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = spicchi()
nt.links.new(tc.outputs['UV'], t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color']); bump(nt, b, t.outputs['Color'], .35, .03)

M_tar, nt, b = mat('Tarallo', rough=.5, Subsurface_Weight=.12)
b.inputs['Subsurface Radius'].default_value = (.06, .03, .01)
n = noise(nt, 5, 8, .65); r = ramp(nt, n.outputs['Fac'], [(.28, (.30, .10, .022)), (.5, (.58, .28, .075)), (.72, (.76, .48, .18))]); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
n2 = noise(nt, 22, 6, .7); bump(nt, b, n2.outputs['Fac'], .95, .06)
M_pepe, *_ = mat('Pepe', (.02, .014, .01), .6)
M_mand, nt, b = mat('Mandorla', (.36, .15, .05), .5)
M_glass, nt, b = mat('Vetro', (1, 1, 1), 0.0, Transmission_Weight=1.0, IOR=1.46)
M_vino, nt, b = mat('Vino', (.42, .006, .022), 0.0, Transmission_Weight=1.0, IOR=1.34)
M_metal, nt, b = mat('Posate', (.78, .76, .72), .2, Metallic=1.0)
n = noise(nt, 14, 4); bump(nt, b, n.outputs['Fac'], .04, .01)
M_cera, nt, b = mat('Cera', (.9, .84, .7), .45, Subsurface_Weight=.6)
b.inputs['Subsurface Radius'].default_value = (.4, .2, .1)
M_flame, nt, b = mat('Fiamma', (0, 0, 0), 1); b.inputs['Emission Color'].default_value = (1, .42, .10, 1); b.inputs['Emission Strength'].default_value = 0
FLAME = b
M_cloth, nt, b = mat('Lino', rough=.85, Sheen_Weight=.3)
tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'], w.inputs[0])
r = ramp(nt, w.outputs['X'], [(0, (.80, .79, .74)), (.075, (.60, .02, .012)), (.105, (.80, .79, .74)), (.125, (.60, .02, .012)), (.14, (.80, .79, .74))]); r.color_ramp.interpolation = 'CONSTANT'
nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
wv = nt.nodes.new('ShaderNodeTexChecker'); wv.inputs['Scale'].default_value = 420; nt.links.new(tc.outputs['UV'], wv.inputs['Vector']); bump(nt, b, wv.outputs['Fac'], .18, .01)

# ---------------------------------------------------------------- geometria
def obj(name, me, m, loc=(0, 0, 0), rot=(0, 0, 0), sc=1, smooth=True):
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    if m and not me.materials: me.materials.append(m)
    o.location = loc; o.rotation_euler = rot; o.scale = (sc,) * 3 if isinstance(sc, (int, float)) else sc
    return o

def lathe(name, prof, m, seg=96, loc=(0, 0, 0), sub=1, close=False):
    vs = []; fs = []; n = len(prof)
    for i in range(seg):
        t = 2 * math.pi * i / seg
        vs += [(r * math.cos(t), r * math.sin(t), z) for r, z in prof]
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n if close else n - 1):
            k2 = (k + 1) % n; fs.append((i * n + k, j * n + k, j * n + k2, i * n + k2))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = obj(name, me, m, loc)
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return o

def plate(R, loc, depth=.16):
    prof = [(0, .05), (R * .55, .05), (R * .66, .08), (R * .74, depth), (R * .98, depth + .09), (R, depth + .10), (R, depth + .075), (R * .74, depth - .05), (R * .62, .0), (R * .5, 0), (R * .5, .02), (0, .02)]
    o = lathe('Piatto', prof, M_plate, loc=loc, sub=2)
    ring = [(R * .955, depth + .0835), (R * .975, depth + .0915), (R * .975, depth + .0945), (R * .955, depth + .0865)]
    lathe('Filetto', ring, M_rim, loc=(loc[0], loc[1], loc[2] + .002), sub=0, close=True)
    return o

def sphere(name, m, r, loc, fn=None, rot=(0, 0, 0), seg=48):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1)
    for v in bm.verts:
        p = v.co * 1.0
        if fn: p = fn(p)
        v.co = p * r
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name, me, m, loc, rot)

def curve(name, pts, m, r, taper=None, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3; cu.use_fill_caps = True
    for line in (pts if isinstance(pts[0][0], (list, tuple, np.ndarray)) else [pts]):
        s = cu.splines.new('POLY'); s.points.add(len(line) - 1); s.use_cyclic_u = cyclic; s.use_smooth = True
        s.points.foreach_set('co', np.c_[np.asarray(line), np.ones(len(line))].astype(np.float32).ravel())
        if taper is not None: s.points.foreach_set('radius', np.asarray(taper, np.float32))
    cu.materials.append(m); o = bpy.data.objects.new(name, cu); COL.objects.link(o); return o

def leaf(loc, L=.55, W=.32, rot=(0, 0, 0), curl=.25):
    nu, nv = 24, 13; vs = []; fs = []; uv = []
    for i in range(nu):
        u = i / (nu - 1); w = W * (math.sin(math.pi * u ** .72)) ** .8 * (1 - .15 * u)
        for j in range(nv):
            q = j / (nv - 1) * 2 - 1
            vein = .018 * math.cos((u * 9 - abs(q) * 2.2) * 2 * math.pi) * (1 - abs(q)) * abs(q) * 3
            z = curl * (abs(q) ** 1.4) * w * 1.3 - .45 * curl * (u - .4) ** 2 * 1.6 + vein - .012 * math.exp(-(q * 9) ** 2)
            vs.append((L * (u - .5), w * q, z))
    for i in range(nu - 1):
        for j in range(nv - 1): fs.append((i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1))
    me = bpy.data.meshes.new('Foglia'); me.from_pydata(vs, [], fs); o = obj('Foglia', me, M_basil, loc, rot)
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1
    t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .008
    return o

def tomato(loc, r=.2, rot=None):
    def f(p):
        k = 1 + .02 * math.cos(5 * math.atan2(p.y, p.x)); q = Vector((p.x * k, p.y * k, p.z * .9))
        rr = math.hypot(p.x, p.y)
        if p.z > 0: q.z -= .16 * math.exp(-(rr / .22) ** 2)
        return q
    rot = rot or (random.uniform(-.7, .7), random.uniform(-.7, .7), random.uniform(0, 6))
    o = sphere('Pomodoro', M_pom, r, loc, f, rot)
    for i in range(5):
        t = i * 2 * math.pi / 5 + random.uniform(-.2, .2)
        pts = [Vector((math.cos(t) * s, math.sin(t) * s, .80 + .10 * math.sin(s * 5) - s * .28)) * r for s in np.linspace(0, .62, 8)]
        c = curve('Picciolo', [tuple(p) for p in pts], M_picc, r * .075, np.linspace(1, .15, 8)); c.location = loc; c.rotation_euler = rot
    return o

# tavolo
me = bpy.data.meshes.new('Tavolo'); me.from_pydata([(-40, -14, 0), (40, -14, 0), (40, 60, 0), (-40, 60, 0)], [], [(0, 1, 2, 3)]); obj('Tavolo', me, M_tile, rot=(0, 0, math.radians(-9)), smooth=False)

# ---- spaghetti
P = Vector((1.15, -.15, 0)); plate(1.5, P)
def nest(center, strands=190, R=.95, H=.62):
    lines = []
    for s in range(strands):
        loops = random.uniform(1.3, 2.8); n = int(64 * loops); t0 = random.uniform(0, 6.28); r0 = random.uniform(.22, .98) * R
        cx, cy = random.gauss(0, .10), random.gauss(0, .10); e = random.uniform(.72, 1); ph = random.uniform(0, 6.28)
        lay = random.uniform(0, 1) ** .55; tx, ty = random.gauss(0, .10), random.gauss(0, .10); L = []
        for i in range(n):
            u = i / (n - 1); t = t0 + u * loops * 2 * math.pi
            r = r0 * (1 + .16 * math.sin(t * .63 + ph) + .05 * math.sin(t * 3.1 + ph * 2)); r = min(r, R * 1.03)
            x = cx + r * math.cos(t); y = cy + r * e * math.sin(t); q = min(1, math.hypot(x, y) / (R * 1.12))
            top = H * (1 - q ** 2.3); z = .07 + top * lay + tx * x + ty * y + .025 * math.sin(t * 2.7 + ph)
            L.append((center.x + x, center.y + y, max(center.z + .075 + .05 * q ** 6, z)))
        lines.append(L)
    return curve('Spaghetti', lines, M_pasta, .0120)
nest(P)
for i in range(46):
    t = random.uniform(0, 6.28); r = random.uniform(0, .9) ** .7 * .9; z = .10 + .60 * (1 - (r / 1.06) ** 2.3)
    s = random.uniform(.04, .12)
    ns = [random.uniform(0, 6) for _ in range(3)]
    sphere('Sugo', M_sugo, s, (P.x + r * math.cos(t), P.y + r * math.sin(t), z), lambda p, ns=ns: Vector((p.x * (1.2 + .3 * math.sin(p.y * 4 + ns[0])), p.y * (1 + .3 * math.sin(p.x * 5 + ns[1])), p.z * .5 * (1 + .3 * math.sin(p.x * 3 + ns[2])))), (random.uniform(-.4, .4), random.uniform(-.4, .4), t), 20)
for (x, y, z, r) in [(-.42, -.18, .63, .17), (.30, -.42, .60, .18), (.46, .24, .58, .16), (-.16, .46, .60, .17), (-.70, .22, .42, .15)]:
    tomato((P.x + x, P.y + y, z), r)
for (x, y, z, rz, rx, L) in [(-.05, -.04, .80, .5, .15, .62), (.12, .08, .83, 2.5, -.2, .56), (-.07, .12, .84, 4.3, .2, .46)]:
    leaf((P.x + x, P.y + y, z), L, L * .30, (rx, random.uniform(-.2, .2), rz), .3)

# ---- limoni su piattino
Q = Vector((3.45, 1.55, 0)); plate(1.02, Q, .12)
def lemon(p):
    x = p.x * 1.0; k = abs(p.x)
    x *= 1.22 + .22 * max(0, k - .80) / .2 * (1 if p.x > 0 else .5); s = 1 - .30 * max(0, k - .82) / .18
    return Vector((x, p.y * s, p.z * s))
sphere('Limone', M_lem, .36, (Q.x + .30, Q.y + .26, .44), lemon, (.3, .08, .7), 96)
def half(loc, rot, r=.36):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=1)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_outer=True)
    ed = [e for e in bm.edges if e.is_boundary]; f = bmesh.ops.contextual_create(bm, geom=ed)['faces']
    uvl = bm.loops.layers.uv.new('UV')
    for fc in f:
        fc.material_index = 1
        for l in fc.loops: l[uvl].uv = (l.vert.co.x * .5 + .5, l.vert.co.y * .5 + .5)
    for v in bm.verts:
        z = v.co.z; v.co.z = z * (1.22 + .22 * max(0, -z - .8) / .2)
        if z < -.82: k = 1 - .3 * (-z - .82) / .18; v.co.x *= k; v.co.y *= k
        v.co *= r
    me = bpy.data.meshes.new('Mezzo'); bm.to_mesh(me); bm.free(); me.materials.append(M_lem); me.materials.append(M_cut)
    o = obj('Mezzo limone', me, None, loc, rot)
    for p in me.polygons:
        if p.material_index == 1: p.use_smooth = False
    return o
half((Q.x - .30, Q.y - .16, .42), (.62, -.42, .2)); half((Q.x + .28, Q.y - .46, .40), (.85, .55, 1.2), .33)
leaf((Q.x + .02, Q.y + .62, .30), .8, .19, (.2, -.1, .5), .2)

# ---- taralli
def tarallo(c, R=.40, rz=0, tilt=(0, 0)):
    n = 150; Ls = []
    for k in range(2):
        L = []
        for i in range(n):
            t = 2 * math.pi * i / n; w = 5 * t + k * math.pi; r = R + .072 * math.cos(w)
            L.append((r * math.cos(t), r * math.sin(t), .072 * math.sin(w)))
        Ls.append(L)
    rnd = [1 + .07 * math.sin(i * .21 + rz * 5) + .05 * math.sin(i * .67) for i in range(n)]
    o = curve('Tarallo', Ls, M_tar, .098, rnd, True); o.data.bevel_resolution = 6; o.location = c; o.rotation_euler = (*tilt, rz)
    mw = Matrix.Translation(c) @ Euler((*tilt, rz)).to_matrix().to_4x4()
    for i in range(4):
        t = i * math.pi / 2 + .4 + rz; p = mw @ Vector((R * math.cos(t), R * math.sin(t), .155))
        sphere('Mandorla', M_mand, .10, p, lambda q: Vector((q.x * 1.25, q.y * .72 * (1 - .28 * q.x), q.z * .42)), (tilt[0], tilt[1], t + 1.1), 24)
tarallo(Vector((-1.10, 1.30, .17)), rz=.3); tarallo(Vector((-.42, 1.98, .17)), rz=1.2); tarallo(Vector((-.72, 1.58, .46)), rz=2.2, tilt=(.16, -.12))

# ---- pomodorini sparsi, basilico, briciole
for (x, y, r) in [(3.05, -1.05, .2), (3.42, -.78, .185), (3.33, -1.28, .17)]: tomato((x, y, r * .9), r)
leaf((2.72, -1.52, .05), .6, .19, (.05, .08, 2.6), .25); leaf((-.62, -1.25, .05), .5, .16, (.1, .05, .7), .3)
for i in range(70):
    t = random.uniform(0, 6.28); r = abs(random.gauss(.0, .55)); s = random.uniform(.008, .028)
    sphere('Briciola', M_tar, s, (-.75 + r * math.cos(t) * 1.4, 1.35 + r * math.sin(t), s * .6), None, seg=8)

# ---- bicchiere e vino
G = Vector((2.35, 2.35, 0))
lathe('Bicchiere', [(0, .07), (.27, .07), (.30, .11), (.375, .93), (.39, .945), (.405, .93), (.335, .05), (.315, 0), (0, 0)], M_glass, loc=G, sub=2)
lathe('Vino', [(0, .0735), (.268, .0735), (.299, .113), (.3485, .62), (0, .62)], M_vino, loc=G, sub=0)

# ---- forchetta
def fork(loc, rz):
    bm = bmesh.new(); vs = []
    prof = [(-1.05, .085, .03), (-.95, .10, .03), (-.5, .065, .05), (0, .036, .10), (.25, .04, .09), (.42, .115, .05), (.60, .125, .045)]
    for x, w, z in prof: vs.append([bm.verts.new((x, y * w, z - .018 * (1 - abs(y)) * (x > .3))) for y in (-1, -.5, 0, .5, 1)])
    for i in range(len(vs) - 1):
        for j in range(4): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    for k in range(4):
        y0 = -.125 + k * .0667; pr = None
        for x, z in [(.60, .045), (.75, .05), (.90, .075), (1.03, .12)]:
            w = .046 - .016 * (x - .6) / .43; q = [bm.verts.new((x, y0 + (.05 - w) / 2, z)), bm.verts.new((x, y0 + (.05 + w) / 2, z))]
            if pr: bm.faces.new((pr[0], q[0], q[1], pr[1]))
            pr = q
    me = bpy.data.meshes.new('Forchetta'); bm.to_mesh(me); bm.free(); o = obj('Forchetta', me, M_metal, loc, (0, 0, rz), 1.05)
    t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .022; s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2
# tovagliolo piegato
def napkin(loc, rz):
    nx, ny = 90, 60; vs = []; fs = []
    for i in range(nx):
        for j in range(ny):
            u, v = i / (nx - 1), j / (ny - 1); x, y = (u - .5) * 1.15, (v - .5) * 2.5
            z = .045 + .02 * math.sin(3 * x + 2.2 * y) + .012 * math.sin(7 * y - 4 * x + 1) - .03 * (abs(u - .5) * 2) ** 8 - .03 * (abs(v - .5) * 2) ** 12
            vs.append((x + .03 * math.sin(2 * y), y + .02 * math.sin(4 * x), z))
    for i in range(nx - 1):
        for j in range(ny - 1): k = i * ny + j; fs.append((k, k + ny, k + ny + 1, k + 1))
    me = bpy.data.meshes.new('Tovagliolo'); me.from_pydata(vs, [], fs); uv = me.uv_layers.new(name='UV')
    for l in me.loops: i, j = divmod(l.vertex_index, ny); uv.data[l.index].uv = (i / (nx - 1), j / (ny - 1))
    o = obj('Tovagliolo', me, M_cloth, loc, (0, 0, rz)); t = o.modifiers.new('t', 'SOLIDIFY'); t.thickness = .035
napkin((-.98, -.42, .01), .16); fork((-.98, -.42, .085), .16 + math.pi / 2)

# ---- candela
K = Vector((.55, 2.55, 0))
lathe('Portacandela', [(0, .06), (.26, .06), (.30, .12), (.31, .52), (.33, .535), (.35, .52), (.34, .06), (.30, 0), (0, 0)], M_glass, loc=K, sub=2)
lathe('Cera', [(0, .065), (.25, .065), (.285, .12), (.29, .33), (.12, .315), (0, .31)], M_cera, loc=K, sub=1)
curve('Stoppino', [(K.x, K.y, .30), (K.x + .005, K.y, .40)], M_pepe, .012)
fl = sphere('Fiamma', M_flame, .055, (K.x + .005, K.y, .50), lambda p: Vector((p.x * (1 - .55 * max(0, p.z)), p.y * (1 - .55 * max(0, p.z)), p.z * 2.1)), seg=24)

# ---------------------------------------------------------------- luci
sun_d = bpy.data.lights.new('Sole', 'SUN'); sun = bpy.data.objects.new('Sole', sun_d); COL.objects.link(sun)
W = bpy.data.worlds.new('W'); S.world = W; W.use_nodes = True; BG = W.node_tree.nodes['Background']
def area(name, loc, target, size):
    d = bpy.data.lights.new(name, 'AREA'); d.size = size; o = bpy.data.objects.new(name, d); COL.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return d
A_win = area('Finestra', (-7, 9, 7), (1, 0, 0), 6); A_fill = area('Riempi', (7, -6, 8), (1, 0, 0), 7)
cd = bpy.data.lights.new('Candela', 'POINT'); cd.shadow_soft_size = .06; co = bpy.data.objects.new('Candela', cd); COL.objects.link(co); co.location = (K.x, K.y, .62)
# la persiana: stecche vere tra il sole e la tavola
slats = []
def persiana(direction):
    up = Vector((0, 0, 1)); side = direction.cross(up).normalized(); v = side.cross(direction).normalized(); c = Vector((1.0, .3, 0)) - direction * 13
    for i in range(-16, 17):
        me = bpy.data.meshes.new('Stecca'); hw, hh = 7, .135; p = c + v * (i * .52)
        me.from_pydata([p - side * hw - v * hh, p + side * hw - v * hh, p + side * hw + v * hh, p - side * hw + v * hh], [], [(0, 1, 2, 3)])
        slats.append(obj('Stecca', me, M_picc, smooth=False))
    for s in (-1, 0, 1):                                            # montanti
        me = bpy.data.meshes.new('Montante'); p = c + side * s * 3.4
        me.from_pydata([p - side * .2 - v * 9, p + side * .2 - v * 9, p + side * .2 + v * 9, p - side * .2 + v * 9], [], [(0, 1, 2, 3)]); slats.append(obj('Montante', me, M_picc, smooth=False))
def aim(az, el): return Vector((-math.cos(el) * math.cos(az), -math.cos(el) * math.sin(az), -math.sin(el)))
D_con = aim(math.radians(128), math.radians(33)); persiana(D_con)

def state(s):
    FLAME.inputs['Emission Strength'].default_value = 0; fl.hide_render = True; cd.energy = 0
    for o in slats: o.hide_render = s != 'controra'
    if s == 'pranzo':
        d = aim(math.radians(62), math.radians(56)); sun_d.energy = 4.8; sun_d.color = (1, .95, .86); sun_d.angle = math.radians(.7)
        BG.inputs[0].default_value = (.62, .78, 1, 1); BG.inputs[1].default_value = .55
        A_win.energy = 90; A_win.color = (.9, .95, 1); A_fill.energy = 90; A_fill.color = (1, .95, .9)
    elif s == 'controra':
        d = D_con; sun_d.energy = 9.5; sun_d.color = (1, .74, .42); sun_d.angle = math.radians(.35)
        BG.inputs[0].default_value = (.50, .52, .70, 1); BG.inputs[1].default_value = .34
        A_win.energy = 45; A_win.color = (1, .82, .6); A_fill.energy = 110; A_fill.color = (.75, .82, 1)
    else:
        d = aim(math.radians(128), math.radians(33)); sun_d.energy = 0
        BG.inputs[0].default_value = (.10, .16, .42, 1); BG.inputs[1].default_value = .30
        A_win.energy = 110; A_win.color = (.30, .44, 1); A_fill.energy = 330; A_fill.color = (1, .56, .26)
        cd.energy = 95; cd.color = (1, .50, .18); FLAME.inputs['Emission Strength'].default_value = 26; fl.hide_render = False
    sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

CAMS = {  # posizione, bersaglio, focale, apertura, fuoco
    'wide': ((.12, -6.7, 7.6), (-.18, .42, 0), 40, 5.6, (1.1, -.4, .5)),
    'tall': ((1.05, -7.4, 9.4), (1.05, 1.55, 0), 40, 6.3, (1.1, -.4, .5)),
    'macro': ((.35, -2.75, 1.75), (1.12, -.02, .50), 60, 5.6, (1.10, -.30, .72)),
    'limoni': ((2.45, -1.55, 2.75), (3.42, 1.50, .28), 62, 5.6, (3.25, 1.25, .55)),
    'taralli': ((-1.75, -1.35, 2.35), (-.70, 1.58, .22), 62, 5.6, (-.80, 1.30, .4)),
}
cam_d = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', cam_d); COL.objects.link(cam); S.camera = cam
def camera(c):
    p, t, f, ap_, fo = CAMS[c]; cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    cam_d.lens = f; cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (Vector(fo) - Vector(p)).length
    cam_d.dof.aperture_fstop = ap_ * (.55 if c in ('wide', 'tall') else .22)

# ---------------------------------------------------------------- render
S.render.engine = 'CYCLES'; cy = S.cycles; cy.device = 'CPU'; cy.samples = a.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 8; cy.transmission_bounces = 8; cy.transparent_max_bounces = 6; cy.sample_clamp_indirect = 4; cy.caustics_refractive = False; cy.caustics_reflective = False
S.render.use_persistent_data = True; S.render.threads_mode = 'FIXED'; S.render.threads = 13
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
jobs = [j.split('|') for j in a.jobs.split(';') if j] or [[a.state, a.cam, a.res, a.out]]
import time, os
for st, c, res, out in jobs:
    t = time.time(); state(st); camera(c); w, h = map(int, res.split('x')); S.render.resolution_x, S.render.resolution_y = w, h
    S.render.image_settings.file_format = 'PNG'; S.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
    print('FATTO', st, c, res, round(time.time() - t, 1), 's', flush=True)
