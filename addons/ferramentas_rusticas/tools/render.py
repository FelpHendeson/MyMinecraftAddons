"""Renderizador simples (numpy + Pillow) para conferir os modelos sem Blockbench.

Lê a geometria Bedrock (.geo.json) e animações, converte para o mesmo espaço que o
Blockbench usa (X espelhado, rotações X/Y invertidas, ordem ZYX) e rasteriza.
"""
import math
import numpy as np
from PIL import Image

FACES = {
    # nome: (cantos usando índices 0/1 por eixo), normal
    "north": ([(1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)], (0, 0, -1)),
    "south": ([(0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)], (0, 0, 1)),
    "west": ([(0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)], (-1, 0, 0)),
    "east": ([(1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)], (1, 0, 0)),
    "up": ([(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)], (0, 1, 0)),
    "down": ([(0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0)], (0, -1, 0)),
}


def rot_matrix(deg):
    x, y, z = [math.radians(a) for a in deg]
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return rz @ ry @ rx


def mat4(r=None, t=(0, 0, 0), s=1.0):
    m = np.eye(4)
    if r is not None:
        m[:3, :3] = r
    m[:3, :3] *= s
    m[:3, 3] = t
    return m


def bed_vec(v):
    return np.array([-v[0], v[1], v[2]], dtype=float)


def bed_rot(r):
    return [-r[0], -r[1], r[2]]


def bone_world_matrices(bones, anims):
    """anims: {bone_name_lower: {"position":[], "rotation":[], "scale":x}} em valores Bedrock."""
    by_name = {b["name"].lower(): b for b in bones}
    cache = {}

    def world(name):
        name = name.lower()
        if name in cache:
            return cache[name]
        b = by_name[name]
        piv = bed_vec(b.get("pivot", [0, 0, 0]))
        rest = bed_rot(b.get("rotation", [0, 0, 0]))
        a = anims.get(name, {})
        apos = bed_vec(a.get("position", [0, 0, 0]))
        arot = bed_rot(a.get("rotation", [0, 0, 0]))
        sc = a.get("scale", 1.0)
        rot = rot_matrix([rest[i] + arot[i] for i in range(3)])
        parent = b.get("parent")
        if parent:
            pw = world(parent)[0]
            ppiv = bed_vec(by_name[parent.lower()].get("pivot", [0, 0, 0]))
        else:
            pw = np.eye(4)
            ppiv = np.zeros(3)
        local = mat4(t=piv - ppiv + apos) @ mat4(rot, s=sc)
        m = pw @ local
        cache[name] = (m, piv)
        return cache[name]

    out = {}
    for b in bones:
        m, piv = world(b["name"])
        out[b["name"].lower()] = m @ mat4(t=-piv)
    return out


def geo_quads(geo, anims, texture, only_bones=None, extra=None):
    g = geo["minecraft:geometry"][0]
    tw, th = g["description"]["texture_width"], g["description"]["texture_height"]
    mats = bone_world_matrices(g["bones"], anims)
    quads = []
    for b in g["bones"]:
        if only_bones and b["name"].lower() not in only_bones:
            continue
        m = mats[b["name"].lower()]
        for cube in b.get("cubes", []):
            o, s = cube["origin"], cube["size"]
            fr = np.array([-(o[0] + s[0]), o[1], o[2]])
            sz = np.array(s, dtype=float)
            for fname, (corners, normal) in FACES.items():
                uvdef = cube["uv"]
                if isinstance(uvdef, list):
                    continue  # só suportamos uv por face aqui
                # Blockbench espelha X: east/west trocam
                src = {"east": "west", "west": "east"}.get(fname, fname)
                f = uvdef.get(src)
                if not f:
                    continue
                pts = []
                for cc in corners:
                    p = fr + sz * np.array(cc)
                    pts.append((m @ np.append(p, 1))[:3])
                u, v = f["uv"]
                uw, vh = f["uv_size"]
                uvs = [(u, v), (u + uw, v), (u + uw, v + vh), (u, v + vh)]
                uvs = [(a / tw, bb / th) for a, bb in uvs]
                quads.append((np.array(pts), uvs, texture))
    if extra:
        quads += extra
    return quads


def render(quads, view, size, ortho_scale=None, fov=70.0, bg=(0, 0, 0, 0), light=(0.4, 0.8, -0.5), ss=1,
           outline=None):
    """view: matriz 4x4 mundo->câmera (câmera olhando para -Z)."""
    W, H = size[0] * ss, size[1] * ss
    color = np.zeros((H, W, 4), dtype=float)
    color[:] = bg
    zbuf = np.full((H, W), np.inf)
    ld = np.array(light, dtype=float)
    ld /= np.linalg.norm(ld)
    for pts, uvs, tex in quads:
        cam = (view @ np.c_[pts, np.ones(4)].T).T[:, :3]
        n = -np.cross(cam[1] - cam[0], cam[2] - cam[1])
        nn = np.linalg.norm(n)
        if nn < 1e-9:
            continue
        n /= nn
        wn = -np.cross(pts[1] - pts[0], pts[2] - pts[1])
        wn /= np.linalg.norm(wn) + 1e-9
        shade = 0.55 + 0.45 * max(0.0, float(np.dot(wn, ld)))
        if ortho_scale:
            sx = cam[:, 0] * ortho_scale * ss + W / 2
            sy = -cam[:, 1] * ortho_scale * ss + H / 2
            depth = -cam[:, 2]
            if np.dot(n, [0, 0, 1]) <= 0:
                continue
        else:
            if np.any(cam[:, 2] > -0.5):
                continue
            f = (H / 2) / math.tan(math.radians(fov) / 2)
            sx = cam[:, 0] / -cam[:, 2] * f + W / 2
            sy = -cam[:, 1] / -cam[:, 2] * f + H / 2
            depth = -cam[:, 2]
            if np.dot(n, -cam[0]) <= 0:
                continue
        tarr = tex
        th_, tw_ = tarr.shape[:2]
        for tri in ((0, 1, 2), (0, 2, 3)):
            xs, ys = sx[list(tri)], sy[list(tri)]
            x0, x1 = int(max(0, math.floor(xs.min()))), int(min(W - 1, math.ceil(xs.max())))
            y0, y1 = int(max(0, math.floor(ys.min()))), int(min(H - 1, math.ceil(ys.max())))
            if x0 > x1 or y0 > y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            (ax, bx, cx), (ay, by, cy) = xs, ys
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-9:
                continue
            w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / den
            w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / den
            w2 = 1 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any():
                continue
            d = depth[list(tri)]
            if ortho_scale:
                z = w0 * d[0] + w1 * d[1] + w2 * d[2]
                pw = np.stack([w0, w1, w2])
            else:
                iz = w0 / d[0] + w1 / d[1] + w2 / d[2]
                z = 1 / iz
                pw = np.stack([w0 / d[0], w1 / d[1], w2 / d[2]]) * z
            uv = np.array([uvs[i] for i in tri])
            u = pw[0] * uv[0, 0] + pw[1] * uv[1, 0] + pw[2] * uv[2, 0]
            v = pw[0] * uv[0, 1] + pw[1] * uv[1, 1] + pw[2] * uv[2, 1]
            ti = np.clip((u * tw_).astype(int), 0, tw_ - 1)
            tj = np.clip((v * th_).astype(int), 0, th_ - 1)
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            mask = inside & (z < sub)
            texel = tarr[tj, ti]
            mask &= texel[..., 3] > 0.5
            col = texel.copy()
            col[..., :3] *= shade
            region = color[y0:y1 + 1, x0:x1 + 1]
            region[mask] = col[mask]
            sub[mask] = z[mask]
    img = Image.fromarray((np.clip(color, 0, 1) * 255).astype(np.uint8), "RGBA")
    if ss > 1:
        img = img.resize(size, Image.LANCZOS)
    return img


def look_at(eye, target, up=(0, 1, 0)):
    eye, target, up = [np.array(a, dtype=float) for a in (eye, target, up)]
    f = target - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    m = np.eye(4)
    m[0, :3], m[1, :3], m[2, :3] = r, u, -f
    m[:3, 3] = -m[:3, :3] @ eye
    return m
