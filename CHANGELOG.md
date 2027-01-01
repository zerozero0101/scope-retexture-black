# Changelog

## 1.2.0 (SPT 4.1.6 / 4.1.7)
- Backported all SPT 5 `2.1.0–2.3.0` features to SPT `4.1.6 / 4.1.7`:
  - **New look** for the Vortex Razor HD Gen.2 1-6x24 (Black) and the Schmidt & Bender PM II 1-8x24 (Black).
  - **March Tactical 3-24x42 FFP** now zooms from `1.5x` to `24x` (was `3x`) and gets a new mil reticle based on the layout of the PM II 5-25x56, with a red cross and black lines to the edge.
  - **DEON March-F Shorty 1-8x24** (automatic when **WTT-ContentBackport** is installed): new reticle with no red circle, one more red mark on the left, right and bottom, and thick black lines that frame the `8x` view at lower zoom and move out of view at `8x`.
  - **Leupold Mark 4 MR/T TS-30A2** (automatic when **WTT-ContentBackport** is installed): now zooms from `1.5x` to `8x` (was `2.5x`) and gets a new thin mil reticle with a red cross and black lines to the edge.
  - The Black Schmidt & Bender PM II 1-8x24 now works with the Peacekeeper SR-25 kills task.
  - The black scopes also fit mounts that other mods add late while the server starts.
  - Settings missing from an existing `config.json` are added automatically with their default values. Your existing settings are unchanged.
- All bundles are built from SPT 4.1.7 / WTT-ContentBackport Unity 2022.3 assets.

## 1.1.0
- The TANGO6T 1-6x24 (Black) now uses the reticle of the Vortex Razor HD Gen.2, with the three thick lines at half thickness.
- The original EOTech Vudu 1-6x24 gets a new reticle: no outer circle, and three black lines from the edge of the lens to the red crosshair.
- New `config.json` in the mod folder, created on the first server start. Set `"Tango6TOriginalReticle": true` or `"VuduOriginalReticle": true` to give that scope its original reticle back, then restart the server and the game.

## 1.0.1
- Adjusted the Vortex HD reflections to look less metallic in daylight.
  - Razor HD Gen.2 (Black) material, close model (LOD0): highlights (`_SpecColor`) 0.905 -> 0.75, reflection (`_ReflectColor`) 0.613 -> 0.575
  - Distant model (LOD1): highlights 0.67 -> 0.557, reflection 1.0 -> 0.943
  - Texture: bright patches on the knurling, rings and edges toned down to the spread of the vanilla Vudu / BRAVO4 / ACOG (brightest 10% at 1.6x the average instead of 2.4x); white markings unchanged

## 1.0.0
- First release: black copies of the Vortex Razor HD Gen.2 1-6x24, S&B PM II 1-8x24, SIG TANGO6T 1-6x24, S&B PM II 3-20x50 and S&B PM II 5-25x56.
