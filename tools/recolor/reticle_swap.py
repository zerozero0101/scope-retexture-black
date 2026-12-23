"""Give one scope the flat lens reticle of another and switch off its own 3D reticle.

Usage: python reticle_swap.py <donor bundle> <target bundle> <output bundle>
Donor: lens material with a _MarkTex image. Target: same lens shader, _MarkTex empty, OpticSettings._aimModule._mesh set.
Only touches the lens material, _aimModule._mesh (SPT 5), one added texture and the bundle's preload list.
"""
import copy
import sys

import UnityPy

NEW_ID = 7302214490011640001
donor, target, out = sys.argv[1:4]


def lens(env):
    r = [o for o in env.objects if o.type.name == "Material" and "_linza" in o.read_typetree()["m_Name"] and not o.read_typetree()["m_Name"].startswith("back")]
    assert len(r) == 1, len(r)
    return r[0]


d, t = UnityPy.load(donor), UnityPy.load(target)
mark_id = dict(lens(d).read_typetree()["m_SavedProperties"]["m_TexEnvs"])["_MarkTex"]["m_Texture"]["m_PathID"]
src = next(o for o in d.objects if o.path_id == mark_id)
tree = src.read_typetree()
data = bytes(src.read().get_image_data())
assert len(data) == tree["m_CompleteImageSize"], (len(data), tree["m_CompleteImageSize"])
tree["image data"] = data  # stored inside the object, no .resS needed
tree["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}

like = next(o for o in t.objects if o.type.name == "Texture2D")
sf = like.assets_file
assert NEW_ID not in sf.objects
new = copy.copy(like)
new.path_id = NEW_ID
new.save_typetree(tree)
sf.objects[NEW_ID] = new

m = lens(t)
mt = m.read_typetree()
envs = mt["m_SavedProperties"]["m_TexEnvs"]
assert dict(envs)["_MarkTex"]["m_Texture"]["m_PathID"] == 0
for k, v in envs:
    if k == "_MarkTex":
        v["m_Texture"] = {"m_FileID": 0, "m_PathID": NEW_ID}
m.save_typetree(mt)

n = 0
for o in list(t.objects):
    if o.type.name == "MonoBehaviour":
        b = o.read_typetree()
        if "_aimModule" in b and b["_aimModule"]["_mesh"]["m_PathID"]:
            b["_aimModule"]["_mesh"] = {"m_FileID": 0, "m_PathID": 0}  # same as the Razor, which has no 3D reticle
            o.save_typetree(b)
            n += 1
    elif o.type.name == "AssetBundle":
        b = o.read_typetree()
        assert len(b["m_Container"]) == 1
        b["m_PreloadTable"].append({"m_FileID": 0, "m_PathID": NEW_ID})
        b["m_Container"][0][1]["preloadSize"] += 1
        o.save_typetree(b)
assert n == 1, n
with open(out, "wb") as f:
    f.write(t.file.save(packer="original"))
print("ok", tree["m_Name"], len(data))
