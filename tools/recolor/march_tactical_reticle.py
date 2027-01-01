"""March Tactical 3-24x42 FFP as 1.5-24x: new 3D reticle, in true mils at every zoom.

Usage: python march_tactical_reticle.py <March Tactical bundle from the game files> <output bundle>
Layout of the S&B PM II 5-25x56 reticle with a red cross and black lines to the edge. Every shape is a box given at 24x and at
1.5x. The mesh holds the 24x shape, its one blend shape the way to 1.5x; the game drives it with the field of view
(0 = 24x, 100 = 1.5x), so lines keep their thickness on screen.
"""
import sys

import numpy as np
import UnityPy
from PIL import Image, ImageDraw, ImageFont

F24, F15 = 1.0417, 16.6667  # MinMaxFov.y and 25.0/1.5 of the item in SPT 4.1.7
R = 468.0  # lens radius in screen pixels at 1440p
UNIT = 0.001 * 0.5 / (0.00015 * 0.1)  # mesh units per mil: _aimModule _position.z / (_scale * 0.1)
RED, BLK = (255, 0, 0), (0, 0, 0)
# Outer end of the corner marks, as a part of the field of view's radius. In the game (1440p) that radius is 488 px, and the dark ring
# of the eye relief starts at about 440 px and reaches half brightness at 462 px
RIM = 460 / 488


def pxmil(f):
    """Screen pixels per mil at field of view f."""
    return R / (np.tan(np.radians(f / 2)) * 1000)


LINE = [1.0 / pxmil(F24), 1.0 / pxmil(F15)]  # half the thickness of a 2 px line at both ends


def shapes(red=5, edge=165., outer=.5, rim=RIM):   # the red cross ends at `red` mil at every zoom, so it never slides over the black
    B = []; fine = LINE[0] * .8
    def box(col, a, b=None): B.append((col, tuple(a), tuple(b or a)))
    def arm(axis, sign, a, b, lo, hi):   # box along an arm: a..b from the center, lo..hi across it (+ = up or right)
        p, q = sorted((sign * a, sign * b)); return (p, q, lo, hi) if axis == 0 else (lo, hi, p, q)
    def tick(col, axis, sign, m, lo, hi, t24, t15): box(col, arm(axis, sign, m - t24, m + t24, lo, hi), arm(axis, sign, m - t15, m + t15, lo, hi))
    def num(txt, x, y, h, left=False, vert=False):
        f = ImageFont.truetype("arial.ttf", 44); b = f.getbbox(txt); im = Image.new("L", (b[2] - b[0], b[3] - b[1])); ImageDraw.Draw(im).text((-b[0], -b[1]), txt, font=f, fill=255); s = h / 32
        if vert: im = im.rotate(90, expand=True)
        a = np.asarray(im) > 127; x0 = x if left else x - a.shape[1] / 2 * s
        for r in range(a.shape[0]):
            e = np.flatnonzero(np.diff(np.r_[0, a[r].astype(int), 0]))
            for p, q in zip(e[::2], e[1::2]): box(BLK, (x0 + p * s, x0 + q * s, y + (a.shape[0] / 2 - r - 1) * s, y + (a.shape[0] / 2 - r) * s))
    thick = (.085 * outer, 1.5 / pxmil(F15))   # outer side lines; outer = 1 is the PM II's thickness
    for sign in (1, -1):                                              # sides: marks 2-5, dotted boxes 4-5, thick from 5 to the edge
        box(BLK, arm(0, sign, 5, edge, -thick[0], thick[0]), arm(0, sign, 5, edge, -thick[1], thick[1]))
        for i in range(20, 51):
            m = i / 10; lo, hi = (-.2, .2) if i % 10 == 0 else (0, .14) if i % 5 == 0 else (0, .09) if i % 2 == 0 else (0, .05); tick(RED if m < red else BLK, 0, sign, m, lo, hi, fine if i % 10 else LINE[0], .04)
        box(BLK, arm(0, sign, 5 - .02, 5 + .02, -.5, .5))
        for i in range(0, 11):
            for y in (-.5, -.4, -.3, -.2, .2, .3, .4, .5):
                if abs(y) == .5 or i % 2 == 0: box(BLK, arm(0, sign, 4 + i / 10 - .013, 4 + i / 10 + .013, y - .013, y + .013))
        for m in range(6, 11): tick(BLK, 0, sign, m, -.2, .2, .05 * outer, .1)
        for m in (15, 20, 25, 30, 40, 50, 60, 80, 100, 120): tick(BLK, 0, sign, m, *((-.8, .8) if m % 10 == 0 and m < 50 else (-.45, .45) if m < 50 else (-1.5, 1.5)), .06 * outer, LINE[1])
        for m, h in ((2, .15), (4, .15), (6, .24), (8, .24), (10, .5), (20, 1.), (30, 1.3), (40, 1.6)): num(str(m), sign * m, -(.24 if m < 6 else .28 if m < 10 else .3 if m == 10 else .95) - h * .65, h)
    box(BLK, arm(1, -1, red, edge, -LINE[0], LINE[0]), arm(1, -1, red, edge, -LINE[1], LINE[1]))   # bottom
    for i in range(20, 51): tick(RED if i < red * 10 else BLK, 1, -1, i / 10, *((-.2, .2) if i % 10 == 0 else (-.13, .13) if i % 5 == 0 else (0, .08) if i % 2 == 0 else (0, .05)), fine if i % 10 else LINE[0], .04)
    for i in range(11, 41): tick(BLK, 1, -1, i / 2, *((-.45, .45) if i % 10 == 0 else (-.2, .2) if i % 2 == 0 else (-.12, .12)), LINE[0], .1)
    for m in (25, 30, 35, 40, 50, 60, 80, 100, 120): tick(BLK, 1, -1, m, *((-.8, .8) if m % 10 == 0 and m < 50 else (-.45, .45) if m < 50 else (-1.5, 1.5)), .04, LINE[1])
    for m, h in ((2, .15), (4, .15), (6, .24), (8, .24), (10, .4), (20, 1.), (30, 1.3), (40, 1.6)): num(str(m), .28 if m < 10 else .6 if m == 10 else 1.1, -m, h, True)
    num("2", .28, 2, .15, True)
    X, Y = -4.5, -2.                                                   # distance chart: 1.0 m high / 0.5 m wide at # x 100 m
    box(BLK, (X - .75, X + 2.55, Y - .02, Y + .02)); box(BLK, (X - .015, X + .015, Y - 5, Y)); num("top line to # = 1.0 m, side line to # = 0.5 m, at # x 100 m", X + .9, Y + .16, .11)
    for n in range(2, 16):
        y, w = Y - 10 / n, 5 / n; s = -1 if n > 6 and n % 2 else 1; a, b = sorted((X, X + s * w)); box(BLK, (a, b, y - .013, y + .013)); h = .2 if n < 6 else .1
        num("#%d" % n, X + w + .07 if s > 0 else X - w - (.22 if n < 10 else .29), y, h, True)
    for z in (24, 20, 15, 12, 10, 8, 6):                      # corner marks: the edge of the view at that zoom, down to the right
        k = 24 / z; l, t = .5 * k, .055 * k; c = np.tan(np.radians(24.5 / z / 2)) * 1000 * rim / 2 ** .5 - t / 2; box(BLK, (c - l, c, -c - t, -c + t)); box(BLK, (c - 2 * t, c, -c, -c + l)); num("%dx" % z, c - l * .5, -c + l * 1.35, .27 * k)
    for axis in (0, 1):                                                # red cross: dashed center, then a line to `red`; the marks past 2 on the other arms are above
        for sign in (1, -1):
            for i in range(3): box(RED, arm(axis, sign, i * .2 - (.05 if i == 0 else 0), i * .2 + .1, -LINE[0], LINE[0]), arm(axis, sign, i * .2, i * .2 + .2, -LINE[1], LINE[1]))
            box(RED, arm(axis, sign, .5, red, -LINE[0], LINE[0]), arm(axis, sign, .5, red, -LINE[1] * 1.2, LINE[1] * 1.2))
            for i in range(5, 20): tick(RED, axis, sign, i / 10, *((-.2, .2) if i % 10 == 0 else (0, .12) if i % 5 == 0 else (0, .08) if i % 2 == 0 else (0, .05)), fine, .04)
    for i in range(20, red * 10 + 1): tick(RED, 1, 1, i / 10, *((-.2, .2) if i % 10 == 0 else (-.13, .13) if i % 5 == 0 else (0, .08) if i % 2 == 0 else (0, .05)), fine if i % 10 else LINE[0], .04)
    return B


def main(src, out):
    env = UnityPy.load(src)
    obj = next(o for o in env.objects if o.type.name == "Mesh" and o.peek_name() == "March Tactical 3-24x42 Mark")
    ret_ref = next(t for t in (o.read_typetree() for o in env.objects if o.type.name == "MonoBehaviour") if "Reticle" in t)["Reticle"]["m_PathID"]
    aim = next(o.read_typetree() for o in env.objects if o.path_id == ret_ref)
    r = aim["Rotation"]
    assert (round(r["x"]), round(r["y"]), round(r["z"])) == (180, 0, 270), r  # with this rotation: mesh x = up, mesh y = right
    assert abs(aim["Position"]["z"] - 0.5) < 1e-6 and abs(aim["Scale"] - 0.00015) < 1e-9
    t = obj.read_typetree()
    vd, sub, shp = t["m_VertexData"], t["m_SubMeshes"], t["m_Shapes"]
    assert len(sub) == 1 and t["m_IndexFormat"] == 0 and len(shp["shapes"]) == 1 and vd["m_DataSize"].__len__() == vd["m_VertexCount"] * 52

    boxes = shapes()
    n = 4 * len(boxes)
    assert n < 65536
    corners = lambda b: np.array([(b[2], b[0]), (b[2], b[1]), (b[3], b[1]), (b[3], b[0])]) * UNIT  # (up, right) = (x, y)
    p24 = np.vstack([corners(b) for _, b, _ in boxes])
    p15 = np.vstack([corners(b) for _, _, b in boxes])
    s0 = np.zeros((n, 10), "<f4")  # position, normal, tangent
    s0[:, :2] = p24
    s0[:, 5], s0[:, 6], s0[:, 9] = 1, -1, -1
    s1 = np.zeros(n, np.dtype([("c", "u1", 4), ("uv", "<f4", 2)]))
    s1["c"] = np.repeat([(*c, 255) for c, _, _ in boxes], 4, axis=0)
    s1["uv"] = 0.5
    quad = np.array([[0, 1, 2], [0, 2, 3]])
    e1, e2 = p24[1] - p24[0], p24[2] - p24[0]
    if e1[0] * e2[1] - e1[1] * e2[0] < 0:  # the original faces are all counter-clockwise
        quad = quad[:, ::-1]
    idx = (np.arange(len(boxes))[:, None, None] * 4 + quad).reshape(-1).astype("<u2")
    raw = idx.tobytes()
    vd["m_VertexCount"], vd["m_DataSize"] = n, s0.tobytes() + s1.tobytes()
    t["m_IndexBuffer"] = list(raw) if isinstance(t["m_IndexBuffer"], list) else raw
    ext = np.abs(np.vstack([p24, p15])).max(0)
    box = {"m_Center": {"x": 0.0, "y": 0.0, "z": 0.0}, "m_Extent": {"x": float(ext[0]), "y": float(ext[1]), "z": 0.01}}
    sub[0].update(indexCount=len(idx), vertexCount=n, localAABB=box)
    t["m_LocalAABB"] = box
    zero = {"x": 0.0, "y": 0.0, "z": 0.0}
    d = p15 - p24
    moved = np.where(np.abs(d).max(1) > 1e-6)[0]
    shp["vertices"] = [{"vertex": {"x": float(d[i, 0]), "y": float(d[i, 1]), "z": 0.0}, "normal": zero, "tangent": zero, "index": int(i)} for i in moved]
    shp["shapes"][0].update(firstVertex=0, vertexCount=len(moved), hasNormals=False, hasTangents=False)
    obj.save_typetree(t)
    with open(out, "wb") as f:
        f.write(env.file.save(packer="original"))
    print(f"ok: {len(boxes)} boxes, {n} vertices, {len(moved)} move with the zoom")


if __name__ == "__main__":
    main(*sys.argv[1:3])
