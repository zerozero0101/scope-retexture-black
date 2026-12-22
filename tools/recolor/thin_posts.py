"""Halve the thickness of the Razor HD reticle's three thick posts (left, right, bottom).

Run after reticle_swap.py. Usage: python thin_posts.py <input bundle> <output bundle> [preview.png]
The posts are ~6.2 px wide (sum of alpha / full alpha); they become ~3.1 px, centred on the thin line.
Only the alpha of the DXT5 blocks under the posts is rewritten, by hand, so the values are exact and
the hash marks, thin lines and red dot stay bit-identical.
"""
import sys

import numpy as np
import UnityPy
from PIL import Image

SIDE, CORE = 140, 210  # DXT5 alpha endpoints; with a0 < a1 the palette also has an exact 0 (index 6)

env = UnityPy.load(sys.argv[1])
obj = next(o for o in env.objects if o.type.name == "Texture2D" and o.read_typetree()["m_Name"].endswith("_mark"))
tree = obj.read_typetree()
before = np.asarray(obj.read().image.convert("RGBA")).astype(int)[..., 3]
H, W = before.shape
idx = np.full((H, W), -1)  # palette index per pixel, -1 = not ours

# (view of the image with "across the post" first, positions along the post, first line across)
for a, i, along, lo in ((before, idx, np.r_[0:384, 640:1024], 509), (before.T, idx.T, np.r_[680:1024], 508)):
    top = lo // 4 * 4
    for p in along:
        post, thin = a[lo + 1, p] > 150, a[lo + 3, p] > 100
        i[top:top + 12, p] = 6
        if thin or post:
            i[lo + 3:lo + 5, p] = 1
        if post:
            i[lo + 2, p] = i[lo + 5, p] = 0

o = np.frombuffer(bytes(tree["image data"]), np.uint8).reshape(H // 4, W // 4, 16).copy()
sidx = idx[::-1].reshape(H // 4, 4, W // 4, 4).transpose(0, 2, 1, 3).reshape(H // 4, W // 4, 16)  # stored bottom-up
n = 0
for y, x in zip(*np.where((sidx >= 0).any(axis=2))):
    s = sidx[y, x]
    assert (s >= 0).all(), (y, x)
    bits = sum(int(v) << (3 * k) for k, v in enumerate(s))
    o[y, x, :8] = np.frombuffer(bytes([SIDE, CORE]) + bits.to_bytes(6, "little"), np.uint8)
    n += 1
tree["image data"] = o.tobytes()
obj.save_typetree(tree)
with open(sys.argv[2], "wb") as f:
    f.write(env.file.save(packer="original"))

r = UnityPy.load(sys.argv[2])
c = np.asarray(next(x for x in r.objects if x.path_id == obj.path_id).read().image.convert("RGBA")).astype(int)
a = c[..., 3]
print(n, "blocks rewritten")
for name, now, was in (("left", a[505:520, 100], before[505:520, 100]), ("right", a[505:520, 900], before[505:520, 900]), ("bottom", a[900, 504:520], before[900, 504:520])):
    print(name, "thickness ratio %.2f" % (now.sum() / was.sum()), now)
mine = idx >= 0
print("everything else identical:", bool((a[~mine] == before[~mine]).all()), "| post colour max", c[mine][:, :3].max())
if len(sys.argv) > 3:
    s = np.hstack([before[380:800, 300:724], a[380:800, 300:724]])
    Image.fromarray((255 - s).clip(0, 255).astype(np.uint8)).resize((1696, 840), 0).save(sys.argv[3])
