"""Turn the black-retextured scope bundles in source_bundles\\ into standalone mod bundles.

Each source bundle is a recoloured copy of the bundle the game shows for that scope
(WTT-ContentBackport's override where it has one). This script only gives each copy its own
bundle key and internal CAB name, so it loads next to the original, and writes:
  dist/bundles/<newKey>   (lz4)
  dist/bundles.json       (dependency keys copied from the source bundle's manifest entry)

Must stay in sync with Mod.cs: new key = assets/content/items/scoperetextureblack/<base>_black.bundle
A second version of a scope is <base>.<variant>.bundle -> <base>_black_<variant>.bundle.

Usage: python tools\\build_bundles.py --spt <SPT install folder>
"""
import argparse
import hashlib
import json
import os
import shutil

import UnityPy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "source_bundles")
DIST = os.path.join(ROOT, "dist")
NEW_FOLDER = "assets/content/items/scoperetextureblack/"
OLD_FOLDER = "assets/content/items/mods/scopes/"
FROM_GAME = {"scope_30mm_eotech_vudu_1_6x24.lines_reticle.bundle"}  # made from the game's own bundle, not WTT's

ap = argparse.ArgumentParser()
ap.add_argument("--spt", default=r"E:\spt4")
args = ap.parse_args()


def load_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


vanilla = load_json(os.path.join(args.spt, "EscapeFromTarkov_Data", "StreamingAssets", "Windows", "Windows.json"))
server = next((os.path.join(args.spt, d) for d in ("SPT", "SPT_Runtime") if os.path.isdir(os.path.join(args.spt, d, "user"))), os.path.join(args.spt, "SPT"))
wtt_path = os.path.join(server, "user", "mods", "WTT-ContentBackport", "bundles.json")
wtt = {e["key"]: e.get("dependencyKeys", []) for e in load_json(wtt_path)["manifest"]} if os.path.isfile(wtt_path) else {}


def replace_strings(node, old, new):
    changed = False
    items = node.items() if isinstance(node, dict) else enumerate(node)
    for k, v in list(items):
        if isinstance(v, str):
            if old in v:
                node[k] = v.replace(old, new)
                changed = True
        elif isinstance(v, (dict, list)):
            changed |= replace_strings(v, old, new)
    return changed


def build(file_name):
    base, _, variant = file_name[: -len(".bundle")].partition(".")
    old_key = f"{OLD_FOLDER}{base}.bundle"
    new_key = f"{NEW_FOLDER}{base}_black{'_' + variant if variant else ''}.bundle"
    env = UnityPy.load(os.path.join(SRC, file_name))
    bundle = env.file

    cabs = [n for n in bundle.files if n.startswith("CAB-") and "." not in n]
    if len(cabs) != 1:
        raise SystemExit(f"{file_name}: expected one CAB, found {cabs}")
    old_cab, new_cab = cabs[0], "CAB-" + hashlib.md5(new_key.encode()).hexdigest()
    renamed = {}
    for name, f in bundle.files.items():
        nn = name.replace(old_cab, new_cab)
        if hasattr(f, "name"):
            f.name = nn
        renamed[nn] = f
    bundle.files = renamed

    old_prefix, new_prefix = old_key[: -len(".bundle")], new_key[: -len(".bundle")]
    fixed = 0
    for obj in env.objects:
        if obj.type.name not in ("AssetBundle", "Texture2D", "Mesh", "AudioClip"):
            continue
        tree = obj.read_typetree()
        changed = replace_strings(tree, old_cab, new_cab)
        if obj.type.name == "AssetBundle":
            tree["m_Name"] = new_key
            tree["m_AssetBundleName"] = new_key
            tree["m_Container"] = [
                (k.lower().replace(old_prefix, new_prefix) if k.lower().startswith(old_prefix) else k, v)
                for k, v in tree["m_Container"]
            ]
            changed = True
        if changed:
            obj.save_typetree(tree)
            fixed += 1

    dst = os.path.join(DIST, "bundles", *new_key.split("/"))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as f:
        f.write(bundle.save(packer="lz4"))
    deps = (file_name not in FROM_GAME and wtt.get(old_key)) or vanilla.get(old_key, {}).get("Dependencies", [])
    print(f"{file_name} -> {new_key} ({old_cab} -> {new_cab}, {fixed} objects, {os.path.getsize(dst) // 1024} KB)")
    return {"key": new_key, "dependencyKeys": deps}


def main():
    if os.path.isdir(os.path.join(DIST, "bundles")):
        shutil.rmtree(os.path.join(DIST, "bundles"))
    manifest = [build(n) for n in sorted(os.listdir(SRC)) if n.endswith(".bundle")]
    with open(os.path.join(DIST, "bundles.json"), "w", encoding="utf-8") as f:
        json.dump({"manifest": manifest}, f, indent=2)
    print(f"built {len(manifest)} bundle(s) -> {DIST}")


if __name__ == "__main__":
    main()
