"""EOTech Vudu 1-6x24 reticle: remove the outer circle (and its four thick marks), add three black lines.

Usage: python vudu_lines.py <Vudu bundle from the game files> <output bundle>
The black lines run from outside the view to GAP_PX before the left, right and bottom arm of the red crosshair.
The mesh has one blend shape that the game drives with the field of view (0 = 6x, 100 = 1x) to keep the red
lines equally thick on screen; the black lines get the same thickness rule, and a constant gap on screen.
12 of the circle's vertices are reused, the other ones stay unused, so the vertex layout does not change.
"""
import math
import struct
import sys

import numpy as np
import UnityPy

GAP_PX, LENS_PX = 9, 1070  # gap in screen pixels at a lens diameter of LENS_PX
FOV_1X, FOV_6X = 24.0, 3.2
UNITS = 0.5 / (0.0002 * 0.1)  # _aimModule: _position.z / (_scale * 0.1); same values as on 4.1, where the 0.1 comes from
OUTER = 9000.0  # past the lens edge at 1x (5314)
STRIDE0, COLOR_STRIDE = 40, 12  # stream 0: position, normal, tangent; stream 1: colour, uv

env = UnityPy.load(sys.argv[1])
obj = next(o for o in env.objects if o.type.name == "Mesh" and o.read_typetree()["m_Name"] == "Crosshair_blendmesh")
t = obj.read_typetree()
vd, sub = t["m_VertexData"], t["m_SubMeshes"]
n = vd["m_VertexCount"]
data = bytearray(vd["m_DataSize"])
assert len(sub) == 1 and t["m_IndexFormat"] == 0 and len(data) == n * (STRIDE0 + COLOR_STRIDE)
pos = np.array([struct.unpack_from("<3f", data, i * STRIDE0) for i in range(n)])
idx = np.frombuffer(bytes(t["m_IndexBuffer"]), "<u2")[: sub[0]["indexCount"]].reshape(-1, 3)
deltas = {d["index"]: d for d in t["m_Shapes"]["vertices"]}
delta = np.array([[deltas[i]["vertex"][c] for c in "xyz"] for i in range(n)])

circle = np.hypot(pos[:, 0], pos[:, 1]) > 900
free = np.where(circle)[0][:12]
keep = idx[~circle[idx].any(axis=1)]
assert not (circle[idx].any(axis=1) ^ circle[idx].all(axis=1)).any()

px = lambda fov: 2 * math.tan(math.radians(fov / 2)) * UNITS / LENS_PX  # mesh units per screen pixel
full = pos + delta
# the game draws the mesh with OpticSettings._aimModule._rotation (SPT 5); x = 180 turns it upside down, so "down" on screen is +y here
rot = next(r["_aimModule"]["_rotation"] for r in (o.read_typetree() for o in env.objects if o.type.name == "MonoBehaviour") if "_aimModule" in r)
assert (round(rot["x"]), round(rot["y"]), round(rot["z"])) == (180, 0, 0), rot
DOWN = 1
tris, v = [], 0
for axis, sign in ((0, -1), (0, 1), (1, DOWN)):  # left, right, bottom
    across = 1 - axis
    arm = ~circle & (pos[:, axis] * sign > 16) & (np.abs(pos[:, across]) < 12)
    # the arm's long bar: its smallest offsets from the axis, at 6x and at 1x
    lo, hi = arm & (pos[:, across] < 0) & (pos[:, across] > -5), arm & (pos[:, across] > 0) & (pos[:, across] < 5)
    edge = [(p[lo, across].mean(), p[hi, across].mean()) for p in (pos, full)]
    tip = [(p[arm, axis] * sign).max() for p in (pos, full)]
    start = [tip[0] + GAP_PX * px(FOV_6X), tip[1] + GAP_PX * px(FOV_1X)]
    z = pos[arm, 2].mean()
    quad = []
    for along, side in ((0, 0), (1, 0), (1, 1), (0, 1)):
        p = [np.array([0.0, 0.0, z]) for _ in range(2)]
        for w in range(2):
            p[w][axis] = sign * (OUTER if along else start[w])
            p[w][across] = edge[w][side]
        i = int(free[v]); v += 1
        struct.pack_into("<3f", data, i * STRIDE0, *p[0])
        data[n * STRIDE0 + i * COLOR_STRIDE : n * STRIDE0 + i * COLOR_STRIDE + 4] = bytes([0, 0, 0, 255])
        d = deltas[i]
        d["vertex"] = dict(zip("xyz", map(float, p[1] - p[0])))
        d["normal"] = d["tangent"] = {"x": 0.0, "y": 0.0, "z": 0.0}
        quad.append((i, p[0]))
    (a, pa), (b, pb), (c, pc), (e, _) = quad
    ccw = np.cross(pb - pa, pc - pa)[2] > 0  # the original faces are all counter-clockwise
    tris += [(a, b, c), (a, c, e)] if ccw else [(a, c, b), (a, e, c)]

new = np.vstack([keep, np.array(tris)]).astype("<u2")
raw = new.tobytes()
t["m_IndexBuffer"] = list(raw) if isinstance(t["m_IndexBuffer"], list) else raw
sub[0]["indexCount"] = int(new.size)
box = {"m_Center": {"x": 0.0, "y": 0.0, "z": 0.0}, "m_Extent": {"x": OUTER, "y": OUTER, "z": 0.01}}
sub[0]["localAABB"] = t["m_LocalAABB"] = box
vd["m_DataSize"] = bytes(data)
obj.save_typetree(t)
with open(sys.argv[2], "wb") as f:
    f.write(env.file.save(packer="original"))
print(f"removed {len(idx) - len(keep)} triangles, added {len(tris)}")
