using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Helpers.Server;
using SPTarkov.Server.Core.Models.Common;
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
    public SemanticVersioning.Version Version { get; init; } = new("2.0.0");
    public SemanticVersioning.Range SptVersion { get; init; } = new("~5.0.0");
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
/// Runs after the database, other mods' items and the
/// traders are loaded, and before profiles (600000) and the trader assort snapshot (700000).
/// </summary>
[Injectable(TypePriority = OnLoadOrder.TraderRegistration + 1)]
public class BlackScopes(
    ISptLogger<BlackScopes> logger,
    ModHelper modHelper,
    CustomItemService customItemService,
    TemplateTable templates,
    LocaleTable locales,
    TradersTable traders,
    ICloner cloner) : IOnLoad
{
    private const string Tag = "[Scope Retexture - Black]";
    private const string NameSuffix = " (Black)";
    private const string BundleFolder = "assets/content/items/scoperetextureblack/";

    /// <summary>
    /// (original item, black copy id, bundle base name). Ids are fixed so profiles keep their items:
    /// prefix 6b286c00 (2026-12-21) + md5("ScopeRetextureBlack:item:" + original)[0..16].
    /// </summary>
    private static readonly (string Source, string Id, string Bundle)[] Scopes =
    [
        ("618ba27d9008e4636a67f61d", "6b286c00c982ebadbcf8979f", "scope_30mm_razor_hd_gen_2_1_6x24"), // Vortex Razor HD Gen.2 1-6x24
        ("617151c1d92c473c770214ab", "6b286c0009bb4a8c699ce529", "scope_30mm_s&b_pm_ii_1_8x24"),      // S&B PM II 1-8x24
        ("6567e7681265c8a131069b0f", "6b286c0068b4e331d0a25fdc", "scope_30mm_sig_tango6t_1_6x24"),    // SIG TANGO6T 1-6x24
        ("61714eec290d254f5e6b2ffc", "6b286c006cc75989bfb43133", "scope_34mm_s&b_pm_ii_3_12x50"),     // S&B PM II 3-20x50
        ("62850c28da09541f43158cca", "6b286c00c8dbf0ca53ebca7f", "scope_34mm_s&b_pm_ii_5_25x56"),     // S&B PM II 5-25x56
    ];

    private const string ConfigFile = "config.json";
    private const string TangoSetting = "Tango6TOriginalReticle";
    private const string VuduSetting = "VuduOriginalReticle";
    private const string Tango6T = "6567e7681265c8a131069b0f";
    private const string RazorReticleSuffix = "_razor_reticle";
    private const string Vudu = "5b3b99475acfc432ff4dcbee"; // EOTech Vudu 1-6x24
    private const string MarchSetting = "MarchFShortyOriginalReticle";
    private const string MarchFShorty = "6a3ceaff7047a606b90f5321"; // DEON March-F Shorty 1-8x24
    private const string MarchBundle = BundleFolder + "scope_30mm_march_f_shorty_1_8x24_black_arms_reticle.bundle";
    private const string VuduBundle = BundleFolder + "scope_30mm_eotech_vudu_1_6x24_black_lines_reticle.bundle";

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        var modPath = modHelper.GetAbsolutePathToModFolder(Assembly.GetExecutingAssembly());
        var config = ReadConfig(System.IO.Path.Combine(modPath, ConfigFile));
        logger.Info($"{Tag} TANGO6T (Black) reticle: {(config.Tango6T ? "original" : "Vortex Razor HD")}; Vudu reticle: {(config.Vudu ? "original" : "black lines, no circle")}; March-F Shorty reticle: {(config.March ? "original" : "longer red arms, no circle")}");
        if (!config.Vudu) UseReticle(Vudu, "Vudu", VuduBundle, modPath);
        if (!config.March) UseReticle(MarchFShorty, "March-F Shorty", MarchBundle, modPath);
        var made = 0;
        foreach (var s in Scopes)
        {
            try
            {
                var suffix = s.Source == Tango6T && !config.Tango6T ? RazorReticleSuffix : "";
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

    /// <summary>
    /// config.json: true = the scope keeps its own reticle, false (default) = this mod's reticle.
    /// A missing file is created; a broken one is left as it is, with a warning.
    /// </summary>
    private (bool Tango6T, bool Vudu, bool March) ReadConfig(string path)
    {
        try
        {
            if (!File.Exists(path))
            {
                File.WriteAllText(path, $"{{\n  \"{TangoSetting}\": false,\n  \"{VuduSetting}\": false,\n  \"{MarchSetting}\": false\n}}\n");
                logger.Info($"{Tag} {ConfigFile} not found, created it with the default settings");
                return (false, false, false);
            }

            var options = new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true };
            using var json = JsonDocument.Parse(File.ReadAllText(path), options);
            return (ReadSetting(json.RootElement, TangoSetting), ReadSetting(json.RootElement, VuduSetting),
                ReadSetting(json.RootElement, MarchSetting));
        }
        catch (JsonException e)
        {
            logger.Warning($"{Tag} {ConfigFile} is broken: {e.Message} Using the default settings (false). Fix it, or delete it to get a new one");
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException)
        {
            logger.Warning($"{Tag} {ConfigFile} could not be read or created: {e.Message} Using the default settings (false)");
        }
        return (false, false, false);
    }

    private bool ReadSetting(JsonElement root, string name)
    {
        if (root.ValueKind == JsonValueKind.Object)
            foreach (var p in root.EnumerateObject())
                if (p.Name.Equals(name, StringComparison.OrdinalIgnoreCase)
                    && p.Value.ValueKind is JsonValueKind.True or JsonValueKind.False)
                    return p.Value.GetBoolean();
        logger.Warning($"{Tag} {ConfigFile}: \"{name}\" must be there and be true or false. Using false");
        return false;
    }

    /// <summary>An original scope (no copy) shows this mod's bundle, where only the reticle differs.</summary>
    private void UseReticle(string id, string name, string bundle, string modPath)
    {
        try
        {
            if (!templates.Items.TryGetValue(id, out var scope)) throw new Exception("not found");
            if (!File.Exists(System.IO.Path.Combine(modPath, "bundles", bundle))) throw new Exception($"bundle {bundle} missing");
            scope.Properties!.Prefab = new Prefab { Path = bundle, Rcid = "" };
        }
        catch (Exception e)
        {
            logger.Error($"{Tag} {name} {id}: {e.Message}");
        }
    }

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
        var lists = AddToCompatibilityLists(src, id);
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
    /// Wherever the original fits (every mount, rail and weapon slot, vanilla or modded) or
    /// conflicts with something, the black copy does too.
    /// </summary>
    private int AddToCompatibilityLists(MongoId src, MongoId id)
    {
        var count = 0;
        void Add(HashSet<MongoId>? set)
        {
            if (set != null && set.Contains(src) && set.Add(id)) count++;
        }
        foreach (var it in templates.Items.Values)
        {
            var p = it.Properties;
            if (p == null) continue;
            Add(p.ConflictingItems);
            foreach (var slots in new[] { p.Slots, p.Chambers, p.Cartridges })
                foreach (var s in slots ?? [])
                    foreach (var f in s.Properties?.Filters ?? [])
                        Add(f.Filter);
            foreach (var g in p.Grids ?? [])
                foreach (var f in g.Properties?.Filters ?? [])
                    Add(f.Filter);
        }
        return count;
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
