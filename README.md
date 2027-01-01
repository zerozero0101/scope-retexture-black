# Retextured Scopes and Reticles - Black

- Adds black versions of five scopes as **new, separate items**.
- Modifies the reticles of the TANGO6T (Black), the EOTech Vudu and the DEON March-F Shorty, which you can switch back to the original reticles via configuration.
- Gives the Leupold Mark 4 MR/T TS-30A2 (1.5x-8x) and the March Tactical FFP (1.5x-24x) a wider zoom range and a new reticle, which you can also switch back.
- The Black Schmidt & Bender PM II 1-8x24 works with the Peacekeeper SR-25 kills task.
- Disclaimer: An AI Agent was used to do most of the work in this mod.

This branch (`spt-4.1`, **v1.2.0**) is for **SPT 4.1.6 / 4.1.7** (Unity 2022.3). For SPT 5.0.x, see `main` (`v2.x`).

![Preview](docs/preview.png)

## Scopes

- Vortex Razor HD Gen.2 1-6x24 (Black)
- Schmidt & Bender PM II 1-8x24 (Black)
- SIG Sauer TANGO6T 1-6x24 (Black)
- Schmidt & Bender PM II 3-20x50 (Black)
- Schmidt & Bender PM II 5-25x56 (Black)

## Reticle Retexture

The reticles of the TANGO6T (Black), the EOTech Vudu, and (when **WTT-ContentBackport** is installed) the DEON March-F Shorty are changed by default. You can switch back to the original reticles in `config.json`, explained below.

| TANGO6T 1-6x24 (Black) | EOTech Vudu 1-6x24 | DEON March-F Shorty 1-8x24 (WTT-ContentBackport) |
|---|---|---|
| ![TANGO6T (Black) with the Razor HD reticle](docs/reticle_tango6t.png) | ![EOTech Vudu with the custom reticle](docs/reticle_vudu.png) | ![DEON March-F Shorty with the custom reticle](docs/reticle_march_f_shorty.png) |

The March Tactical FFP (and Leupold TS-30A2 when **WTT-ContentBackport** is installed) also get a wider zoom range:

| Leupold Mark 4 MR/T TS-30A2, 1.5x-8x (WTT-ContentBackport) | March Tactical FFP, 1.5x-24x |
|---|---|
| ![Leupold TS-30A2 with the custom reticle](docs/reticle_ts30a2.png) | ![March Tactical with the custom reticle at 24x](docs/reticle_march_tactical.png) |

## WTT-ContentBackport Integration (Optional)

On SPT 4.1.x, the **DEON March-F Shorty 1-8x24** and **Leupold Mark 4 MR/T TS-30A2** are not in vanilla EFT 0.16 — they are added by **WTT-ContentBackport**.
- If **WTT-ContentBackport** is installed, both scopes automatically receive their updated reticles (and the TS-30A2's `1.5x–8x` zoom range).
- If it is not installed, those two entries are skipped cleanly with an info message in the server log.

## Features

- Same stats and availability rules as the originals.
- Fits every mount the original fits, including mounts added late by other mods.
- Doesn't change bot loadouts or loot tables (the scopes don't spawn in weapon boxes, weapon crates, etc.).

## Installation

- Extract the zip into your SPT folder.
- When updating this mod, clear your temp files in the SPT launcher before launching the game.

## Settings (config.json)

The mod has a config file, `SPT_Runtime\user\mods\ScopeRetextureBlack\config.json`. It isn't included in the zip: the server creates it automatically the first time it starts with the mod, or whenever the file is missing.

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
| `MarchFShortyOriginalReticle` | Uses the custom reticle (if WTT-ContentBackport is installed) | Uses the original March-F Shorty reticle |
| `TS30A2Original` | Leupold TS-30A2 with 1.5x-8x zoom and the new reticle (if WTT-ContentBackport is installed) | Original 2.5x-8x zoom, reticle and name |
| `MarchTacticalOriginal` | March Tactical FFP with 1.5x-24x zoom and the new reticle | Original 3x-24x zoom, reticle and name |

## Observations

- Restart the server and the game after a configuration change.
- If a setting is missing (e.g. after updating from 1.1.0), the server adds the missing entries with the default value (`false`). Your existing settings are unchanged.
- If the configuration file is broken, the server console shows a warning and the default values are used for everything. Fix it, or delete it to get a new one.

## Build (SPT 4.1.6 / 4.1.7)

Requirements: .NET 10 SDK, an SPT 4.1.7 install (with `WTT-ContentBackport` if rebuilding the Shorty / TS-30A2 bundles), Python 3.12.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -r tools\requirements.txt

# 1. Generate dist\ bundles and bundles.json
.venv\Scripts\python tools\build_bundles.py --spt E:\spt4
# 2. Build, deploy, and write package\ScopeRetextureBlack-1.2.0.zip
dotnet build server -c Release -p:SptDir=E:\spt4
```

## License

Code: MIT (see `LICENSE`). The bundles in the release are derived from game files that belong to Battlestate Games and are not covered by the MIT license.
