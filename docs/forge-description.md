Adds black versions of five scopes as **new, separate items**. The originals stay in the game, so both versions are available. It also changes the reticles of the TANGO6T (Black) and the EOTech Vudu, which you can switch back to the originals.

![Preview](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/main/docs/preview.png)

### Scopes
- Vortex Razor HD Gen.2 1-6x24 (Black)
- Schmidt & Bender PM II 1-8x24 (Black)
- SIG Sauer TANGO6T 1-6x24 (Black)
- Schmidt & Bender PM II 3-20x50 (Black)
- Schmidt & Bender PM II 5-25x56 (Black)

### Reticle Retexture
The reticles of the TANGO6T (Black) and the EOTech Vudu are changed by default. You can switch back to the original reticles in the `config.json`, explained below.

**TANGO6T 1-6x24 (Black)**

![TANGO6T (Black) with the Razor HD reticle](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/main/docs/reticle_tango6t.png)

**EOTech Vudu 1-6x24**

![EOTech Vudu with the custom reticle](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/main/docs/reticle_vudu.png)

### Features
- Same stats, weight and flea market rules as the originals
- Fits every mount the original fits, including mounts added by other mods
- Sold by the same traders as the originals, at the same price or barter, loyalty level, buy limit and quest unlock
- Scopes that no trader sells (TANGO6T) stay flea market only, like the original
- Changes no game files, other mods' files, bot loadouts or loot tables

### Installation
Extract the zip into your SPT folder. It contains `SPT_Runtime\user\mods\ScopeRetextureBlack`. Restart the server. No client plugin is needed. When you update from an older version, also clear the game's temp files in the launcher.

### Settings (config.json)
The mod has a config file, `SPT_Runtime\user\mods\ScopeRetextureBlack\config.json`. It isn't included in the zip: the server creates it automatically the first time it starts with the mod, or whenever the file is missing.

In the `config.json` you can set which reticle you want to use:

```json
{
  "Tango6TOriginalReticle": false,
  "VuduOriginalReticle": false
}
```

**Tango6TOriginalReticle**
- `false` (default): uses the Razor HD reticle
- `true`: uses the original TANGO6T reticle

**VuduOriginalReticle**
- `false` (default): uses the custom reticle shown in the screenshot
- `true`: uses the original Vudu reticle

Restart the server and the game after a change. If the file is broken or a setting is missing, the server console shows a warning and `false` is used. Delete the file to get a new one.

### Compatibility
Built and tested on SPT 4.1.6 and 4.1.7. Works with WTT-ContentBackport, whose scope models the black versions are based on.

Source code: https://github.com/zerozero0101/scope-retexture-black
