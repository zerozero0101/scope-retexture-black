"""Leupold Mark 4 MR/T TS-30A2: new flat lens reticle, one mark per mil at 8x.

Usage: python ts30a2_reticle.py <TS-30A2 bundle from the game files> <output bundle>
The reticle is the lens image _MarkTex (1024x1024, about one screen pixel per texture pixel at 1440p). It keeps its size on
screen, so the marks are true at 8x only; at zoom z one mark is 8/z mil. Every line is 2 px. Red cross to 5 mil, black lines from there to the
edge on the left, right and bottom (none on top), marks to 15 mil, longer ones at 5, 10 and 15.
Stored uncompressed (RGBA32): BC7 would soften the thin lines.
"""
import sys

import numpy as np
import UnityPy

FOV_8X = 3.125  # MinMaxFov.y of the item in WTT-ContentBackport (SPT 4.1.7)
MIL = 0.001 / np.tan(np.radians(FOV_8X / 2)) * 512
RED_TO, BLACK_TO, LONG = 5, 15, (5, 10, 15)
RED, BLACK = (255, 0, 0, 255), (0, 0, 0, 255)


def reticle():
    a = np.zeros((1024, 1024, 4), np.uint8)
    tip = round(MIL * RED_TO) + 1
    a[511:513, :] = BLACK
    a[512:, 511:513] = BLACK
    for i in range(1, BLACK_TO + 1):
        o, h, colour = round(i * MIL), 10 if i in LONG else 5, RED if i <= RED_TO else BLACK
        for s in (-1, 1):
            a[512 - h : 512 + h, 511 + s * o : 513 + s * o] = colour
        a[511 + o : 513 + o, 512 - h : 512 + h] = colour
        if i <= RED_TO:
            a[511 - o : 513 - o, 512 - h : 512 + h] = colour
    a[511:513, 512 - tip : 512 + tip] = RED
    a[512 - tip : 512 + tip, 511:513] = RED
    # transparent pixels next to a red line are red too, so filtering does not darken its edge
    red = (a[..., 0] == 255) & (a[..., 3] == 255)
    near = red.copy()
    for axis in (0, 1):
        for d in (-1, 1):
            near |= np.roll(red, d, axis)
    a[near & (a[..., 3] == 0)] = (255, 0, 0, 0)
    return a


if __name__ == "__main__":
    env = UnityPy.load(sys.argv[1])
    obj = next(o for o in env.objects if o.type.name == "Texture2D" and o.peek_name().endswith("_mark"))
    t = obj.read_typetree()
    assert (t["m_Width"], t["m_Height"], t["m_MipCount"]) == (1024, 1024, 1)
    raw = reticle()[::-1].tobytes()  # stored bottom-up
    t["m_TextureFormat"] = 4
    t["m_CompleteImageSize"] = len(raw)
    t["image data"] = raw
    t["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}
    obj.save_typetree(t)
    with open(sys.argv[2], "wb") as f:
        f.write(env.file.save(packer="original"))
    back = next(o for o in UnityPy.load(sys.argv[2]).objects if o.path_id == obj.path_id).read().image
    assert (np.asarray(back) == reticle()).all()
    print("ok, 1 mil = %.2f px" % MIL)
