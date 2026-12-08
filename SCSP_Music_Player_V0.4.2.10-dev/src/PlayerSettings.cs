using System.Text.Json;
namespace SCSPMusicPlayer;

// Portable settings; paths are local and must not be uploaded with releases.
public sealed class PlayerSettings {
    public string? ResourceRoot { get; set; }
    public string IndexPath { get; set; } = "";
    public string NamesPath { get; set; } = "";
    public string DownloadRoot { get; set; } = "";
    public string DownloadIndexPath { get; set; } = "";
    public string Decoder { get; set; } = "";
    public int Volume { get; set; } = 70;
    public bool Repeat { get; set; }
    public bool ExtractCovers { get; set; } = true;
    public static string PathName => PortablePaths.SettingsFile;
    public static PlayerSettings Load(string path, out string? warning) {
        warning = null;
        if (!File.Exists(path)) return new();
        try {
            var value = JsonSerializer.Deserialize<PlayerSettings>(File.ReadAllText(path))
                ?? throw new InvalidDataException("设置文件为空");
            value.Volume = Math.Clamp(value.Volume, 0, 100);
            value.DownloadRoot ??= ""; value.DownloadIndexPath ??= "";
            value.IndexPath ??= ""; value.NamesPath ??= ""; value.Decoder ??= "";
            return value;
        } catch (Exception e) {
            warning = "设置读取失败，已使用默认值：" + e.Message;
            return new();
        }
    }
    public void Save(string path) {
        path = Path.GetFullPath(path);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        var temporary = path + "." + Guid.NewGuid().ToString("N") + ".tmp";
        try {
            File.WriteAllText(temporary, JsonSerializer.Serialize(this, new JsonSerializerOptions { WriteIndented = true }));
            File.Move(temporary, path, true);
        } finally {
            if (File.Exists(temporary)) File.Delete(temporary);
        }
    }
}
