# -*- coding: utf-8 -*-
"""
engine3d.py — mesin render 3D software (numpy + OpenCV) untuk /kartun-3d  (v3)

Kenapa v3 ditulis ulang:
  * v2 memakai "painter's algorithm" (urutkan segi-empat berdasar pusat) -> objek terlihat
    saling tembus / flicker. v3 memakai Z-BUFFER sungguhan per piksel.
  * v2 memakai flat shading + 3 kotak tumpang-tindih sebagai "bevel". v3 memakai mesh
    membulat (rounded box / capsule / sphere) dengan NORMAL HALUS + Gouraud shading.
  * Pencahayaan: hemisphere + key (wrap diffuse) + fill + rim + specular + ambient occlusion
    (lantai/dinding/langit-langit) + outline tipis antar objek  -> terbaca sebagai objek 3D.
  * Lingkungan ruangan (lantai/dinding/langit-langit) digambar lewat jalur cepat OpenCV,
    properti/karakter lewat z-buffer.
"""
import math
import numpy as np
import cv2

EPS = 1e-9

# ----------------------------------------------------------------------------
# Matematika kecil
# ----------------------------------------------------------------------------
def v3(x, y=None, z=None):
    if y is None:
        return np.asarray(x, dtype=np.float32)
    return np.array([x, y, z], dtype=np.float32)


def norm(a):
    a = np.asarray(a, dtype=np.float32)
    n = np.linalg.norm(a, axis=-1, keepdims=True)
    return a / np.maximum(n, 1e-8)


def rot_matrix(rx=0.0, ry=0.0, rz=0.0):
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float32)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float32)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float32)
    return (Ry @ Rx @ Rz).astype(np.float32)


def basis_from_axis(d):
    """Matriks 3x3 dengan kolom (u, d, w): sumbu-Y lokal = d."""
    d = norm(d)
    ref = np.array([0, 0, 1], np.float32) if abs(d[1]) > 0.9 else np.array([0, 1, 0], np.float32)
    u = norm(np.cross(ref, d))
    w = np.cross(d, u)
    return np.stack([u, d, w], axis=1).astype(np.float32)


def smoothstep(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


# ----------------------------------------------------------------------------
# Mesh
# ----------------------------------------------------------------------------
class Mesh:
    __slots__ = ("v", "n", "f", "uv")

    def __init__(self, v, n, f, uv=None):
        self.v = np.asarray(v, np.float32)
        self.n = np.asarray(n, np.float32)
        self.f = np.asarray(f, np.int32)
        self.uv = None if uv is None else np.asarray(uv, np.float32)

    def transformed(self, R=None, t=None, scale=None):
        v = self.v
        n = self.n
        if scale is not None:
            v = v * np.asarray(scale, np.float32)
        if R is not None:
            v = v @ R.T
            n = n @ R.T
        if t is not None:
            v = v + np.asarray(t, np.float32)
        return Mesh(v, n, self.f, self.uv)


def _grid_faces(nu, nv, base=0, flip=False):
    idx = np.arange((nu) * (nv)).reshape(nv, nu) + base
    a = idx[:-1, :-1].ravel()
    b = idx[:-1, 1:].ravel()
    c = idx[1:, 1:].ravel()
    d = idx[1:, :-1].ravel()
    if flip:
        t1 = np.stack([a, c, b], 1)
        t2 = np.stack([a, d, c], 1)
    else:
        t1 = np.stack([a, b, c], 1)
        t2 = np.stack([a, c, d], 1)
    return np.concatenate([t1, t2], 0)


def _axis_samples(h, r, k):
    if r <= 1e-6 or k <= 0:
        return np.array([-h, h], np.float32)
    left = [-h + r * i / k for i in range(k + 1)]
    right = [(h - r) + r * i / k for i in range(k + 1)]
    return np.array(left + right, np.float32)


_FACE_DEFS = {
    # nama: (axis_c, sign_c, axis_a, axis_b)  — urutan (a,b,c) siklik => normal keluar
    "+x": (0, 1, 1, 2), "-x": (0, -1, 2, 1),
    "+y": (1, 1, 2, 0), "-y": (1, -1, 0, 2),
    "+z": (2, 1, 0, 1), "-z": (2, -1, 1, 0),
}


def rounded_box(size, r=0.02, k=2, faces=("+x", "-x", "+y", "-y", "+z", "-z")):
    """Kotak dengan sudut membulat (jari-jari r), normal halus, UV per-sisi."""
    h = np.asarray(size, np.float32) * 0.5
    r = float(min(r, h.min() * 0.98))
    V, Nn, F, UV = [], [], [], []
    base = 0
    for name in faces:
        ac, sc, aa, ab = _FACE_DEFS[name]
        sa = _axis_samples(h[aa], r, k)
        sb = _axis_samples(h[ab], r, k)
        nu, nv = len(sa), len(sb)
        A, B = np.meshgrid(sa, sb)
        P = np.zeros((nv, nu, 3), np.float32)
        P[..., aa] = A
        P[..., ab] = B
        P[..., ac] = sc * h[ac]
        Q = np.clip(P, -(h - r), (h - r))
        D = P - Q
        L = np.linalg.norm(D, axis=-1, keepdims=True)
        face_n = np.zeros(3, np.float32)
        face_n[ac] = sc
        Nrm = np.where(L > 1e-7, D / np.maximum(L, 1e-8), face_n)
        pos = Q + Nrm * r
        u = (A + h[aa]) / (2 * h[aa])
        vv = (B + h[ab]) / (2 * h[ab])
        # +z: v naik ke atas (tekstur y dibalik)
        V.append(pos.reshape(-1, 3))
        Nn.append(Nrm.reshape(-1, 3))
        UV.append(np.stack([u, 1.0 - vv], -1).reshape(-1, 2))
        flip = (sc < 0)
        # pastikan winding keluar: tes dengan normal
        f = _grid_faces(nu, nv, base, flip=flip)
        F.append(f)
        base += nu * nv
    V = np.concatenate(V)
    Nn = np.concatenate(Nn)
    F = np.concatenate(F)
    UV = np.concatenate(UV)
    m = Mesh(V, Nn, F, UV)
    _fix_winding(m)
    return m


def _fix_winding(m):
    """Balik winding triangle yang normalnya berlawanan dengan normal vertex."""
    a, b, c = m.v[m.f[:, 0]], m.v[m.f[:, 1]], m.v[m.f[:, 2]]
    fn = np.cross(b - a, c - a)
    vn = m.n[m.f[:, 0]] + m.n[m.f[:, 1]] + m.n[m.f[:, 2]]
    bad = (fn * vn).sum(1) < 0
    if bad.any():
        f = m.f.copy()
        f[bad] = f[bad][:, [0, 2, 1]]
        m.f = f


def sphere(center=(0, 0, 0), radii=(0.1, 0.1, 0.1), lat=6, lon=10):
    th = np.linspace(0, math.pi, lat + 1, dtype=np.float32)
    ph = np.linspace(0, 2 * math.pi, lon + 1, dtype=np.float32)
    PH, TH = np.meshgrid(ph, th)
    n = np.stack([np.sin(TH) * np.cos(PH), np.cos(TH), np.sin(TH) * np.sin(PH)], -1)
    rad = np.asarray(radii, np.float32)
    v = n * rad + np.asarray(center, np.float32)
    nn = norm(n / np.maximum(rad, 1e-6))
    f = _grid_faces(lon + 1, lat + 1)
    m = Mesh(v.reshape(-1, 3), nn.reshape(-1, 3), f)
    _fix_winding(m)
    return m


def capsule(p0, p1, r0, r1=None, seg=8, rings=3):
    """Kapsul (silinder + tutup setengah bola) dari p0 ke p1, jari-jari boleh berbeda."""
    p0 = np.asarray(p0, np.float32)
    p1 = np.asarray(p1, np.float32)
    r1 = r0 if r1 is None else r1
    axis = p1 - p0
    L = float(np.linalg.norm(axis))
    if L < 1e-6:
        return sphere(p0, (r0, r0, r0), 4, seg)
    Bm = basis_from_axis(axis)
    prof = []   # (y, radius, ny, nr)  lokal sepanjang sumbu +Y dari 0..L
    for i in range(rings + 1):                      # tutup bawah (di p0)
        a = (math.pi / 2) * (1 - i / rings)         # 90deg..0
        prof.append((-r0 * math.sin(a), r0 * math.cos(a), -math.sin(a), math.cos(a), r0))
    for i in range(rings + 1):                      # tutup atas (di p1)
        a = (math.pi / 2) * (i / rings)
        prof.append((L + r1 * math.sin(a), r1 * math.cos(a), math.sin(a), math.cos(a), r1))
    ang = np.linspace(0, 2 * math.pi, seg + 1, dtype=np.float32)
    ca, sa = np.cos(ang), np.sin(ang)
    V, Nn = [], []
    for (y, rad, ny, nr, rr) in prof:
        ring = np.stack([ca * rad, np.full_like(ca, y), sa * rad], -1)
        nrm = np.stack([ca * nr, np.full_like(ca, ny), sa * nr], -1)
        V.append(ring)
        Nn.append(nrm)
    V = np.stack(V)           # (rows, seg+1, 3)
    Nn = np.stack(Nn)
    rows = V.shape[0]
    f = _grid_faces(seg + 1, rows)
    v = (V.reshape(-1, 3) @ Bm.T) + p0
    n = (Nn.reshape(-1, 3) @ Bm.T)
    m = Mesh(v, n, f)
    _fix_winding(m)
    return m


def cylinder(p0, p1, r, seg=10, caps=True, r1=None):
    p0 = np.asarray(p0, np.float32)
    p1 = np.asarray(p1, np.float32)
    r1 = r if r1 is None else r1
    axis = p1 - p0
    L = float(np.linalg.norm(axis))
    Bm = basis_from_axis(axis)
    ang = np.linspace(0, 2 * math.pi, seg + 1, dtype=np.float32)
    ca, sa = np.cos(ang), np.sin(ang)
    slope = (r - r1) / max(L, 1e-6)
    V, Nn = [], []
    for y, rad in ((0.0, r), (L, r1)):
        V.append(np.stack([ca * rad, np.full_like(ca, y), sa * rad], -1))
        nn = np.stack([ca, np.full_like(ca, slope), sa], -1)
        Nn.append(norm(nn))
    V = np.stack(V)
    Nn = np.stack(Nn)
    f = _grid_faces(seg + 1, 2)
    parts_v = [V.reshape(-1, 3)]
    parts_n = [Nn.reshape(-1, 3)]
    parts_f = [f]
    base = 2 * (seg + 1)
    if caps:
        for y, rad, ny in ((0.0, r, -1.0), (L, r1, 1.0)):
            c = np.array([[0, y, 0]], np.float32)
            ring = np.stack([ca * rad, np.full_like(ca, y), sa * rad], -1)
            parts_v += [c, ring]
            parts_n += [np.array([[0, ny, 0]], np.float32), np.tile(np.array([[0, ny, 0]], np.float32), (seg + 1, 1))]
            ff = np.stack([np.full(seg, base), base + 1 + np.arange(seg), base + 2 + np.arange(seg)], 1)
            parts_f.append(ff)
            base += 1 + seg + 1
    v = np.concatenate(parts_v) @ Bm.T + p0
    n = np.concatenate(parts_n) @ Bm.T
    m = Mesh(v, n, np.concatenate(parts_f))
    _fix_winding(m)
    return m


def quad(p0, p1, p2, p3, nu=1, nv=1):
    """Bidang planar p0..p3 berlawanan jarum jam (menghadap pengamat). UV (0,0)=p0 .. (1,1)=p2."""
    p0, p1, p2, p3 = [np.asarray(p, np.float32) for p in (p0, p1, p2, p3)]
    us = np.linspace(0, 1, nu + 1, dtype=np.float32)
    vs = np.linspace(0, 1, nv + 1, dtype=np.float32)
    U, Vv = np.meshgrid(us, vs)
    P = (p0 * ((1 - U) * (1 - Vv))[..., None] + p1 * (U * (1 - Vv))[..., None]
         + p2 * (U * Vv)[..., None] + p3 * ((1 - U) * Vv)[..., None])
    n = norm(np.cross(p1 - p0, p3 - p0))
    N = np.tile(n, (P.shape[0] * P.shape[1], 1))
    UV = np.stack([U, 1.0 - Vv], -1).reshape(-1, 2)
    f = _grid_faces(nu + 1, nv + 1)
    m = Mesh(P.reshape(-1, 3), N, f, UV)
    _fix_winding(m)
    return m


# ----------------------------------------------------------------------------
# Kamera
# ----------------------------------------------------------------------------
class Camera:
    def __init__(self, pos, target, fov=46.0, roll=0.0, near=0.12):
        self.pos = np.asarray(pos, np.float32)
        self.target = np.asarray(target, np.float32)
        self.fov = float(fov)
        self.roll = float(roll)
        self.near = near

    def basis(self):
        fwd = norm(self.target - self.pos)
        right = norm(np.cross(fwd, np.array([0, 1, 0], np.float32)))
        up = np.cross(right, fwd)
        if abs(self.roll) > 1e-4:
            c, s = math.cos(math.radians(self.roll)), math.sin(math.radians(self.roll))
            right, up = right * c + up * s, -right * s + up * c
        return right.astype(np.float32), up.astype(np.float32), fwd.astype(np.float32)


# ----------------------------------------------------------------------------
# Scene + Renderer
# ----------------------------------------------------------------------------
class Scene:
    def __init__(self, room=None,
                 key_dir=(-0.50, 0.78, 0.38), key_col=(1.0, 0.96, 0.88), key_i=0.60,
                 sky=(0.92, 0.95, 1.0), ground=(0.90, 0.80, 0.66), amb_i=0.74,
                 fill_dir=(0.55, 0.25, 0.80), fill_col=(0.80, 0.88, 1.0), fill_i=0.16,
                 bg=(168, 216, 234)):
        self.room = room            # dict xmin,xmax,zmin,zmax,ymax atau None
        self.key_dir = norm(key_dir)
        self.key_col = np.array(key_col, np.float32)
        self.key_i = key_i
        self.sky = np.array(sky, np.float32)
        self.ground = np.array(ground, np.float32)
        self.amb_i = amb_i
        self.fill_dir = norm(fill_dir)
        self.fill_col = np.array(fill_col, np.float32)
        self.fill_i = fill_i
        self.bg = bg
        self.parts = []             # properti (z-buffer)
        self.env = []               # polygon lingkungan: (poly3d(K,3), normal, color(3), tex/uv)
        self.floor = None           # dict untuk lantai bertekstur
        self.next_id = 1
        self.grade = None
        self.colliders = []
        self.last_oid = 0

    def new_group(self):
        """ID outline bersama: bagian-bagian dengan group yang sama tidak diberi garis antar-bagian."""
        oid = self.next_id
        self.next_id += 1
        return oid

    def add_collider(self, owner, name, center, size, R):
        self.colliders.append((owner, name, np.asarray(center, np.float32), np.asarray(size, np.float32), np.asarray(R, np.float32)))

    # ---- tambah objek ------------------------------------------------------
    def add(self, mesh, color=(200, 200, 200), spec=0.0, tex=None, double=False,
            unlit=False, ao=True, outline=True, emissive=0.0, tex_mix=1.0, oid=None):
        if oid is None:
            oid = self.next_id
            self.next_id += 1
        self.last_oid = oid
        self.parts.append(dict(mesh=mesh, color=np.asarray(color, np.float32) / 255.0, spec=spec,
                               tex=tex, double=double, unlit=unlit, ao=ao, oid=oid if outline else 0,
                               emissive=emissive, tex_mix=tex_mix))
        return oid

    def add_env_poly(self, pts, color, normal=None):
        pts = np.asarray(pts, np.float32)
        if normal is None:
            normal = norm(np.cross(pts[1] - pts[0], pts[2] - pts[0]))
        self.env.append((pts, np.asarray(normal, np.float32), np.asarray(color, np.float32) / 255.0))

    def add_env_wall(self, p0, p1, h0, h1, base_color, bands=None, nx=8, ny=14, normal=None):
        """Dinding: sepasang titik bawah p0->p1 (sepanjang lantai), tinggi h0..h1.
        Dipecah jadi grid halus supaya AO (gelap di sudut/lantai) tampak mulus."""
        p0 = np.asarray(p0, np.float32)
        p1 = np.asarray(p1, np.float32)
        up = np.array([0, 1, 0], np.float32)
        d = p1 - p0
        n = norm(np.cross(d, up)) if normal is None else np.asarray(normal, np.float32)
        # sampel non-uniform: rapat di tepi
        def edge_dense(n_):
            t = np.linspace(0, 1, n_ + 1)
            return 0.5 - 0.5 * np.cos(math.pi * t)
        tx = edge_dense(nx)
        ty = h0 + (h1 - h0) * edge_dense(ny)
        for j in range(len(ty) - 1):
            for i in range(nx):
                a = p0 + d * tx[i]
                b = p0 + d * tx[i + 1]
                quad_pts = [a + up * ty[j], b + up * ty[j], b + up * ty[j + 1], a + up * ty[j + 1]]
                self.env.append((np.asarray(quad_pts, np.float32), n, np.asarray(base_color, np.float32) / 255.0))

    def set_floor(self, corners, tex, tex_extent, y=0.0):
        """Lantai bertekstur. corners: xmin,xmax,zmin,zmax. tex: RGB uint8 dengan cakupan tex_extent."""
        self.floor = dict(corners=corners, tex=tex, y=y)

    # ---- pencahayaan -------------------------------------------------------
    def _ao(self, P):
        ao = 1.0 - 0.26 * np.exp(-np.maximum(P[:, 1], 0) / 0.30)
        r = self.room
        if r is not None:
            for d in (P[:, 0] - r["xmin"], r["xmax"] - P[:, 0], P[:, 2] - r["zmin"], r["zmax"] - P[:, 2]):
                ao *= 1.0 - 0.16 * np.exp(-np.maximum(d, 0) / 0.30)
            ao *= 1.0 - 0.14 * np.exp(-np.maximum(r["ymax"] - P[:, 1], 0) / 0.35)
        return np.clip(ao, 0.35, 1.0).astype(np.float32)

    def shade(self, P, N, base, cam_pos, spec=0.0, use_ao=True, emissive=0.0):
        up01 = (0.5 * N[:, 1] + 0.5)[:, None]
        hemi = self.ground * (1 - up01) + self.sky * up01
        ndl = N @ self.key_dir
        diff = np.clip((ndl + 0.30) / 1.30, 0, 1)[:, None]
        ndf = np.clip(N @ self.fill_dir, 0, 1)[:, None]
        light = hemi * self.amb_i + self.key_col * diff * self.key_i + self.fill_col * ndf * self.fill_i
        if use_ao:
            light = light * self._ao(P)[:, None]
        col = base * light
        if spec > 0 or True:
            V = norm(cam_pos - P)
            if spec > 0:
                Hh = norm(self.key_dir + V)
                s = np.clip((N * Hh).sum(1), 0, 1) ** 28 * spec
                col = col + s[:, None] * np.array([1.0, 0.97, 0.9], np.float32)
            rim = (1.0 - np.clip((N * V).sum(1), 0, 1)) ** 3.0
            col = col + (rim * 0.10 * np.clip(N[:, 1] + 0.6, 0, 1))[:, None] * np.array([0.7, 0.85, 1.0], np.float32) * (base.mean(1, keepdims=True) + 0.25)
        if emissive > 0:
            col = col + base * emissive
        return col, light

    # ---- render ------------------------------------------------------------
    def render(self, cam, out_w, out_h, want_depth=True):
        W, H = int(out_w), int(out_h)
        right, up, fwd = cam.basis()
        Rm = np.stack([right, up, fwd], 0).astype(np.float32)
        focal = (H * 0.5) / math.tan(math.radians(cam.fov * 0.5))
        cxs, cys = W * 0.5, H * 0.5

        canvas = np.empty((H, W, 3), np.uint8)
        canvas[:] = np.array(self.bg, np.uint8)
        zbuf = np.zeros((H, W), np.float32)         # 1/z (0 = jauh tak hingga)
        ibuf = np.zeros((H, W), np.int32)           # id objek (0 = background/env)
        envz = None

        # 1) lingkungan (jalur cepat OpenCV)
        self._draw_env(canvas, cam, Rm, focal, cxs, cys, W, H)

        # 2) properti via z-buffer
        self._draw_parts(canvas, zbuf, ibuf, cam, Rm, focal, cxs, cys, W, H)

        depth = None
        if want_depth:
            depth = self._depth_lowres(zbuf, cam, Rm, focal, cxs, cys, W, H)
        self.last_zbuf = zbuf
        return canvas, ibuf, depth

    # -- lingkungan -----------------------------------------------------------
    def _clip_poly_near(self, pts_cam, attrs, near):
        out_p, out_a = [], []
        n = len(pts_cam)
        for i in range(n):
            a, b = pts_cam[i], pts_cam[(i + 1) % n]
            aa, ab = attrs[i], attrs[(i + 1) % n]
            ina, inb = a[2] >= near, b[2] >= near
            if ina:
                out_p.append(a)
                out_a.append(aa)
            if ina != inb:
                t = (near - a[2]) / (b[2] - a[2])
                out_p.append(a + (b - a) * t)
                out_a.append(aa + (ab - aa) * t)
        return out_p, out_a

    def _draw_env(self, canvas, cam, Rm, focal, cxs, cys, W, H):
        cam_pos = cam.pos
        # lantai bertekstur
        if self.floor is not None:
            self._draw_floor(canvas, cam, Rm, focal, cxs, cys, W, H)
        if not self.env:
            return
        # kumpulkan polygon yang menghadap kamera
        polys = [e[0] for e in self.env]
        nrm = np.stack([e[1] for e in self.env])
        base = np.stack([e[2] for e in self.env])
        cent = np.stack([p.mean(0) for p in polys])
        facing = ((cam_pos - cent) * nrm).sum(1) > 0
        # warna per polygon: shading di pusat sel
        col, _ = self.shade(cent, nrm, base, cam_pos, spec=0.0, use_ao=True)
        col = np.clip(col * 255.0, 0, 255).astype(np.uint8)
        order = np.argsort(-np.linalg.norm(cent - cam_pos, axis=1))
        for i in order:
            if not facing[i]:
                continue
            pc = (polys[i] - cam_pos) @ Rm.T
            if pc[:, 2].max() < cam.near:
                continue
            if pc[:, 2].min() < cam.near:
                pl, _ = self._clip_poly_near(list(pc), [np.zeros(1)] * len(pc), cam.near)
                if len(pl) < 3:
                    continue
                pc = np.array(pl)
            sx = cxs + focal * pc[:, 0] / pc[:, 2]
            sy = cys - focal * pc[:, 1] / pc[:, 2]
            if sx.max() < 0 or sx.min() > W or sy.max() < 0 or sy.min() > H:
                continue
            poly = np.stack([sx, sy], 1)
            poly = np.clip(poly, -4000, 8000)
            # pembulatan konsisten tepi bersama
            ip = np.round(poly * 16).astype(np.int32)
            cv2.fillConvexPoly(canvas, ip, tuple(int(c) for c in col[i]), lineType=cv2.LINE_8, shift=4)

    def _draw_floor(self, canvas, cam, Rm, focal, cxs, cys, W, H):
        fl = self.floor
        x0, x1, z0, z1 = fl["corners"]
        y = fl["y"]
        tex = fl["tex"]
        th, tw = tex.shape[:2]
        corners_w = np.array([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], np.float32)
        uvs = np.array([[0, 0], [tw - 1, 0], [tw - 1, th - 1], [0, th - 1]], np.float32)
        pc = (corners_w - cam.pos) @ Rm.T
        if pc[:, 2].max() < cam.near:
            return
        pl, at = self._clip_poly_near(list(pc), list(uvs), cam.near)
        if len(pl) < 3:
            return
        pl = np.array(pl)
        at = np.array(at, np.float32)
        sx = cxs + focal * pl[:, 0] / pl[:, 2]
        sy = cys - focal * pl[:, 1] / pl[:, 2]
        dst = np.stack([sx, sy], 1).astype(np.float32)
        # homografi dari 4 titik (bidang planar)
        idx = [0, len(dst) // 3, (2 * len(dst)) // 3, len(dst) - 1] if len(dst) > 4 else list(range(4)) if len(dst) == 4 else [0, 1, 2, 2]
        if len(dst) == 3:
            return
        sel = list(dict.fromkeys(idx))
        if len(sel) < 4:
            sel = list(range(4))
        # pilih 4 titik yang tersebar baik
        M = cv2.getPerspectiveTransform(at[sel[:4]].astype(np.float32), dst[sel[:4]])
        Minv = np.linalg.inv(M)
        # warp tekstur ke layar: gunakan WARP_INVERSE_MAP (layar->tekstur)
        bx0 = max(0, int(math.floor(dst[:, 0].min())))
        bx1 = min(W, int(math.ceil(dst[:, 0].max())) + 1)
        by0 = max(0, int(math.floor(dst[:, 1].min())))
        by1 = min(H, int(math.ceil(dst[:, 1].max())) + 1)
        if bx1 <= bx0 or by1 <= by0:
            return
        T = np.array([[1, 0, bx0], [0, 1, by0], [0, 0, 1]], np.float64)
        Mroi = Minv @ T      # roi-piksel -> tekstur
        warped = cv2.warpPerspective(tex, Mroi, (bx1 - bx0, by1 - by0),
                                     flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                                     borderMode=cv2.BORDER_REPLICATE)
        mask = np.zeros((by1 - by0, bx1 - bx0), np.uint8)
        poly = np.round((dst - np.array([bx0, by0], np.float32)) * 16).astype(np.int32)
        cv2.fillConvexPoly(mask, poly, 255, lineType=cv2.LINE_8, shift=4)
        roi = canvas[by0:by1, bx0:bx1]
        np.copyto(roi, warped[..., :3], where=(mask[..., None] > 0))

    # -- properti -------------------------------------------------------------
    def _draw_parts(self, canvas, zbuf, ibuf, cam, Rm, focal, cxs, cys, W, H):
        if not self.parts:
            return
        cam_pos = cam.pos
        Vs, Ns, Cs, Ls, UVs, Fs = [], [], [], [], [], []
        face_oid, face_tex, face_flag = [], [], []
        tex_list = []
        voff = 0
        for p in self.parts:
            m = p["mesh"]
            if m.v.shape[0] == 0:
                continue
            N = m.n
            if p["double"]:
                fn = np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])
                cen = m.v[m.f].mean(1)
                sgn = np.sign(((cam_pos - cen) * fn).sum(1))
                sgn[sgn == 0] = 1
                # balik winding jika sisi belakang menghadap kamera
                f = m.f.copy()
                back = sgn < 0
                f[back] = f[back][:, [0, 2, 1]]
                N = N.copy()
                # flip normal per-vertex berdasarkan rata-rata (bidang planar)
                if back.mean() > 0.5:
                    N = -N
            else:
                f = m.f
            base = np.tile(p["color"], (m.v.shape[0], 1))
            if p["unlit"]:
                col = base
                light = np.ones_like(base)
            else:
                col, light = self.shade(m.v, N, base, cam_pos, spec=p["spec"], use_ao=p["ao"], emissive=p["emissive"])
            Vs.append(m.v)
            Ns.append(N)
            Cs.append(col)
            Ls.append(light)
            UVs.append(m.uv if m.uv is not None else np.zeros((m.v.shape[0], 2), np.float32))
            Fs.append(f + voff)
            nf = f.shape[0]
            face_oid.append(np.full(nf, p["oid"], np.int32))
            if p["tex"] is not None:
                tex_list.append(p["tex"])
                face_tex.append(np.full(nf, len(tex_list) - 1, np.int32))
            else:
                face_tex.append(np.full(nf, -1, np.int32))
            face_flag.append(np.full(nf, 1 if p["double"] else 0, np.int8))
            voff += m.v.shape[0]
        if not Vs:
            return
        V = np.concatenate(Vs)
        Cc = np.concatenate(Cs)
        Lc = np.concatenate(Ls)
        UV = np.concatenate(UVs)
        F = np.concatenate(Fs)
        foid = np.concatenate(face_oid)
        ftex = np.concatenate(face_tex)
        fdbl = np.concatenate(face_flag)

        Vc = (V - cam_pos) @ Rm.T          # kamera: x kanan, y atas, z depan
        z = Vc[:, 2]
        near = cam.near

        # --- near clipping ---------------------------------------------------
        zf = z[F]
        zmin = zf.min(1)
        keep = zmin >= near
        partial = (~keep) & (zf.max(1) >= near)
        # atribut gabungan untuk interpolasi klip: [Vc(3), col(3), light(3), uv(2)]
        extra_tris = []
        if partial.any():
            A = np.concatenate([Vc, Cc, Lc, UV], 1)
            newA = []
            nbase = V.shape[0]
            for ti in np.nonzero(partial)[0]:
                tri = F[ti]
                pts = [A[tri[0]], A[tri[1]], A[tri[2]]]
                out = []
                for i in range(3):
                    a, b = pts[i], pts[(i + 1) % 3]
                    ina, inb = a[2] >= near, b[2] >= near
                    if ina:
                        out.append(a)
                    if ina != inb:
                        t = (near - a[2]) / (b[2] - a[2])
                        out.append(a + (b - a) * t)
                if len(out) < 3:
                    continue
                idxs = []
                for o in out:
                    newA.append(o)
                    idxs.append(nbase + len(newA) - 1)
                for k in range(1, len(idxs) - 1):
                    extra_tris.append((idxs[0], idxs[k], idxs[k + 1], foid[ti], ftex[ti], fdbl[ti]))
            if newA:
                newA = np.array(newA, np.float32)
                Vc = np.concatenate([Vc, newA[:, 0:3]])
                Cc = np.concatenate([Cc, newA[:, 3:6]])
                Lc = np.concatenate([Lc, newA[:, 6:9]])
                UV = np.concatenate([UV, newA[:, 9:11]])
        F = F[keep]
        foid = foid[keep]
        ftex = ftex[keep]
        fdbl = fdbl[keep]
        if extra_tris:
            ex = np.array([[e[0], e[1], e[2]] for e in extra_tris], np.int32)
            F = np.concatenate([F, ex])
            foid = np.concatenate([foid, np.array([e[3] for e in extra_tris], np.int32)])
            ftex = np.concatenate([ftex, np.array([e[4] for e in extra_tris], np.int32)])
            fdbl = np.concatenate([fdbl, np.array([e[5] for e in extra_tris], np.int8)])
        if F.shape[0] == 0:
            return

        zz = np.maximum(Vc[:, 2], 1e-5)
        sx = cxs + focal * Vc[:, 0] / zz
        sy = cys - focal * Vc[:, 1] / zz
        iz = 1.0 / zz

        x0, y0 = sx[F[:, 0]], sy[F[:, 0]]
        x1, y1 = sx[F[:, 1]], sy[F[:, 1]]
        x2, y2 = sx[F[:, 2]], sy[F[:, 2]]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        # back-face culling (kecuali double-sided yang sudah dibalik)
        vis = area < -1e-4
        # frustum
        minx = np.minimum(np.minimum(x0, x1), x2)
        maxx = np.maximum(np.maximum(x0, x1), x2)
        miny = np.minimum(np.minimum(y0, y1), y2)
        maxy = np.maximum(np.maximum(y0, y1), y2)
        vis &= (maxx > 0) & (minx < W) & (maxy > 0) & (miny < H)
        sel = np.nonzero(vis)[0]
        if sel.size == 0:
            return
        # urut dari terdekat (early-z)
        zc = (iz[F[sel, 0]] + iz[F[sel, 1]] + iz[F[sel, 2]])
        sel = sel[np.argsort(-zc)]

        F = F[sel]
        foid = foid[sel]
        ftex = ftex[sel]
        x0, y0, x1, y1, x2, y2 = x0[sel], y0[sel], x1[sel], y1[sel], x2[sel], y2[sel]
        area = area[sel]
        inv_area = 1.0 / area
        i0, i1, i2 = F[:, 0], F[:, 1], F[:, 2]

        def grad(a0, a1, a2):
            dx = ((a1 - a0) * (y2 - y0) - (a2 - a0) * (y1 - y0)) * inv_area
            dy = ((a2 - a0) * (x1 - x0) - (a1 - a0) * (x2 - x0)) * inv_area
            return dx, dy

        # weight l1, l2
        one = np.ones_like(x0)
        zero = np.zeros_like(x0)
        l1x, l1y = grad(zero, one, zero)
        l2x, l2y = grad(zero, zero, one)
        l0x, l0y = -(l1x + l2x), -(l1y + l2y)
        izv = (iz[i0], iz[i1], iz[i2])
        izx, izy = grad(*izv)
        iz0 = izv[0]
        r_ = [Cc[i0, 0], Cc[i1, 0], Cc[i2, 0]]
        g_ = [Cc[i0, 1], Cc[i1, 1], Cc[i2, 1]]
        b_ = [Cc[i0, 2], Cc[i1, 2], Cc[i2, 2]]
        rx, ry = grad(*r_)
        gx, gy = grad(*g_)
        bx, by = grad(*b_)
        r0, g0, b0 = r_[0], g_[0], b_[0]
        cmax = np.maximum(np.maximum(np.maximum(r_[0], r_[1]), r_[2]), 0)
        # warna rata-rata (untuk segitiga kecil/flat)
        mean_col = np.clip(np.stack([(r_[0] + r_[1] + r_[2]) / 3, (g_[0] + g_[1] + g_[2]) / 3, (b_[0] + b_[1] + b_[2]) / 3], 1) * 255, 0, 255).astype(np.uint8)
        bw = (np.minimum(np.maximum(np.maximum(x0, x1), x2), W) - np.maximum(np.minimum(np.minimum(x0, x1), x2), 0))
        bh = (np.minimum(np.maximum(np.maximum(y0, y1), y2), H) - np.maximum(np.minimum(np.minimum(y0, y1), y2), 0))
        small = (bw * bh) < 30.0
        # variasi warna untuk memutuskan gouraud
        cvar = (np.maximum(np.maximum(np.abs(r_[0] - r_[1]), np.abs(r_[0] - r_[2])), np.maximum(np.abs(g_[0] - g_[1]), np.abs(b_[0] - b_[1]))) * 255)
        flat = small | (cvar < 4.0)

        # atribut tekstur: u/z, v/z
        has_tex = (ftex >= 0)
        if has_tex.any():
            u_ = [UV[i0, 0], UV[i1, 0], UV[i2, 0]]
            v_ = [UV[i0, 1], UV[i1, 1], UV[i2, 1]]
            uzv = (u_[0] * izv[0], u_[1] * izv[1], u_[2] * izv[2])
            vzv = (v_[0] * izv[0], v_[1] * izv[1], v_[2] * izv[2])
            ux, uy = grad(*uzv)
            vx, vy = grad(*vzv)
            u0, v0 = uzv[0], vzv[0]
            lg = [[Lc[i0, c], Lc[i1, c], Lc[i2, c]] for c in range(3)]
            lgrads = [grad(*lg[c]) for c in range(3)]
            l0v = [lg[c][0] for c in range(3)]

        xs_all = np.arange(W, dtype=np.float32) + 0.5
        ys_all = np.arange(H, dtype=np.float32) + 0.5

        # konversi ke list python untuk loop cepat
        X0 = x0.tolist(); Y0 = y0.tolist(); X1 = x1.tolist(); Y1 = y1.tolist(); X2 = x2.tolist(); Y2 = y2.tolist()
        minx_l = np.maximum(np.minimum(np.minimum(x0, x1), x2), 0).astype(np.int32).tolist()
        maxx_l = np.minimum(np.floor(np.maximum(np.maximum(x0, x1), x2)).astype(np.int64) + 1, W).tolist()
        miny_l = np.maximum(np.minimum(np.minimum(y0, y1), y2), 0).astype(np.int32).tolist()
        maxy_l = np.minimum(np.floor(np.maximum(np.maximum(y0, y1), y2)).astype(np.int64) + 1, H).tolist()
        L0x = l0x.tolist(); L0y = l0y.tolist(); L1x = l1x.tolist(); L1y = l1y.tolist(); L2x = l2x.tolist(); L2y = l2y.tolist()
        IZ0 = iz0.tolist(); IZx = izx.tolist(); IZy = izy.tolist()
        R0 = r0.tolist(); Rx_ = rx.tolist(); Ry_ = ry.tolist()
        G0 = g0.tolist(); Gx_ = gx.tolist(); Gy_ = gy.tolist()
        B0 = b0.tolist(); Bx_ = bx.tolist(); By_ = by.tolist()
        flat_l = flat.tolist()
        foid_l = foid.tolist()
        ftex_l = ftex.tolist()
        mean_l = [mean_col[i] for i in range(mean_col.shape[0])]
        if has_tex.any():
            U0 = u0.tolist(); Ux = ux.tolist(); Uy = uy.tolist()
            V0 = v0.tolist(); Vx = vx.tolist(); Vy = vy.tolist()
            LL0 = [a.tolist() for a in l0v]
            LLx = [g[0].tolist() for g in lgrads]
            LLy = [g[1].tolist() for g in lgrads]

        minimum = np.minimum
        copyto = np.copyto
        for t in range(len(X0)):
            xa, xb = minx_l[t], maxx_l[t]
            ya, yb = miny_l[t], maxy_l[t]
            if xb <= xa or yb <= ya:
                continue
            ax, ay = X0[t], Y0[t]
            dx = xs_all[xa:xb] - ax
            dy = (ys_all[ya:yb] - ay)[:, None]
            # depth
            izp = (IZx[t] * dx) + (IZy[t] * dy + IZ0[t])
            zt = zbuf[ya:yb, xa:xb]
            m = izp > zt
            # tes dalam-segitiga
            e = (L0x[t] * dx) + (L0y[t] * dy + 1.0)
            m &= e >= -1e-4
            e = (L1x[t] * dx) + (L1y[t] * dy)
            m &= e >= -1e-4
            e = (L2x[t] * dx) + (L2y[t] * dy)
            m &= e >= -1e-4
            if not m.any():
                continue
            copyto(zt, izp, where=m)
            copyto(ibuf[ya:yb, xa:xb], foid_l[t], where=m)
            cv = canvas[ya:yb, xa:xb]
            ti = ftex_l[t]
            if ti < 0:
                if flat_l[t]:
                    copyto(cv, mean_l[t], where=m[..., None])
                else:
                    rr = (Rx_[t] * dx) + (Ry_[t] * dy + R0[t])
                    gg = (Gx_[t] * dx) + (Gy_[t] * dy + G0[t])
                    bb = (Bx_[t] * dx) + (By_[t] * dy + B0[t])
                    col = np.stack([rr, gg, bb], -1)
                    np.clip(col, 0, 1, out=col)
                    copyto(cv, (col * 255).astype(np.uint8), where=m[..., None])
            else:
                tex = tex_list[ti]
                th, tw = tex.shape[:2]
                ys_i, xs_i = np.nonzero(m)
                pdx = dx[xs_i]
                pdy = dy[ys_i, 0]
                zi = izp[ys_i, xs_i]
                uu = ((Ux[t] * pdx) + (Uy[t] * pdy) + U0[t]) / zi
                vv = ((Vx[t] * pdx) + (Vy[t] * pdy) + V0[t]) / zi
                fx = np.clip(uu * (tw - 1), 0, tw - 1.001)
                fy = np.clip(vv * (th - 1), 0, th - 1.001)
                ix = fx.astype(np.int32); iy = fy.astype(np.int32)
                wx = (fx - ix)[:, None]; wy = (fy - iy)[:, None]
                t00 = tex[iy, ix].astype(np.float32); t10 = tex[iy, ix + 1].astype(np.float32)
                t01 = tex[iy + 1, ix].astype(np.float32); t11 = tex[iy + 1, ix + 1].astype(np.float32)
                samp = (t00 * (1 - wx) + t10 * wx) * (1 - wy) + (t01 * (1 - wx) + t11 * wx) * wy
                lcol = np.stack([
                    (LLx[c][t] * pdx) + (LLy[c][t] * pdy) + LL0[c][t] for c in range(3)], -1)
                lcol = np.clip(lcol, 0, 1.4)
                if samp.shape[1] == 4:
                    alpha = samp[:, 3:4] / 255.0
                    # warna dasar (kulit) = lit vertex color; tekstur mengganti sesuai alpha
                    base_c = np.stack([
                        (Rx_[t] * pdx) + (Ry_[t] * pdy) + R0[t],
                        (Gx_[t] * pdx) + (Gy_[t] * pdy) + G0[t],
                        (Bx_[t] * pdx) + (By_[t] * pdy) + B0[t]], -1) * 255.0
                    out = base_c * (1 - alpha) + (samp[:, :3] * lcol) * alpha
                else:
                    out = samp[:, :3] * lcol
                cv[ys_i, xs_i] = np.clip(out, 0, 255).astype(np.uint8)

    def _depth_lowres(self, zbuf, cam, Rm, focal, cxs, cys, W, H):
        """Peta kedalaman (meter) resolusi 1/4 untuk DOF: z-buffer properti + analitik env."""
        small = cv2.resize(zbuf, (W // 4, H // 4), interpolation=cv2.INTER_NEAREST)
        depth = np.where(small > 0, 1.0 / np.maximum(small, 1e-6), 0.0).astype(np.float32)
        # env: gunakan jarak bidang terdekat (dinding) lewat ray casting sederhana
        r = self.room
        w, h = W // 4, H // 4
        xs = (np.arange(w, dtype=np.float32) + 0.5) * 4 - cxs
        ys = cys - (np.arange(h, dtype=np.float32) + 0.5) * 4
        right, up, fwd = Rm[0], Rm[1], Rm[2]
        dirs = (xs[None, :, None] / focal) * right + (ys[:, None, None] / focal) * up + fwd
        d = np.full((h, w), 60.0, np.float32)
        P0 = cam.pos
        def hit(axis, val, sign):
            den = dirs[..., axis]
            with np.errstate(divide="ignore", invalid="ignore"):
                t = (val - P0[axis]) / den
            ok = (t > 0)
            return np.where(ok, t, 1e9)
        if r is not None:
            cand = [hit(0, r["xmin"], 1), hit(0, r["xmax"], -1), hit(2, r["zmin"], 1), hit(2, r["zmax"], -1),
                    hit(1, 0.0, 1), hit(1, r["ymax"], -1)]
            t = np.minimum.reduce(cand)
            d = np.where(t < 1e8, t, d).astype(np.float32)   # dirs punya komponen 1 di sumbu optik => t = kedalaman
        depth = np.where(depth > 0, np.minimum(depth, d), d)
        return depth


# ----------------------------------------------------------------------------
# Post-proses
# ----------------------------------------------------------------------------
def outline_pass(canvas, ibuf, zbuf=None, strength=0.50, depth_rel=0.012):
    """Garis tepi tipis HANYA di siluet (beda objek + loncatan kedalaman), bukan di titik
    perpotongan -> tidak ada garis retak/bergerigi di sambungan bagian tubuh."""
    e = np.zeros(ibuf.shape, bool)
    def edge(a, b, za, zb):
        d = (a != b)
        if zbuf is not None:
            m = np.maximum(za, zb)
            d &= (np.abs(za - zb) > depth_rel * np.maximum(m, 1e-6))
        return d
    if zbuf is not None:
        dx = edge(ibuf[:, 1:], ibuf[:, :-1], zbuf[:, 1:], zbuf[:, :-1])
        dy = edge(ibuf[1:, :], ibuf[:-1, :], zbuf[1:, :], zbuf[:-1, :])
    else:
        dx = edge(ibuf[:, 1:], ibuf[:, :-1], None, None)
        dy = edge(ibuf[1:, :], ibuf[:-1, :], None, None)
    e[:, 1:] |= dx
    e[:, :-1] |= dx
    e[1:, :] |= dy
    e[:-1, :] |= dy
    # tepi hanya dihitung jika salah satu sisi adalah objek (bukan env/background)
    e &= (ibuf > 0) | np.roll(ibuf > 0, 1, 0) | np.roll(ibuf > 0, 1, 1)
    # tebal garis proporsional dengan resolusi
    if e.any():
        c = canvas[e].astype(np.float32)
        c = c * strength + np.array([40, 28, 24], np.float32) * (1 - strength) * 0.6
        canvas[e] = np.clip(c, 0, 255).astype(np.uint8)
    return canvas


def downsample(canvas, w, h):
    return cv2.resize(canvas, (w, h), interpolation=cv2.INTER_AREA)


def apply_dof(img, depth_small, focus, strength=1.0, max_blur=7):
    """Depth-of-field ringan: blur latar belakang/depan berdasarkan selisih jarak ke fokus."""
    H, W = img.shape[:2]
    d = cv2.resize(depth_small, (W, H), interpolation=cv2.INTER_LINEAR)
    coc = np.clip(np.abs(d - focus) / max(focus, 0.5) * strength, 0, 1)
    coc = cv2.GaussianBlur(coc, (0, 0), 6)
    b1 = cv2.GaussianBlur(img, (0, 0), max_blur * 0.45)
    b2 = cv2.GaussianBlur(img, (0, 0), max_blur)
    c = coc[..., None]
    out = np.where(c < 0.5, img * (1 - c * 2) + b1 * (c * 2), b1 * (2 - c * 2) + b2 * (c * 2 - 1))
    return np.clip(out, 0, 255).astype(np.uint8)
