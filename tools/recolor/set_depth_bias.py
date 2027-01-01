"""Stop SPT 5 from cutting a reticle when recoil tilts the scope (edits the bundle in place).

SPT 5's Hidden/CrosshairEffect shader draws the reticle (flat image or 3D mesh) on a plane 0.15 m past the lens and drops every
pixel that is more than OpticSettings._camera._depthBias behind the scene depth at that spot. The game's value is 0.15,
so a small tilt already hides the top of the reticle. The scope mask still keeps the reticle inside the lens.

Usage: python set_depth_bias.py <bundle> <value>
"""
import sys

import UnityPy

path, value = sys.argv[1], float(sys.argv[2])
env = UnityPy.load(path)
n = 0
for o in env.objects:
    if o.type.name != "MonoBehaviour":
        continue
    t = o.read_typetree()
    if "_aimModule" in t:
        print("_depthBias", round(t["_camera"]["_depthBias"], 4), "->", value)
        t["_camera"]["_depthBias"] = value
        o.save_typetree(t)
        n += 1
assert n == 1, n
with open(path, "wb") as f:
    f.write(env.file.save(packer="original"))
