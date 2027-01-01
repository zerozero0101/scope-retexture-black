using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace ScopeRetextureBlack;

/// <summary>
/// Runs after everything else has loaded: gives the black copies the mounts that other mods added after
/// BlackScopes ran, and makes them count in quests that ask for the original on the weapon.
/// </summary>
[Injectable(TypePriority = OnLoadOrder.PostLoad + 1000)]
public class LateCompatibility(ISptLogger<LateCompatibility> logger, TemplateTable templates) : IOnLoad
{
    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        try
        {
            int lists = 0, conditions = 0;
            foreach (var s in BlackScopes.Scopes)
            {
                if (!templates.Items.ContainsKey(s.Id)) continue; // not added, BlackScopes has logged why
                lists += Originals.AddToMounts(templates.Items.Values, s.Source, s.Id);
                conditions += Originals.AddToQuests(templates.Quests.Values, s.Source, s.Id);
            }
            logger.Info($"{BlackScopes.Tag} {lists} more mount/conflict lists from mods loaded later, {conditions} quest condition(s) accept a black scope");
        }
        catch (Exception e)
        {
            logger.Error($"{BlackScopes.Tag} mounts of other mods and quests not updated: {e.Message}"); // never stop the server start
        }
        return Task.CompletedTask;
    }
}

/// <summary>Puts a copy next to its original in the game's lists. Safe to run again.</summary>
public static class Originals
{
    /// <summary>
    /// Wherever the original fits (every mount, rail and weapon slot, vanilla or modded) or
    /// conflicts with something, the black copy does too.
    /// </summary>
    public static int AddToMounts(IEnumerable<TemplateItem> items, MongoId src, MongoId id)
    {
        var count = 0;
        void Add(HashSet<MongoId>? set)
        {
            if (set != null && set.Contains(src) && set.Add(id)) count++;
        }
        foreach (var it in items)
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
    /// Quests that count kills or hits only with the original on the weapon (the Peacekeeper SR-25 kills task, PM II 1-8x24).
    /// The condition is a list of part sets, any one complete set is enough: each set with the original gets a
    /// twin with the copy. Sets that forbid a part are left alone.
    /// </summary>
    public static int AddToQuests(IEnumerable<Quest> quests, MongoId src, MongoId id)
    {
        string from = src.ToString(), to = id.ToString();
        var count = 0;
        foreach (var condition in quests
            .SelectMany(q => q.Conditions?.AvailableForFinish ?? [])
            .SelectMany(c => c.Counter?.Conditions ?? []))
        {
            var sets = condition.WeaponModsInclusive?.ToList();
            if (sets == null) continue;
            var twins = sets.Where(set => set.Contains(from)).Select(set => set.Select(part => part == from ? to : part).ToList())
                .Where(twin => !sets.Any(set => set.ToHashSet().SetEquals(twin))).ToList();
            if (twins.Count == 0) continue;
            condition.WeaponModsInclusive = [.. sets, .. twins];
            count++;
        }
        return count;
    }
}
