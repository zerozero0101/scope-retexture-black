- Adds black versions of five scopes as **new, separate items**.
- Modifies the reticles of the TANGO6T (Black), the EOTech Vudu and the DEON March-F Shorty, which you can switch back to the original reticles via configuration.
- Gives the Leupold Mark 4 MR/T TS-30A2 (1.5x-8x) and the March Tactical FFP (1.5x-24x) a wider zoom range and a new reticle, which you can also switch back.
- The Black Schmidt & Bender PM II 1-8x24 works with the Peacekeeper SR-25 kills task.
- Disclaimer: An AI Agent was used to do most of the work in this mod.

![Preview](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/spt-4.1/docs/preview.png)

### Compatibility
- **v1.2.0** — for **SPT 4.1.6 / 4.1.7**. The **DEON March-F Shorty** and **Leupold TS-30A2** changes activate automatically when **WTT-ContentBackport** is installed (otherwise skipped cleanly).
- **v2.x** — for **SPT 5.0.x**.

### Scopes
- Vortex Razor HD Gen.2 1-6x24 (Black)
- Schmidt & Bender PM II 1-8x24 (Black)
- SIG Sauer TANGO6T 1-6x24 (Black)
- Schmidt & Bender PM II 3-20x50 (Black)
- Schmidt & Bender PM II 5-25x56 (Black)

### Reticle Retexture
The reticles of the TANGO6T (Black), the EOTech Vudu and the DEON March-F Shorty are changed by default. The March Tactical FFP and Leupold TS-30A2 also get a wider zoom range. You can switch back to the originals in `config.json`, explained below.

**TANGO6T 1-6x24 (Black)**

![TANGO6T (Black) with the Razor HD reticle](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/spt-4.1/docs/reticle_tango6t.png)

**EOTech Vudu 1-6x24**

![EOTech Vudu with the custom reticle](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/spt-4.1/docs/reticle_vudu.png)

**DEON March-F Shorty 1-8x24** *(requires WTT-ContentBackport on SPT 4.1)*

![DEON March-F Shorty with the custom reticle](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/spt-4.1/docs/reticle_march_f_shorty.png)

**Leupold Mark 4 MR/T TS-30A2, 1.5x-8x** *(requires WTT-ContentBackport on SPT 4.1)*

![Leupold TS-30A2 with the custom reticle](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/spt-4.1/docs/reticle_ts30a2.png)

**March Tactical FFP, 1.5x-24x**

![March Tactical with the custom reticle at 24x](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/spt-4.1/docs/reticle_march_tactical.png)

### Features
- The black scopes have the same stats and availability rules as the originals.
- Fits every mount the original fits, including mounts added late by other mods.
- Doesn't change bot loadouts or loot tables (the scopes don't spawn in weapon boxes, weapon crates, etc.)

### Installation
- Extract the zip into your SPT folder.
- When updating this mod, clear your temp files in the SPT launcher before launching the game.

### Settings (config.json)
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

**Tango6TOriginalReticle**
- `false` (default): uses the Razor HD reticle
- `true`: uses the original TANGO6T reticle

**VuduOriginalReticle**
- `false` (default): uses the custom reticle shown in the screenshot
- `true`: uses the original Vudu reticle

**MarchFShortyOriginalReticle** *(requires WTT-ContentBackport on SPT 4.1)*
- `false` (default): uses the custom reticle shown in the screenshot
- `true`: uses the original March-F Shorty reticle

**TS30A2Original** *(requires WTT-ContentBackport on SPT 4.1)*
- `false` (default): 1.5x-8x zoom and the custom reticle shown in the screenshot
- `true`: the original 2.5x-8x zoom, reticle and name

**MarchTacticalOriginal**
- `false` (default): 1.5x-24x zoom and the custom reticle shown in the screenshot
- `true`: the original 3x-24x zoom, reticle and name

### Observations
- Restart the server and the game after a configuration change.
- If a setting is missing (e.g. after updating from 1.1.0), the server adds the missing entries with the default value (`false`). Your existing settings are unchanged.
- If the configuration file is broken, the server console shows a warning and the default values are used for everything. Fix it, or delete it to get a new one.
