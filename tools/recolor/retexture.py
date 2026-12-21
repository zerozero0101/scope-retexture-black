"""Darken scope body textures to greyscale and repack the bundle.

Only the albedo maps (`*_diff`, used as _MainTex on the body materials) are
changed. Normal, gloss, reticle (_mark) and lens textures are left untouched.
The albedo alpha channel (specular/gloss mask) is kept as is.

Tone curve: luminance L (0..1) -> L ** g, where g is chosen so the texture's
median body tone lands on --target. A power curve darkens mid-tones a lot but
highlights (engravings, numbers, scratches) only a little, so details survive.

Usage:
  python retexture.py <original.bundle> <out.bundle> [--target 0.06] [--preview dir]
"""
import argparse
import math
import os

import numpy as np
import UnityPy
from PIL import Image
from UnityPy.enums import TextureFormat

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--target", type=float, default=0.06,
                help="brightness (0..1) the median body tone is mapped to")
ap.add_argument("--min-gamma", type=float, default=1.0)
ap.add_argument("--contrast", type=float, default=None,
                help="curve exponent c in out = target*(L/median)**c; default: auto (pure power curve L**g)")
ap.add_argument("--preview", default=None, help="write before/after PNGs here")
ap.add_argument("--tint", default="1,1,1",
                help="per-channel multipliers applied to the grey (luminance-neutral), e.g. the Vudu hue 1.022,0.993,0.999")
ap.add_argument("--keep-green", action="store_true",
                help="keep strongly green pixels (illumination/marker paint) in their original colour")
ap.add_argument("--format", default=None, choices=["BC7", "DXT5"],
                help="texture format to encode the albedo in (default: keep the original); BC7 avoids green DXT noise")
args = ap.parse_args()


def body_texture_ids(env):
    """path_ids of textures used as _MainTex by non-lens materials."""
    ids = set()
    for obj in env.objects:
        if obj.type.name != "Material":
            continue
        tree = obj.read_typetree()
        name = tree["m_Name"].lower()
        if any(k in name for k in ("linza", "glass", "crosshair", "mark")):
            continue
        for prop, tex in tree["m_SavedProperties"]["m_TexEnvs"]:
            if prop == "_MainTex" and tex["m_Texture"]["m_FileID"] == 0 and tex["m_Texture"]["m_PathID"]:
                ids.add(tex["m_Texture"]["m_PathID"])
    return ids


def darken(img: Image.Image, target: float):
    a = np.asarray(img.convert("RGBA")).astype(np.float64) / 255.0
    rgb, alpha = a[..., :3], a[..., 3]
    # Rec.709 luma on sRGB values is fine for an artistic greyscale.
    lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
    med = float(np.median(lum[lum > 0.02])) if np.any(lum > 0.02) else 0.5
    if args.contrast is None:
        g = max(args.min_gamma, math.log(target) / math.log(max(med, 1e-3)))
        out = np.clip(lum, 0, 1) ** g
    else:
        g = args.contrast
        out = np.clip(target * (np.clip(lum, 0, 1) / med) ** g, 0, 1)
    t = np.array([float(x) for x in args.tint.split(",")])
    t = t / (t @ np.array([0.2126, 0.7152, 0.0722]))  # keep luminance
    res = np.dstack([np.clip(out * t[0], 0, 1), np.clip(out * t[1], 0, 1), np.clip(out * t[2], 0, 1), alpha])
    if args.keep_green:
        exc = rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])
        m = np.clip((exc - 0.06) / 0.06, 0, 1)[..., None]  # soft: 0 below 0.06 green excess, 1 above 0.12
        res[..., :3] = res[..., :3] * (1 - m) + rgb * m
        print(f"  keep-green: {float((m > 0.5).mean()):.4%} of pixels")
    return Image.fromarray((res * 255.0 + 0.5).astype(np.uint8), "RGBA"), med, g


env = UnityPy.load(args.src)
targets = body_texture_ids(env)
changed = 0
for obj in env.objects:
    if obj.type.name != "Texture2D" or obj.path_id not in targets:
        continue
    tex = obj.read()
    fmt = TextureFormat[args.format] if args.format else TextureFormat(tex.m_TextureFormat)
    before = tex.image
    after, med, g = darken(before, args.target)
    print(f"{tex.m_Name}: {tex.m_Width}x{tex.m_Height} {fmt.name} mips={tex.m_MipCount} "
          f"median={med:.3f} gamma={g:.2f}")
    if args.preview:
        os.makedirs(args.preview, exist_ok=True)
        w = min(1024, before.width)
        pair = Image.new("RGB", (w * 2, w))
        pair.paste(before.convert("RGB").resize((w, w)), (0, 0))
        pair.paste(after.convert("RGB").resize((w, w)), (w, 0))
        pair.save(os.path.join(args.preview, f"{tex.m_Name}_before_after.png"))
    want_mips = tex.m_MipCount
    tex.set_image(after, target_format=fmt, mipmap_count=want_mips)
    # UnityPy stops the mip chain at 4x4. The originals go down to 1x1, and
    # each level below 4x4 is still one 16-byte DXT block, so repeat the last
    # 4x4 block to restore the full chain the game expects.
    missing = want_mips - tex.m_MipCount
    if missing > 0 and fmt in (TextureFormat.DXT5, TextureFormat.DXT1, TextureFormat.BC7):
        block = 8 if fmt == TextureFormat.DXT1 else 16
        data = bytes(tex.image_data)
        data += data[-block:] * missing
        tex.image_data = data
        tex.m_CompleteImageSize = len(data)
        tex.m_MipCount = want_mips
        tex.m_MipMap = True
    tex.save()
    changed += 1

if changed == 0:
    raise SystemExit("no body textures found")
os.makedirs(os.path.dirname(os.path.abspath(args.dst)), exist_ok=True)
with open(args.dst, "wb") as f:
    f.write(env.file.save(packer="original"))
print(f"changed {changed} textures -> {args.dst}")


