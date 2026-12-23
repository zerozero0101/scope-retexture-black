# Scope Retexture - Black

Retexture of Tarkov scopes in black/grey.

![Black Razor, PM II 1-8x24 and TANGO6T in game](docs/preview.png)

Server mod for **SPT 5.0.x** (built and tested on 5.0.0). For SPT 4.1.x, download version 1.1.0. Adds a black copy of five scopes as separate items, named
"&lt;original name&gt; (Black)". Everything except the look, and the reticle of the TANGO6T (see Settings), is the original's: stats, mounts, flea rules, handbook and
flea price, and trader offers. It also gives the original EOTech Vudu and DEON March-F Shorty a new reticle, which can be switched off (see Settings).
The mod changes no game file, no other mod's file and no bot loadout, loot table or preset.

| Original | Black copy id |
|---|---|
| Vortex Razor HD Gen.2 1-6x24 `618ba27d9008e4636a67f61d` | `6b286c00c982ebadbcf8979f` |
| Schmidt & Bender PM II 1-8x24 `617151c1d92c473c770214ab` | `6b286c0009bb4a8c699ce529` |
| SIG Sauer TANGO6T 1-6x24 `6567e7681265c8a131069b0f` | `6b286c0068b4e331d0a25fdc` |
| Schmidt & Bender PM II 3-20x50 `61714eec290d254f5e6b2ffc` | `6b286c006cc75989bfb43133` |
| Schmidt & Bender PM II 5-25x56 `62850c28da09541f43158cca` | `6b286c00c8dbf0ca53ebca7f` |

# Reticle Retexture

Changed the reticles of the Tango6T, the Vudu and the March-F Shorty. These are the mod's defaults. You can change them to the default reticles in the config.json, explained below.

| TANGO6T 1-6x24 (Black) | EOTech Vudu 1-6x24 | DEON March-F Shorty 1-8x24 |
|---|---|---|
| ![View through the TANGO6T (Black) with the Razor HD reticle](docs/reticle_tango6t.png) | ![View through the Vudu with three black lines and no outer circle](docs/reticle_vudu.png) | ![View through the March-F Shorty with no red circle](docs/reticle_march_f_shorty.png) |

The March-F Shorty has no red circle, one more red mark on the left, right and bottom of the red crosshair, and black lines that touch it.

SPT 5 can cut the top line of a reticle while the scope shakes from recoil. This is fixed for the Razor HD (Black), the TANGO6T (Black) and the March-F Shorty with its new reticle. The original scopes are not changed.


## Install

Download the release zip and extract it into your SPT folder (it contains `SPT_Runtime\user\mods\ScopeRetextureBlack\`, the SPT 5 layout).
Restart the server. Client-side nothing is needed: the server sends the bundles. When you update from an older version, also clear the
game's temp files in the launcher.

## Settings (config.json)

The mod has a config file, `SPT_Runtime\user\mods\ScopeRetextureBlack\config.json`. It's not shipped in the zip and created automatically when server starts with the mod for the first time (or the file is absent). 

In the config.json you can set which reticle you want to use:

```json
{
  "Tango6TOriginalReticle": false,
  "VuduOriginalReticle": false,
  "MarchFShortyOriginalReticle": false
}
```

| Setting | `false` (default) | `true` |
|---|---|---|
| `Tango6TOriginalReticle` | Uses the Razor HD Reticle | Uses the original Tango6T reticle |
| `VuduOriginalReticle` | Uses the custom reticle shown in the screenshot | Uses the original Vudu reticle |
| `MarchFShortyOriginalReticle` | Uses the custom reticle shown in the screenshot | Uses the original March-F Shorty reticle |

- If the file is broken or a setting is missing, the server console shows a warning and `false` is used. Delete the file to get a new one.


## What the server does

`server/Mod.cs`, load order `TraderRegistration + 1` (after the database, other mods' items and the traders are
loaded; before profiles and the trader/flea snapshots):

- Clones each original with `CustomItemService.CreateItemFromClone` (handbook parent and price, flea price) and
  points the copy's `Prefab.Path` at this mod's bundle.
- Locales in every language: original name + " (Black)"; short name and description unchanged.
- Adds the copy to every slot, chamber and grid filter and every conflict list that contains the original, so it
  fits every mount the original fits, including mounts added by other mods loaded before it.
- Copies every trader offer of the original: same cash or barter scheme, loyalty level, stock and buy limit, and
  quest unlock (`questassort`). Offer ids are deterministic.
- Item ids are fixed: `6b286c00` + the first 16 hex digits of `md5("ScopeRetextureBlack:item:<original id>")`.
  At load the mod refuses an id that is already taken and logs it.


| Scope | Tool and settings |
|---|---|
| Razor HD Gen.2 | `retexture.py --target 0.1156 --tint 1.022,0.993,0.999 --format BC7`, then `neutral_spec.py <bundle> LOD0 _SpecColor`, then less shine: `set_material_colors.py <bundle> "<base>_LOD0:_SpecColor=0.75,_ReflectColor=0.575" "<base>_LOD1:_SpecColor=0.557,_ReflectColor=0.943"`, then `compress_highlights.py <bundle> <out> --names <LOD0_diff>,<LOD1_diff> --ratio 1.6` (bright patches down to the Vudu/BRAVO4/ACOG spread; white markings kept) |
| PM II 1-8x24 | `retexture.py --target 0.1213 --tint 1.022,0.993,0.999 --format BC7` |
| TANGO6T | `retexture.py --target 0.096 --tint 1.022,0.993,0.999 --format BC7 --keep-green`, then `neutral_spec.py` on LOD0 and LOD1 |
| PM II 3-20x50 | `recolor_tan.py --names <LOD0_diff>,<LOD1_diff> --target 0.0927 --tint 1.022,0.993,0.999 --ref-spread 1.242 --hue-lo 14,22`, then `neutral_spec.py <bundle> LOD0 _SpecColor` |
| PM II 5-25x56 | as the 3-20x50, `--target 0.1367` |



## How the textures were made

The bundles are recoloured copies of SPT 5's own bundle for each scope. Only the albedo (`_MainTex`) changes; normal, gloss and reticle textures are untouched.
The TANGO6T's second bundle (`<base>.razor_reticle.bundle` in `source_bundles\`) also went through `reticle_swap.py` and `thin_posts.py`.
The Vudu bundle (`<base>.lines_reticle.bundle`) is the game's own with only the reticle mesh changed by `vudu_lines.py`, and the
March-F Shorty bundle (`<base>.arms_reticle.bundle`) the same with `march_lines.py`. `set_depth_bias.py <bundle> 0.3` then keeps the reticle whole under
recoil in the Razor, both TANGO6T and the March-F Shorty bundles.
All brightness targets are texture medians in sRGB, chosen so `median x material _Color` matches the reference.

Notes:

- The tint `1.022,0.993,0.999` is the albedo hue of the Trijicon VUDU, applied luminance-neutral.
- Always encode as **BC7**: DXT5 on near-black greys produces green/magenta block noise.
- Tan finishes often come with warm `_SpecColor` / `_ReflectColor` on the material; `neutral_spec.py` and
  `set_material_colors.py` replace them with a neutral grey of the same luminance, otherwise highlights stay tan.
- `retexture.py` greys the whole albedo; `recolor_tan.py` only changes tan pixels (scopes that mix tan and black
  parts). `--keep-green` and `--hue-lo` keep green and red/orange markings.
- UnityPy stops mip chains at 4x4; the scripts pad the missing levels so the mip count matches the original.

## Build

Requirements: .NET 10 SDK, an SPT 5 install (for the server assemblies), Python 3.12.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r tools\requirements.txt

# 1. recolour: run the tools\recolor scripts on copies of the scope bundles (see the table above)
#    and put the results in source_bundles\ under their original file names
# 2. give each bundle its own key and internal name -> dist\
.venv\Scripts\python tools\build_bundles.py --spt C:\path\to\SPT
# 3. build, deploy into the install and write the release zips to package\
dotnet build server -c Release -p:SptDir=C:\path\to\SPT
```

Stop the SPT server before step 3 (it locks the mod's DLL). Bundles are not in this repository; they contain game
assets.

## License

Code: MIT (see `LICENSE`). The bundles in the release are derived from Escape from Tarkov assets (Battlestate Games)
and are not covered by the MIT license.
