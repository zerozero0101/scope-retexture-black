"""List textures and materials (with their texture slots) in a Unity bundle.

Usage: python inspect_bundle.py <bundle> [dump_dir]
If dump_dir is given, every Texture2D is exported as PNG there.
"""
import os
import sys

import UnityPy
from UnityPy.enums import TextureFormat

bundle = sys.argv[1]
dump = sys.argv[2] if len(sys.argv) > 2 else None
env = UnityPy.load(bundle)

print("== Textures")
for obj in env.objects:
    if obj.type.name != "Texture2D":
        continue
    t = obj.read()
    print(f"  {obj.path_id:>22}  {t.m_Name:<50} {t.m_Width}x{t.m_Height} {TextureFormat(t.m_TextureFormat).name} mips={t.m_MipCount}")
    if dump:
        os.makedirs(dump, exist_ok=True)
        t.image.save(os.path.join(dump, f"{t.m_Name}.png"))

print("== Materials")
for obj in env.objects:
    if obj.type.name != "Material":
        continue
    tree = obj.read_typetree()
    shader = tree.get("m_Shader", {})
    print(f"  {tree['m_Name']}  (shader pid {shader.get('m_PathID')})")
    for name, tex in tree["m_SavedProperties"]["m_TexEnvs"]:
        pid = tex["m_Texture"]["m_PathID"]
        if pid:
            print(f"      {name:<28} -> {pid}")
    cols = tree["m_SavedProperties"].get("m_Colors", [])
    for name, c in cols:
        if name in ("_Color", "_EmissionColor", "_SpecColor"):
            print(f"      {name:<28} = {c}")

