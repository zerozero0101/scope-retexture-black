"""Make a material colour neutral grey with the same luminance (hue only, no lighting change).
Usage: python neutral_spec.py <bundle> <material_name_suffix> <colour_prop>   (edits in place)"""
import sys, UnityPy
p, suffix, prop = sys.argv[1:4]
env = UnityPy.load(p)
for o in env.objects:
    if o.type.name != "Material": continue
    t = o.read_typetree()
    if not t["m_Name"].endswith(suffix): continue
    cols = t["m_SavedProperties"]["m_Colors"]
    for i, (n, c) in enumerate(cols):
        if n == prop:
            y = 0.2126*c["r"] + 0.7152*c["g"] + 0.0722*c["b"]
            cols[i] = (n, {"r": y, "g": y, "b": y, "a": c["a"]})
            print(t["m_Name"], prop, c, "->", round(y, 3))
    o.save_typetree(t)
open(p, "wb").write(env.file.save(packer="original"))
