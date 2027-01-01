using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Helpers.Server;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;
using SPTarkov.Server.Core.Services.Modding.Custom;
using SPTarkov.Server.Core.Utils.Cloners;

namespace ScopeRetextureBlack;

public record ModMetadata : IModMetadata
{
    public string ModGuid { get; init; } = "com.zerozero0101.scoperetextureblack";
    public string Name { get; init; } = "Scope Retexture - Black";
    public string Author { get; init; } = "zerozero0101";
    public List<string>? Contributors { get; init; }
    public SemanticVersioning.Version Version { get; init; } = new("1.2.0");
    public SemanticVersioning.Range SptVersion { get; init; } = new("~4.1.6");
    public List<string>? Incompatibilities { get; init; }
    public Dictionary<string, SemanticVersioning.Range>? ModDependencies { get; init; }
    public string? Url { get; init; }
    public string License { get; init; } = "MIT";
    public bool HasPrepatcher { get; init; } = false;
}

/// <summary>
/// Adds a black copy of each scope below: same stats, same mounts, same flea rules and the same
/// trader offers (cash or barter, loyalty level, buy limit, quest unlock) as the original.
/// Bot loadouts, loot and presets are left alone.
///
/// Runs after the database, other mods' items (WTT-ContentBackport loads at 100002) and the
/// traders are loaded, and before profiles (600000) and the trader assort snapshot (700000).
/// </summary>
[Injectable(TypePriority = OnLoadOrder.TraderRegistration + 1)]
public partial class BlackScopes(
    ISptLogger<BlackScopes> logger,
    ModHelper modHelper,
    CustomItemService customItemService,
    TemplateTable templates,
    LocaleTable locales,
    TradersTable traders,
    ICloner cloner) : IOnLoad
{
    internal const string Tag = "[Scope Retexture - Black]";
    private const string NameSuffix = " (Black)";
    private const string BundleFolder = "assets/content/items/scoperetextureblack/";

    /// <summary>
    /// (original item, black copy id, bundle base name). Ids are fixed so profiles keep their items:
    /// prefix 6b286c00 (2026-12-21) + md5("ScopeRetextureBlack:item:" + original)[0..16].
    /// </summary>
    internal static readonly (string Source, string Id, string Bundle)[] Scopes =
    [
        ("618ba27d9008e4636a67f61d", "6b286c00c982ebadbcf8979f", "scope_30mm_razor_hd_gen_2_1_6x24"), // Vortex Razor HD Gen.2 1-6x24
        ("617151c1d92c473c770214ab", "6b286c0009bb4a8c699ce529", "scope_30mm_s&b_pm_ii_1_8x24"),      // S&B PM II 1-8x24
        ("6567e7681265c8a131069b0f", "6b286c0068b4e331d0a25fdc", "scope_30mm_sig_tango6t_1_6x24"),    // SIG TANGO6T 1-6x24
        ("61714eec290d254f5e6b2ffc", "6b286c006cc75989bfb43133", "scope_34mm_s&b_pm_ii_3_12x50"),     // S&B PM II 3-20x50
        ("62850c28da09541f43158cca", "6b286c00c8dbf0ca53ebca7f", "scope_34mm_s&b_pm_ii_5_25x56"),     // S&B PM II 5-25x56
    ];

    private const string Tango6T = "6567e7681265c8a131069b0f";
    private const string RazorReticleSuffix = "_razor_reticle";
    private const string Vudu = "5b3b99475acfc432ff4dcbee"; // EOTech Vudu 1-6x24
    private const string VuduBundle = BundleFolder + "scope_30mm_eotech_vudu_1_6x24_black_lines_reticle.bundle";
    private const string MarchFShorty = "6a3ceaff7047a606b90f5321"; // DEON March-F Shorty 1-8x24 (WTT-ContentBackport on SPT 4.1)
    private const string MarchBundle = BundleFolder + "scope_30mm_march_f_shorty_1_8x24_black_arms_reticle.bundle";
    private const string TS30A2 = "68caad7f933990601c07f47c"; // Leupold Mark 4 MR/T TS-30A2 2.5-8x36 (WTT-ContentBackport on SPT 4.1)
    private const string TS30A2Bundle = BundleFolder + "scope_30mm_leupold_mark_4_mr_t_ts_30a2_25_8x36_black_mil_reticle.bundle";
    private const string MarchTactical = "57c5ac0824597754771e88a9"; // March Tactical 3-24x42 FFP
    private const string MarchTacticalBundle = BundleFolder + "scope_30mm_march_tactical_3-24x42_black_mil_reticle.bundle";

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        var modPath = modHelper.GetAbsolutePathToModFolder(Assembly.GetExecutingAssembly());
        var config = Config.Read(System.IO.Path.Combine(modPath, Config.FileName), m => logger.Info($"{Tag} {m}"), m => logger.Warning($"{Tag} {m}"));
        logger.Info($"{Tag} TANGO6T (Black) reticle: {(config[Config.Tango6T] ? "original" : "Vortex Razor HD")}; Vudu reticle: {(config[Config.Vudu] ? "original" : "black lines, no circle")}; March-F Shorty reticle: {(config[Config.MarchFShorty] ? "original" : "longer red arms, no circle")}");
        logger.Info($"{Tag} TS-30A2: {(config[Config.TS30A2] ? "original" : "1.5x-8x, new reticle")}; March Tactical: {(config[Config.MarchTactical] ? "original" : "1.5x-24x, new reticle")}");

        if (!config[Config.Vudu]) UseReticle(Vudu, "Vudu", VuduBundle, modPath);
        if (!config[Config.MarchFShorty]) UseReticle(MarchFShorty, "March-F Shorty", MarchBundle, modPath, optional: true);
        // Widest field of view and slowest sensitivity on SPT 4.1.7 (fov*zoom = 25.0 -> 25.0/1.5 = 16.6667f, 0.455/1.5 = 0.3033)
        if (!config[Config.TS30A2] && UseReticle(TS30A2, "TS-30A2", TS30A2Bundle, modPath, optional: true))
            WidenZoom(TS30A2, 2.5, 16.6667f, OldTS30A2Zoom());
        if (!config[Config.MarchTactical] && UseReticle(MarchTactical, "March Tactical", MarchTacticalBundle, modPath))
            WidenZoom(MarchTactical, 3, 16.6667f, OldMarchZoom());

        var made = 0;
        foreach (var s in Scopes)
        {
            try
            {
                var suffix = s.Source == Tango6T && !config[Config.Tango6T] ? RazorReticleSuffix : "";
                if (CreateBlackScope(s.Source, s.Id, $"{s.Bundle}_black{suffix}", modPath)) made++;
            }
            catch (Exception e)
            {
                logger.Error($"{Tag} {s.Id}: {e.Message}");
            }
        }
        logger.Success($"{Tag} added {made} of {Scopes.Length} black scopes");
        return Task.CompletedTask;
    }

    /// <summary>An original scope (no copy) shows this mod's bundle, where only the reticle differs.</summary>
    private bool UseReticle(string id, string name, string bundle, string modPath, bool optional = false)
    {
        try
        {
            if (!templates.Items.TryGetValue(id, out var scope))
            {
                if (optional)
                {
                    logger.Info($"{Tag} {name} ({id}) not found (requires WTT-ContentBackport on SPT 4.1), skipped");
                    return false;
                }
                throw new Exception("not found");
            }
            if (!File.Exists(System.IO.Path.Combine(modPath, "bundles", bundle))) throw new Exception($"bundle {bundle} missing");
            scope.Properties!.Prefab = new Prefab { Path = bundle, Rcid = "" };
            return true;
        }
        catch (Exception e)
        {
            logger.Error($"{Tag} {name} {id}: {e.Message}");
            return false;
        }
    }

    private const double LowZoom = 1.5;

    /// <summary>
    /// The scope starts at 1.5x instead of <paramref name="from"/>; its highest zoom stays. The game writes the "Sight
    /// magnification" field from Zooms. Name, short name and description get the new number in every language.
    /// </summary>
    private void WidenZoom(string id, double from, float widestFov, Regex oldZoom)
    {
        var p = templates.Items[id].Properties!;
        var zooms = p.Zooms?.ToList();
        if (zooms is not [[var low, var high]] || Math.Abs(low - from) > 0.001 || p.MinMaxFov is not { } fov)
        {
            logger.Warning($"{Tag} {id}: its zoom was changed by something else, left as it is");
            return;
        }
        p.Zooms = [[LowZoom, high]];
        p.MinMaxFov = new Vector3(widestFov, fov.Y, fov.Z);
        p.AdjustableOpticSensitivity = 0.3033;

        foreach (var lazy in locales.Global.Values)
        {
            lazy.AddTransformer(d =>
            {
                if (d == null) return d;
                foreach (var key in new[] { $"{id} Name", $"{id} ShortName", $"{id} Description" })
                    if (d.TryGetValue(key, out var text) && text != null)
                        d[key] = oldZoom.Replace(text, m => m.Groups["comma"].Success ? "1,5" : "1.5");
                return d;
            });
        }
    }

    /// <summary>"2.5" or "2,5"</summary>
    [GeneratedRegex(@"(?<![\d.,])2(?:\.|(?<comma>,))5(?!\d)")]
    private static partial Regex OldTS30A2Zoom();

    /// <summary>The 3 of "3-24"</summary>
    [GeneratedRegex(@"(?<![\d.,])3(?=\s*-\s*24)")]
    private static partial Regex OldMarchZoom();

    private bool CreateBlackScope(MongoId src, MongoId id, string bundle, string modPath)
    {
        if (!templates.Items.TryGetValue(src, out var source))
            throw new Exception($"original scope {src} not found");
        if (templates.Items.TryGetValue(id, out var clash))
            throw new Exception($"id already used by {clash.Name} ({clash.Id}); skipped");

        var key = $"{BundleFolder}{bundle}.bundle";
        if (!File.Exists(System.IO.Path.Combine(modPath, "bundles", key)))
            throw new Exception($"bundle {key} missing");

        var hb = templates.Handbook.Items.FirstOrDefault(h => h.Id == src);
        var hasFleaPrice = templates.Prices.TryGetValue(src, out var fleaPrice) && fleaPrice > 0;
        var result = customItemService.CreateItemFromClone(new NewItemFromCloneDetails
        {
            ItemTplToClone = src,
            ParentId = source.Parent,
            NewId = id,
            NewItemName = $"{source.Name}_black",
            AddToHandbook = hb != null,
            HandbookParentId = hb?.ParentId,
            HandbookPriceRoubles = hb?.Price,
            AddToFleaPriceDb = hasFleaPrice,
            FleaPriceRoubles = hasFleaPrice ? fleaPrice : null,
            Locales = new Dictionary<string, LocaleDetails>(), // every language is filled below
        });
        if (!result.Success)
            throw new Exception(string.Join("; ", result.Errors ?? []));

        // Same properties as the original (flea rules included); only the model changes.
        templates.Items[id].Properties!.Prefab = new Prefab { Path = key, Rcid = "" };

        AddLocales(src, id);
        var lists = Originals.AddToMounts(templates.Items.Values, src, id);
        var offers = CloneTraderOffers(src, id);
        logger.Info($"{Tag} {id} <- {source.Name}: {lists} mount/conflict lists, {offers} trader offer(s)");
        return true;
    }

    /// <summary>Every language: the original's name + " (Black)"; short name and description unchanged.</summary>
    private void AddLocales(MongoId src, MongoId id)
    {
        foreach (var lazy in locales.Global.Values)
        {
            lazy.AddTransformer(d =>
            {
                if (d == null) return d;
                d[$"{id} Name"] = (d.GetValueOrDefault($"{src} Name") ?? "") + NameSuffix;
                d[$"{id} ShortName"] = d.GetValueOrDefault($"{src} ShortName") ?? "";
                d[$"{id} Description"] = d.GetValueOrDefault($"{src} Description") ?? "";
                return d;
            });
        }
    }

    /// <summary>
    /// Every trader offer of the original gets a twin for the black copy: same price or barter,
    /// loyalty level, stock/buy limit and quest unlock.
    /// </summary>
    private int CloneTraderOffers(MongoId src, MongoId id)
    {
        var count = 0;
        foreach (var (traderId, trader) in traders)
        {
            var assort = trader.Assort;
            if (assort?.Items == null) continue;
            var roots = assort.Items.Where(i => i.Template == src && i.ParentId == "hideout").ToList();
            foreach (var root in roots)
            {
                // the offer's item tree (a scope has no children, but keep it general)
                var tree = new List<Item> { root };
                for (var n = 0; n < tree.Count; n++)
                    tree.AddRange(assort.Items.Where(i => i.ParentId == tree[n].Id.ToString()));

                var copy = cloner.Clone(tree)!;
                var map = copy.ToDictionary(i => i.Id.ToString(), i => StableId($"{traderId}:{i.Id}"));
                foreach (var i in copy)
                {
                    i.Id = map[i.Id.ToString()];
                    if (i.ParentId != null && map.TryGetValue(i.ParentId, out var p)) i.ParentId = p;
                }
                var newRoot = copy[0];
                newRoot.Template = id;

                if (assort.Items.Any(i => map.ContainsValue(i.Id)))
                {
                    logger.Warning($"{Tag} trader {traderId}: offer id {newRoot.Id} already exists, skipped");
                    continue;
                }
                assort.Items.AddRange(copy);
                if (assort.BarterScheme.TryGetValue(root.Id, out var scheme))
                    assort.BarterScheme[newRoot.Id] = cloner.Clone(scheme)!;
                if (assort.LoyalLevelItems.TryGetValue(root.Id, out var ll))
                    assort.LoyalLevelItems[newRoot.Id] = ll;
                foreach (var byStatus in trader.QuestAssort?.Values.ToList() ?? [])
                    if (byStatus.TryGetValue(root.Id, out var quest))
                        byStatus[newRoot.Id] = quest;
                count++;
            }
        }
        return count;
    }

    /// <summary>Deterministic 24-hex id, so offer ids survive restarts.</summary>
    private static MongoId StableId(string salt)
    {
        var hash = MD5.HashData(Encoding.UTF8.GetBytes($"ScopeRetextureBlack:{salt}"));
        return new MongoId("6b286c00" + Convert.ToHexString(hash, 0, 8).ToLowerInvariant());
    }
}
