"""Tone down bright patches of an albedo without touching the darks.

Pixels above the median brightness (but below --keep-above, so white markings stay) are compressed: L' = med * (L/med)**k, with k chosen so the
p90/median ratio becomes --ratio (Vudu 1.48, BRAVO4 1.66, ACOG TA11 1.50). Hue/chroma ratios are kept.

Usage: python compress_highlights.py <src.bundle> <dst.bundle> --names a_diff,b_diff --ratio 1.6 [--preview dir]
"""
import argparse
import math
import os

import numpy as np
import UnityPy
from PIL import Image
from UnityPy.enums import TextureFormat

Y = np.array([0.2126, 0.7152, 0.0722])
ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--names", required=True)
ap.add_argument("--ratio", type=float, default=1.6)
ap.add_argument("--keep-above", type=float, default=0.42, help="leave pixels brighter than this (white markings/engravings) as they are")
ap.add_argument("--preview")
args = ap.parse_args()
names = [n for n in args.names.split(",") if n]

env = UnityPy.load(args.src)
done = set()
for obj in env.objects:
    if obj.type.name != "Texture2D":
        continue
    tex = obj.read()
    if tex.m_Name not in names:
        continue
    before = tex.image
    a = np.asarray(before.convert("RGBA")).astype(np.float64) / 255
    rgb, alpha = a[..., :3], a[..., 3]
    L = rgb @ Y
    vis = L > 0.02
    med = float(np.median(L[vis]))
    p90 = float(np.percentile(L[vis], 90))
    k = math.log(args.ratio) / math.log(p90 / med) if p90 / med > args.ratio else 1.0
    comp = np.where(L > med, med * (np.maximum(L, 1e-4) / med) ** k, L)
    t = np.clip((L - args.keep_above) / 0.12, 0, 1)
    keep = t * t * (3 - 2 * t)  # 0 below keep_above, 1 from keep_above+0.12: markings stay
    newL = comp * (1 - keep) + L * keep
    scale = newL / np.maximum(L, 1e-4)
    out = np.clip(rgb * scale[..., None], 0, 1)
    img = Image.fromarray((np.dstack([out, alpha]) * 255 + 0.5).astype(np.uint8), "RGBA")
    want = tex.m_MipCount
    tex.set_image(img, target_format=TextureFormat.BC7, mipmap_count=want)
    if want - tex.m_MipCount > 0:
        data = bytes(tex.image_data) + bytes(tex.image_data)[-16:] * (want - tex.m_MipCount)
        tex.image_data = data
        tex.m_CompleteImageSize = len(data)
        tex.m_MipCount = want
        tex.m_MipMap = True
    tex.save()
    nl = out @ Y
    print(f"{tex.m_Name}: median {med:.3f}, p90/median {p90 / med:.2f} -> {np.percentile(nl[vis], 90) / np.median(nl[vis]):.2f} (k={k:.2f})")
    done.add(tex.m_Name)
    if args.preview:
        os.makedirs(args.preview, exist_ok=True)
        w = min(1024, before.width)
        h = int(before.height * w / before.width)
        pv = Image.new("RGB", (w * 2, h))
        pv.paste(before.convert("RGB").resize((w, h)), (0, 0))
        pv.paste(img.convert("RGB").resize((w, h)), (w, 0))
        pv.save(os.path.join(args.preview, tex.m_Name + "_before_after.png"))
if set(names) - done:
    raise SystemExit(f"textures not found: {sorted(set(names) - done)}")
with open(args.dst, "wb") as f:
    f.write(env.file.save(packer="original"))
print("->", args.dst)
