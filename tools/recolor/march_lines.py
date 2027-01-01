"""DEON March-F Shorty 1-8x24 reticle: no red ring, one more red mark on the left, right and bottom arm, black lines touch the red.

Usage: python march_lines.py <March-F Shorty bundle from the game files> <output bundle>
The new marks are copies of each arm's last mark (0.050), one mark spacing (0.025) further out. The red arms run to the
new marks, and the four black lines start where the red ends. The three thick lines begin at the edge of the 8x view, so at
a lower zoom they frame what 8x will show and at 8x they are just out of view; they also get thinner while zooming in, and
the thin lines run out to them. The mesh has one blend shape that the game drives with
the field of view (0 = 8x, full = 1x); every edit is made for both ends. 24 of the ring's vertices are reused, the other
ones stay unused, so the vertex layout does not change.
"""
import struct
import sys

import numpy as np
import UnityPy

STEP, TIP = 0.025, 0.075
MIL = 61.0  # mil per mesh unit in this scope
THICK_START = 25.94 / MIL  # 97% of the radius of the 8x view (3.06 degrees), inside the dark ring
THICK_8X, THICK_1X = 0.767 / MIL, 1.84 / MIL  # full thickness; about 4, 6 and 8 px at 1x, 2x and 4x on a 1440p screen
STRIDE0, COLOR_STRIDE = 40, 12  # stream 0: position, normal, tangent; stream 1: colour, uv

env = UnityPy.load(sys.argv[1])
obj = next(o for o in env.objects if o.type.name == "Mesh" and o.peek_name() == "scope_30mm_march_f_shorty_1_8x24_mark")
t = obj.read_typetree()
vd, sub = t["m_VertexData"], t["m_SubMeshes"]
n = vd["m_VertexCount"]
data = bytearray(vd["m_DataSize"])
assert len(sub) == 1 and t["m_IndexFormat"] == 0 and len(data) == n * (STRIDE0 + COLOR_STRIDE)
pos = np.array([struct.unpack_from("<3f", data, i * STRIDE0) for i in range(n)])
red = np.array([data[n * STRIDE0 + i * COLOR_STRIDE] > 0 for i in range(n)])
idx = np.frombuffer(bytes(t["m_IndexBuffer"]), "<u2")[: sub[0]["indexCount"]].reshape(-1, 3)
deltas = {d["index"]: d for d in t["m_Shapes"]["vertices"]}
delta = np.array([[deltas[i]["vertex"][c] if i in deltas else 0.0 for c in "xyz"] for i in range(n)])
full = pos + delta

# connected pieces of the mesh
parent = list(range(n))
def find(a):
    while parent[a] != a:
        a = parent[a]
    return a
for a, b, c in idx:
    parent[find(a)] = find(b)
    parent[find(b)] = find(c)
pieces = {}
for i in range(n):
    pieces.setdefault(find(i), []).append(i)
rad = np.hypot(pos[:, 0], pos[:, 1])
ring = np.zeros(n, bool)  # whole red pieces at the ring's radius; the arms' ends touch it but reach the centre
for g in pieces.values():
    if red[g[0]] and len(g) > 4 and rad[g].min() > 0.0715 and rad[g].max() < 0.0785:
        ring[g] = True
assert ring.sum() == 104, ring.sum()
free = np.where(ring)[0]


def move(i, axis, at8, at1):
    """Put vertex i at the given place along one axis, for 8x and for 1x."""
    pos[i, axis], full[i, axis] = at8, at1


bars = [np.array(g) for g in pieces.values() if red[g[0]] and not ring[g[0]]]
black = [np.array(g) for g in pieces.values() if not red[g[0]]]

tris, used, ends = [], 0, {}
for axis in (0, 1):
    arm = max(bars, key=lambda g: np.ptp(pos[g, axis]))
    print("arm", "xy"[axis], "8x", pos[arm, axis].min(), pos[arm, axis].max(), "->", TIP)
    for sign in (-1, 1):
        ends[axis, sign] = (TIP, TIP)
        for i in arm[pos[arm, axis] * sign > 0]:
            move(i, axis, sign * TIP, sign * TIP)
        last = [g for g in bars if g is not arm and abs(pos[g, axis].mean() * sign - 2 * STEP) < 0.004 and abs(pos[g, 1 - axis].mean()) < 0.004]
        if not last:
            assert (axis, sign) == (1, 1)  # only the top arm has no marks
            continue
        assert len(last) == 1 and len(last[0]) == 4, last
        new = dict(zip(last[0].tolist(), free[used : used + 4].tolist()))
        used += 4
        for a, b in new.items():
            data[b * STRIDE0 : (b + 1) * STRIDE0] = data[a * STRIDE0 : (a + 1) * STRIDE0]
            ca, cb = n * STRIDE0 + a * COLOR_STRIDE, n * STRIDE0 + b * COLOR_STRIDE
            data[cb : cb + COLOR_STRIDE] = data[ca : ca + COLOR_STRIDE]
            pos[b], full[b] = pos[a], full[a]
            move(b, axis, pos[a, axis] + sign * STEP, full[a, axis] + sign * STEP)
            for k in ("normal", "tangent"):
                deltas[b][k] = dict(deltas[a][k])
        tris += [[new[i] for i in f] for f in idx.tolist() if f[0] in new]
        m = np.array(list(new.values()))
        ends[axis, sign] = tuple((p[m, axis] * sign).max() for p in (pos, full))
assert used == 12 and len(tris) == 6, (used, len(tris))

moved = 0
for (axis, sign), (at8, at1) in ends.items():
    for g in black:
        for i in g:
            if 0.077 < pos[i, axis] * sign < 0.079 and abs(pos[i, 1 - axis]) < 0.002:
                move(i, axis, sign * at8, sign * at1)
                moved += 1
assert moved == 8, moved

# thick lines: the same boxes on free vertices, because only the ring's vertices can also change with the zoom
old_thick, bars3 = np.zeros(n, bool), 0
for g in black:
    axis = int(np.argmax(np.ptp(pos[g], axis=0)))
    if np.ptp(pos[g, axis]) < 1 or np.ptp(pos[g, 1 - axis]) < 0.02:
        continue
    sign = 1 if pos[g, axis].mean() > 0 else -1
    inner = (pos[g, axis] * sign).min()
    new = dict(zip(g.tolist(), free[used : used + 4].tolist()))
    used, bars3 = used + 4, bars3 + 1
    old_thick[g] = True
    for a, b in new.items():
        data[b * STRIDE0 : (b + 1) * STRIDE0] = data[a * STRIDE0 : (a + 1) * STRIDE0]
        ca, cb = n * STRIDE0 + a * COLOR_STRIDE, n * STRIDE0 + b * COLOR_STRIDE
        data[cb : cb + COLOR_STRIDE] = data[ca : ca + COLOR_STRIDE]
        pos[b], full[b] = pos[a], full[a]
        if abs(pos[a, axis] * sign - inner) < 1e-4:
            move(b, axis, sign * THICK_START, sign * THICK_START)
        side = 1 if pos[a, 1 - axis] > 0 else -1
        move(b, 1 - axis, side * THICK_8X / 2, side * THICK_1X / 2)
        for k in ("normal", "tangent"):
            deltas[b][k] = dict.fromkeys(deltas[b][k], 0.0)
    tris += [[new[i] for i in f] for f in idx.tolist() if f[0] in new]
    ends3 = [i for h in black for i in h if abs(pos[i, axis] * sign - inner) < 0.002 and abs(pos[i, 1 - axis]) < 0.002 and not old_thick[i]]
    assert len(ends3) == 2, ends3  # the thin line that ended where the thick one began
    for i in ends3:
        move(i, axis, sign * THICK_START, sign * THICK_START)
assert bars3 == 3 and used == 24, (bars3, used)

for i in range(n):
    struct.pack_into("<3f", data, i * STRIDE0, *pos[i])
    d = full[i] - pos[i]
    if i in deltas:
        deltas[i]["vertex"] = dict(zip("xyz", map(float, d)))
    else:
        assert np.abs(d).max() < 1e-7, i
faces = np.vstack([idx[~(ring | old_thick)[idx].any(axis=1)], np.array(tris)]).astype("<u2")
raw = faces.tobytes()
t["m_IndexBuffer"] = list(raw) if isinstance(t["m_IndexBuffer"], list) else raw
sub[0]["indexCount"] = int(faces.size)
vd["m_DataSize"] = bytes(data)
obj.save_typetree(t)
with open(sys.argv[2], "wb") as f:
    f.write(env.file.save(packer="original"))
print(f"removed {ring[idx].all(axis=1).sum()} triangles, added {len(tris)}, moved {moved} black line corners, ends {ends}")
