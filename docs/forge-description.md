Adds black versions of five scopes as **new, separate items**. The originals stay in the game, so both versions are available. It also gives the EOTech Vudu a new reticle, which you can switch off.

![Preview](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/main/docs/preview.png)

### Scopes
- Vortex Razor HD Gen.2 1-6x24 (Black)
- Schmidt & Bender PM II 1-8x24 (Black)
- SIG Sauer TANGO6T 1-6x24 (Black)
- Schmidt & Bender PM II 3-20x50 (Black)
- Schmidt & Bender PM II 5-25x56 (Black)

### Features
- Same stats, weight and flea market rules as the originals
- Fits every mount the original fits, including mounts added by other mods
- Sold by the same traders as the originals, at the same price or barter, loyalty level, buy limit and quest unlock
- Scopes that no trader sells (TANGO6T) stay flea market only, like the original
- Optional reticles for the TANGO6T (Black) and the EOTech Vudu (see Settings); the other reticles are unchanged
- Changes no game files, other mods' files, bot loadouts or loot tables

### Installation
Extract the zip into your SPT folder. It contains `SPT_Runtime\user\mods\ScopeRetextureBlack`. Restart the server. No client plugin is needed. When updating, also clear the game's temp files in the launcher.

### Settings (config.json)
The server creates `SPT_Runtime\user\mods\ScopeRetextureBlack\config.json` on the first start. Restart the server and the game after a change.
- `Tango6TOriginalReticle`: `false` (default) gives the TANGO6T (Black) the Vortex Razor HD reticle with thinner thick lines; `true` keeps its original reticle.
- `VuduOriginalReticle`: `false` (default) gives every EOTech Vudu 1-6x24 a reticle without the outer circle and with three black lines; `true` leaves the Vudu unchanged.

**TANGO6T (Black) with the new reticle**

![TANGO6T (Black)](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/main/docs/reticle_tango6t.png)

**EOTech Vudu with the new reticle**

![EOTech Vudu](https://raw.githubusercontent.com/zerozero0101/scope-retexture-black/main/docs/reticle_vudu.png)

### CompatibilityBuilt and tested on SPT 4.1.6 and 4.1.7. Works with WTT-ContentBackport, whose scope models the black versions are based on.

Source and recolour tools: https://github.com/zerozero0101/scope-retexture-black
