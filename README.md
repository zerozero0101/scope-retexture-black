# Retextured Scopes and Reticles - Black

- Adds black versions of five scopes as **new, separate items**.
- Modifies the reticles of the TANGO6T (Black), the EOTech Vudu and the DEON March-F Shorty, which you can switch back to the original reticles via configuration.
- Gives the Leupold Mark 4 MR/T TS-30A2 (1.5x-8x) and the March Tactical FFP (1.5x-24x) a wider zoom range and a new reticle, which you can also switch back.
- The Black Schmidt & Bender PM II 1-8x24 works with the Peacekeeper SR-25 kills task.
- Disclaimer: An AI Agent was used to do most of the work in this mod.

This version is for **SPT 5.0.x**. For SPT 4.1.x, download version 1.1.0.

![Preview](docs/preview.png)

## Scopes

- Vortex Razor HD Gen.2 1-6x24 (Black)
- Schmidt & Bender PM II 1-8x24 (Black)
- SIG Sauer TANGO6T 1-6x24 (Black)
- Schmidt & Bender PM II 3-20x50 (Black)
- Schmidt & Bender PM II 5-25x56 (Black)

## Reticle Retexture

The reticles of the TANGO6T (Black), the EOTech Vudu and the DEON March-F Shorty are changed by default. You can switch back to the original reticles in the `config.json`, explained below.

| TANGO6T 1-6x24 (Black) | EOTech Vudu 1-6x24 | DEON March-F Shorty 1-8x24 (SPT 5 version only) |
|---|---|---|
| ![TANGO6T (Black) with the Razor HD reticle](docs/reticle_tango6t.png) | ![EOTech Vudu with the custom reticle](docs/reticle_vudu.png) | ![DEON March-F Shorty with the custom reticle](docs/reticle_march_f_shorty.png) |

The original Leupold TS-30A2 and March Tactical also get a wider zoom range:

| Leupold Mark 4 MR/T TS-30A2, 1.5x-8x (SPT 5 version only) | March Tactical FFP, 1.5x-24x (SPT 5 version only) |
|---|---|
| ![Leupold TS-30A2 with the custom reticle at 1.5x](docs/reticle_ts30a2.png) | ![March Tactical with the custom reticle at 24x](docs/reticle_march_tactical.png) |

## Features

- Same stats and availability rules as the originals.
- Fits every mount the original fits.
- Doesn't change bot loadouts or loot tables (the scopes don't spawn in weapon boxes, weapon crates, etc.)

## Installation

- Extract the zip into your SPT folder.
- When updating this mod, clear your temp files in the SPT launcher before launching the game.

## Settings (config.json)

The mod has a config file, `SPT_Runtime\user\mods\ScopeRetextureBlack\config.json`. It isn't included in the zip: the server creates it automatically the first time it starts with the mod, or whenever the file is missing.

In the `config.json` you can set which reticle you want to use (run the server at least once for the mod to create the file):

```json
{
  "Tango6TOriginalReticle": false,
  "VuduOriginalReticle": false,
  "MarchFShortyOriginalReticle": false,
  "TS30A2Original": false,
  "MarchTacticalOriginal": false
}
```

| Setting | `false` (default) | `true` |
|---|---|---|
| `Tango6TOriginalReticle` | Uses the Razor HD reticle | Uses the original TANGO6T reticle |
| `VuduOriginalReticle` | Uses the custom reticle shown in the screenshot | Uses the original Vudu reticle |
| `MarchFShortyOriginalReticle` (SPT 5 version only) | Uses the custom reticle shown in the screenshot | Uses the original March-F Shorty reticle |
| `TS30A2Original` (SPT 5 version only) | Leupold TS-30A2 with 1.5x-8x zoom and the new reticle | Original 2.5x-8x zoom, reticle and name |
| `MarchTacticalOriginal` (SPT 5 version only) | March Tactical FFP with 1.5x-24x zoom and the new reticle | Original 3x-24x zoom, reticle and name |

## Observations

- Restart the server and the game after a configuration change.
- If a setting is missing, i.e. after an update, the server adds the missing entries in the configuration file with the default value for that entry. Your existing settings are unchanged.
- If the configuration file is broken, the server console shows a warning and the default values are used for everything. Fix it, or delete it to get a new one.

# Technical details

SPT 5 can cut the top line of a reticle while the scope shakes from recoil. This is fixed for the Razor HD (Black), the TANGO6T (Black) and the March-F Shorty with its new reticle. The original scopes are not changed.

| Original | Black copy id |
|---|---|
| Vortex Razor HD Gen.2 1-6x24 `618ba27d9008e4636a67f61d` | `6b286c00c982ebadbcf8979f` |
| Schmidt & Bender PM II 1-8x24 `617151c1d92c473c770214ab` | `6b286c0009bb4a8c699ce529` |
| SIG Sauer TANGO6T 1-6x24 `6567e7681265c8a131069b0f` | `6b286c0068b4e331d0a25fdc` |
| Schmidt & Bender PM II 3-20x50 `61714eec290d254f5e6b2ffc` | `6b286c006cc75989bfb43133` |
| Schmidt & Bender PM II 5-25x56 `62850c28da09541f43158cca` | `6b286c00c8dbf0ca53ebca7f` |

## What the server does

`server/Mod.cs`, load order `TraderRegistration + 1` (after the database, other mods' items and the traders are
loaded; before profiles and the trader/flea snapshots):

- Clones each original with `CustomItemService.CreateItemFromClone` (handbook parent and price, flea price) and
  points the copy's `Prefab.Path` at this mod's bundle.
- Locales in every language: original name + " (Black)"; short name and description unchanged.
- Adds the copy to every slot, chamber and grid filter and every conflict list that contains the original, so it
  fits every mount the original fits, including mounts added by other mods.
- `server/Originals.cs` runs last (`PostLoad + 1000`) and does this again for mods that add their mounts later. It also makes the
  PM II 1-8x24 (Black) count in Peacekeeper's task for the SR-25 with the PM II 1-8x24 and the Hybrid 46, next to the original.
- Copies every trader offer of the original: same cash or barter scheme, loyalty level, stock and buy limit, and
  quest unlock (`questassort`). Offer ids are deterministic.
- Item ids are fixed: `6b286c00` + the first 16 hex digits of `md5("ScopeRetextureBlack:item:<original id>")`.
  At load the mod refuses an id that is already taken and logs it.


## How the textures were made

The bundles are recoloured copies of SPT 5's own bundle for each scope. Only the albedo (`_MainTex`) changes; normal, gloss and reticle textures are untouched.
The TANGO6T's second bundle (`<base>.razor_reticle.bundle` in `source_bundles\`) also went through `reticle_swap.py` and `thin_posts.py`.
The Vudu bundle (`<base>.lines_reticle.bundle`) is the game's own with only the reticle mesh changed by `vudu_lines.py`, and the
March-F Shorty bundle (`<base>.arms_reticle.bundle`) the same with `march_lines.py`.
The TS-30A2 (`ts30a2_reticle.py`) and March Tactical (`march_tactical_reticle.py`) bundles (`<base>.mil_reticle.bundle`) are the game's own with only the reticle changed;
their zoom comes from the item's `Zooms`, `MinMaxFov` and `AdjustableOpticSensitivity`, set in `Mod.cs`. `set_depth_bias.py <bundle> 0.3` then keeps the reticle whole under
recoil in the Razor, both TANGO6T, the March-F Shorty, the TS-30A2 and the March Tactical bundles.
All brightness targets are texture medians in sRGB, chosen so `median x material _Color` matches the reference.

| Scope | Tool and settings |
|---|---|
| Razor HD Gen.2 | `retexture.py --target 0.1156 --tint 1.022,0.993,0.999 --format BC7`, then `neutral_spec.py <bundle> LOD0 _SpecColor`, then less shine: `set_material_colors.py <bundle> "<base>_LOD0:_SpecColor=0.75,_ReflectColor=0.575" "<base>_LOD1:_SpecColor=0.557,_ReflectColor=0.943"`, then `compress_highlights.py <bundle> <out> --names <LOD0_diff>,<LOD1_diff> --ratio 1.6` (bright patches down to the Vudu/BRAVO4/ACOG spread; white markings kept) |
| PM II 1-8x24 | `retexture.py --target 0.1213 --tint 1.022,0.993,0.999 --format BC7` |
| TANGO6T | `retexture.py --target 0.096 --tint 1.022,0.993,0.999 --format BC7 --keep-green`, then `neutral_spec.py` on LOD0 and LOD1 |
| PM II 3-20x50 | `recolor_tan.py --names <LOD0_diff>,<LOD1_diff> --target 0.0927 --tint 1.022,0.993,0.999 --ref-spread 1.242 --hue-lo 14,22`, then `neutral_spec.py <bundle> LOD0 _SpecColor` |
| PM II 5-25x56 | as the 3-20x50, `--target 0.1367` |

Notes:

- The tint `1.022,0.993,0.999` is the albedo hue of the Trijicon VUDU, applied luminance-neutral.
- Always encode as **BC7**: DXT5 on near-black greys produces green/magenta block noise.
- Tan finishes often come with warm `_SpecColor` / `_ReflectColor` on the material; `neutral_spec.py` and
  `set_material_colors.py` replace them with a neutral grey of the same luminance, otherwise highlights stay tan.
- `retexture.py` greys the whole albedo; `recolor_tan.py` only changes tan pixels (scopes that mix tan and black
  parts). `--keep-green` and `--hue-lo` keep green and red/orange markings.
- UnityPy stops mip chains at 4x4; the scripts pad the missing levels so the mip count matches the original.

## Build

Requirements: .NET 10 SDK, an SPT 5 install, the server files of SPT 5.0.0, Python 3.12.

The mod is built against the server files of the oldest SPT version it supports (`OldestSpt` in the project file, now 5.0.0), so it loads
on that version and on newer ones. Put `SPTarkov.Common.dll`, `SPTarkov.DI.dll`, `SPTarkov.Server.Core.dll` and `SemanticVersioning.dll` from
the `SPT_Runtime` folder of an SPT 5.0.0 server in a folder and pass it as `SptRuntime`. The build stops if those files are another version, or
if the versions in `Mod.cs` differ from the project file.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r tools\requirements.txt

# 1. recolour: run the tools\recolor scripts on copies of the scope bundles (see the table above)
#    and put the results in source_bundles\ under their original file names
# 2. give each bundle its own key and internal name -> dist\
.venv\Scripts\python tools\build_bundles.py --spt C:\path\to\SPT
# 3. build, deploy into the install and write the release zips to package\
dotnet build server -c Release -p:SptDir=C:\path\to\SPT -p:SptRuntime=C:\path\to\spt-5.0.0-files
```

Stop the SPT server before step 3 (it locks the mod's DLL). Bundles are not in this repository; they contain game
assets.

## License

Code: MIT (see `LICENSE`). The bundles in the release are derived from game files that belong to Battlestate Games
and are not covered by the MIT license.
