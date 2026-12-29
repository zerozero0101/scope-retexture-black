# Changelog

## 2.1.0
- The Black Schmidt & Bender PM II 1-8x24 now works with the Peacekeeper SR-25 kills task.
- The black scopes also fit mounts that other mods add late while the server starts.
- Settings missing from your `config.json` are added automatically with their default values. Your existing settings are unchanged.

## 2.0.0
- For SPT 5.0.x. SPT 4.1.x stays on 1.1.0.
- All five black scopes and the TANGO6T (Black) and EOTech Vudu reticles, rebuilt from SPT 5's own files.
- The original DEON March-F Shorty 1-8x24 gets a new reticle: no red circle, one more red mark on the left, right and bottom, and black lines that touch the red crosshair. Set `"MarchFShortyOriginalReticle": true` in `config.json` to get the original back.
- Fixed SPT 5 cutting the top line of the reticle under recoil on the Razor HD (Black), the TANGO6T (Black) and the March-F Shorty with its new reticle.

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
