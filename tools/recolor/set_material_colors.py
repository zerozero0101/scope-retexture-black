"""Set colour properties on named materials in a bundle (edits the file in place).

Usage:
  python set_material_colors.py <bundle> <material>:<prop>=<v>[,<prop>=<v>...] [...]
A single value v means grey (r=g=b=v, alpha kept); r/g/b (slash-separated) gives a colour.
Example:
  python set_material_colors.py x.bundle "charge_spear_sig_spear_std_LOD0:_SpecColor=0.811,_ReflectColor=1"
"""
import sys

import UnityPy

path, specs = sys.argv[1], sys.argv[2:]
wanted = {}
for s in specs:
    mat, props = s.split(":", 1)
    for kv in props.split(","):
        k, v = kv.split("=")
        parts = [float(x) for x in v.split("/")]
        wanted.setdefault(mat, {})[k] = parts * 3 if len(parts) == 1 else parts

env = UnityPy.load(path)
seen = set()
for o in env.objects:
    if o.type.name != "Material":
        continue
    t = o.read_typetree()
    if t["m_Name"] not in wanted:
        continue
    cols = t["m_SavedProperties"]["m_Colors"]
    for i, (n, c) in enumerate(cols):
        if n in wanted[t["m_Name"]]:
            r, g, b = wanted[t["m_Name"]][n]
            print(f"{t['m_Name']} {n}: {[round(c[k], 3) for k in 'rgb']} -> {[r, g, b]}")
            cols[i] = (n, {"r": r, "g": g, "b": b, "a": c["a"]})
    o.save_typetree(t)
    seen.add(t["m_Name"])
missing = set(wanted) - seen
if missing:
    raise SystemExit(f"materials not found: {sorted(missing)}")
with open(path, "wb") as f:
    f.write(env.file.save(packer="original"))

