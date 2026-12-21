"""Turn the tan (FDE/coyote) parts of albedo textures grey, leave everything else.

A soft mask picks tan pixels: warm hue (R >= G >= B, hue ~10-60 deg) and
relative saturation above --sat-lo..--sat-hi. Inside the mask the pixel is
replaced by a grey (optionally tinted) whose brightness comes from a power
curve L -> L**g, with g chosen so the median tan brightness lands on the
target. Pixels outside the mask (already grey/black parts, markings) keep
their original values. Alpha, normal and gloss maps are untouched.

Target brightness, one of:
  --target X            median of the recoloured tan region (0..1)
  --target-from-grey    median of the texture's own non-tan pixels (silencer:
                        "make the tan part match the grey part")
Tint (luminance-neutral multipliers), one of:
  --tint r,g,b
  --tint-from-grey      average colour of the texture's own non-tan pixels

Usage:
  python recolor_tan.py <src.bundle> <out.bundle> --names a_diff,b_diff [...] [--preview dir]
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
ap.add_argument("--names", required=True, help="comma list of Texture2D names to recolour")
ap.add_argument("--target", type=float, default=None)
ap.add_argument("--target-from-grey", action="store_true")
ap.add_argument("--tint", default=None)
ap.add_argument("--tint-from-grey", action="store_true")
ap.add_argument("--ref-spread", type=float, default=None,
                help="log(p90/p10) brightness spread of the reference texture; the tan region is reshaped to the same spread")
ap.add_argument("--hue-lo", default="2,10", help="hue ramp start,end in degrees; raise (e.g. 14,22) to keep red/orange markings")
ap.add_argument("--sat-lo", type=float, default=0.10)
ap.add_argument("--sat-hi", type=float, default=0.20)
ap.add_argument("--format", default="BC7", choices=["BC7", "DXT5", "keep"])
ap.add_argument("--preview", default=None)
args = ap.parse_args()
names = [n.strip() for n in args.names.split(",") if n.strip()]


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def tan_mask(rgb):
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # hue in degrees for the R-max case: 60 * (G-B)/(max-min)
    hue = 60.0 * (g - b) / np.maximum(mx - mn, 1e-4)
    warm = (r >= g - 0.004) & (g >= b - 0.004)
    h0, h1 = (float(x) for x in args.hue_lo.split(","))
    hue_w = smoothstep(h0, h1, hue) * (1 - smoothstep(55, 65, hue))
    return smoothstep(args.sat_lo, args.sat_hi, sat) * hue_w * warm * smoothstep(0.015, 0.04, mx)


def write_texture(tex, img, fmt):
    want = tex.m_MipCount
    tex.set_image(img, target_format=fmt, mipmap_count=want)
    missing = want - tex.m_MipCount
    if missing > 0 and fmt in (TextureFormat.DXT5, TextureFormat.DXT1, TextureFormat.BC7):
        block = 8 if fmt == TextureFormat.DXT1 else 16
        data = bytes(tex.image_data)
        data += data[-block:] * missing
        tex.image_data = data
        tex.m_CompleteImageSize = len(data)
        tex.m_MipCount = want
        tex.m_MipMap = True
    tex.save()


env = UnityPy.load(args.src)
done = set()
for obj in env.objects:
    if obj.type.name != "Texture2D":
        continue
    tex = obj.read()
    if tex.m_Name not in names:
        continue
    before = tex.image
    a = np.asarray(before.convert("RGBA")).astype(np.float64) / 255.0
    rgb, alpha = a[..., :3], a[..., 3]
    L = rgb @ Y
    m = tan_mask(rgb)
    tan_px, grey_px = m > 0.5, (m < 0.05) & (L > 0.02)
    med_tan = float(np.median(L[tan_px])) if tan_px.any() else 0.5

    if args.target_from_grey:
        target = float(np.median(L[grey_px]))
    else:
        target = args.target
    if args.tint_from_grey:
        t = rgb[grey_px].mean(0)
    elif args.tint:
        t = np.array([float(x) for x in args.tint.split(",")])
    else:
        t = np.ones(3)
    t = t / (t @ Y)

    if args.ref_spread:
        p10, p90 = np.percentile(L[tan_px], [10, 90])
        g = args.ref_spread / math.log(p90 / max(p10, 1e-3))
        newL = target * (np.clip(L, 1e-4, 1) / med_tan) ** g
    else:
        g = math.log(target) / math.log(max(med_tan, 1e-3))
        newL = np.clip(L, 0, 1) ** g
    grey = np.clip(newL[..., None] * t, 0, 1)
    out = rgb * (1 - m[..., None]) + grey * m[..., None]
    img = Image.fromarray((np.dstack([out, alpha]) * 255 + 0.5).astype(np.uint8), "RGBA")

    fmt = TextureFormat(tex.m_TextureFormat) if args.format == "keep" else TextureFormat[args.format]
    write_texture(tex, img, fmt)
    done.add(tex.m_Name)
    print(f"{tex.m_Name}: {tex.m_Width}x{tex.m_Height} -> {fmt.name}; tan {tan_px.mean():.0%} of pixels, "
          f"tan median {med_tan:.3f} -> {target:.3f} (g={g:.2f}), tint {t.round(3)}")

    if args.preview:
        os.makedirs(args.preview, exist_ok=True)
        w = min(1024, before.width)
        h = int(before.height * w / before.width)
        pv = Image.new("RGB", (w * 3, h))
        pv.paste(before.convert("RGB").resize((w, h)), (0, 0))
        pv.paste(Image.fromarray((m * 255).astype(np.uint8)).convert("RGB").resize((w, h)), (w, 0))
        pv.paste(img.convert("RGB").resize((w, h)), (w * 2, 0))
        pv.save(os.path.join(args.preview, f"{tex.m_Name}_before_mask_after.png"))

missing = set(names) - done
if missing:
    raise SystemExit(f"textures not found: {sorted(missing)}")
os.makedirs(os.path.dirname(os.path.abspath(args.dst)), exist_ok=True)
with open(args.dst, "wb") as f:
    f.write(env.file.save(packer="original"))
print(f"-> {args.dst}")

