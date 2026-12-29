using System.Text;
using System.Text.Json;

namespace ScopeRetextureBlack;

/// <summary>
/// config.json: true = the scope keeps its own reticle (and zoom), false (default) = this mod's.
/// A missing file is created. Settings missing from an older file are added with the default; everything else in
/// it stays as it is, comments included. A broken file is never written to.
/// </summary>
public static class Config
{
    public const string FileName = "config.json";
    public const string Tango6T = "Tango6TOriginalReticle";
    public const string Vudu = "VuduOriginalReticle";
    public const string MarchFShorty = "MarchFShortyOriginalReticle";
    public const string TS30A2 = "TS30A2Original";
    public const string MarchTactical = "MarchTacticalOriginal";

    /// <summary>Every setting. A new one only needs to be added here to reach existing files.</summary>
    private static readonly string[] Settings = [Tango6T, Vudu, MarchFShorty, TS30A2, MarchTactical];

    private static readonly JsonDocumentOptions Options = new() { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true };

    /// <summary>The value of every setting.</summary>
    public static Dictionary<string, bool> Read(string path, Action<string> info, Action<string> warn)
    {
        var values = Settings.ToDictionary(name => name, _ => false);
        try
        {
            if (!File.Exists(path))
            {
                File.WriteAllText(path, "{\n" + string.Join(",\n", Settings.Select(Entry)) + "\n}\n");
                info($"{FileName} not found, created it with the default settings");
                return values;
            }

            var text = File.ReadAllText(path);
            var missing = new List<string>();
            using (var json = JsonDocument.Parse(text, Options))
            {
                if (json.RootElement.ValueKind != JsonValueKind.Object) throw new JsonException("it must start with { and end with }.");
                foreach (var name in Settings)
                {
                    var found = json.RootElement.EnumerateObject().Where(p => p.Name.Equals(name, StringComparison.OrdinalIgnoreCase)).ToList();
                    if (found.Count == 0) missing.Add(name);
                    else if (found[0].Value.ValueKind is JsonValueKind.True or JsonValueKind.False) values[name] = found[0].Value.GetBoolean();
                    else warn($"{FileName}: \"{name}\" must be true or false. Using false");
                }
            }
            if (missing.Count == 0) return values;

            File.WriteAllText(path, AddEntries(text, missing));
            info($"{FileName}: added the missing setting(s) {string.Join(", ", missing)} with the default (false)");
        }
        catch (JsonException e)
        {
            warn($"{FileName} is broken: {e.Message} Using the default settings (false). Fix it, or delete it to get a new one");
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException)
        {
            warn($"{FileName} could not be read or written: {e.Message} Using false for settings that are missing");
        }
        return values;
    }

    private static string Entry(string name) => $"  \"{name}\": false";

    /// <summary>Puts the entries before the closing bracket of the file.</summary>
    private static string AddEntries(string text, List<string> names)
    {
        var bytes = Encoding.UTF8.GetBytes(text);
        var reader = new Utf8JsonReader(bytes, new JsonReaderOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
        int lastValue = 0, end = 0;
        while (reader.Read())
        {
            if (reader.CurrentDepth == 0 && reader.TokenType == JsonTokenType.EndObject) end = (int)reader.TokenStartIndex;
            else lastValue = (int)reader.BytesConsumed;
        }

        var nl = text.Contains("\r\n") ? "\r\n" : "\n";
        var upToValue = Encoding.UTF8.GetString(bytes, 0, lastValue);
        var between = Encoding.UTF8.GetString(bytes, lastValue, end - lastValue).TrimEnd(); // a comma or comments, if any
        var rest = Encoding.UTF8.GetString(bytes, end, bytes.Length - end);
        var entries = nl + string.Join("," + nl, names.Select(Entry)) + nl;

        // An empty file and one with a comma after its last value need no comma
        foreach (var comma in new[] { ",", "" })
        {
            var result = upToValue + comma + between + entries + rest;
            try
            {
                using var _ = JsonDocument.Parse(result, Options);
                return result;
            }
            catch (JsonException)
            {
            }
        }
        throw new JsonException("the missing settings could not be added.");
    }
}
