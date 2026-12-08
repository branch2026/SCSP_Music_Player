using System.Text.Json;
using System.Text.RegularExpressions;
namespace SCSPMusicPlayer;
public sealed record Song(string Id, string Title, string Audio, string? Cover, string Kind, string Evidence, int Subsong=1, JsonElement? Native=null, JsonElement? Companion=null, string? CompanionAudio=null, string? Category=null, bool ExactBank=false);
public sealed record LibraryResult(List<Song> Songs, ScanResult Scan, int Images, List<string> Issues);
public static class Library {
    public static readonly JsonSerializerOptions Json = new(){WriteIndented=true,PropertyNameCaseInsensitive=true};
    public static int MusicCategory(Song song) => song.Category switch {
        "audio" => 1, "instrumental" => 2, "bgm" => 3, "runway" => 4,
        _ => Regex.IsMatch(song.Id,@"^bgm_[a-z0-9_]+$",RegexOptions.IgnoreCase)?3:
             Regex.IsMatch(song.Id,@"^\d{3}_[a-z0-9]+_(bgm|inst)$",RegexOptions.IgnoreCase)?2:
             Regex.IsMatch(song.Id,@"^\d{3}_[a-z0-9]+$",RegexOptions.IgnoreCase)?1:0
    };
    public static bool Matches(Song s,string query,int category)=>s.Evidence!="未分类音频" &&
        (category==0 || MusicCategory(s)==category) &&
        (query.Length==0||s.Title.Contains(query,StringComparison.OrdinalIgnoreCase)||s.Id.Contains(query,StringComparison.OrdinalIgnoreCase)||s.Audio.Contains(query,StringComparison.OrdinalIgnoreCase));
    static readonly HashSet<string> ImageExt = new(StringComparer.OrdinalIgnoreCase){".png",".jpg",".jpeg",".bmp"};
    public static string Key(string path) => Regex.Replace(Path.GetFileNameWithoutExtension(path), @"^(?:jacket|cover|song|music|live|bgm|snd_music)[_\- ]+", "", RegexOptions.IgnoreCase).ToLowerInvariant();
    public static bool MusicName(string p)=>Regex.IsMatch(Path.GetFileNameWithoutExtension(p),@"(^|[_\- ])(song|music|live|bgm|楽曲)([_\- ]|\d|$)",RegexOptions.IgnoreCase);
    public static LibraryResult Scan(string root,CancellationToken ct, IProgress<ScanProgress>? progress=null, int maxFiles=int.MaxValue) {
        var scan=ResourceScan.Scan(root,ct,progress,maxFiles); progress?.Report(new(scan.Files,scan.Hits.Count,scan.Errors,"整理歌曲候选",root)); var images=new Dictionary<string,List<string>>(StringComparer.OrdinalIgnoreCase); var issues=new List<string>();
        // Images are gathered during the same safe recursive walk as audio.
        foreach(var h in scan.Hits.Where(h=>h.Kind=="Image")) {
            ct.ThrowIfCancellationRequested(); var k=Key(h.Path); if(!images.TryGetValue(k,out var list))images[k]=list=new(); list.Add(h.Path);
        }
        var songs=new List<Song>(); var paths=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        var manifest=Path.Combine(root,"scsp_music_manifest.json");
        if(File.Exists(manifest)) try {
            foreach(var s in LoadManifest(manifest)) {songs.Add(s);paths.Add(s.Audio);}
        } catch(Exception e){issues.Add("清单："+e.Message);}
        foreach(var h in scan.Hits) {
            ct.ThrowIfCancellationRequested(); if(paths.Contains(h.Path))continue;
            if(!(h.Playable||h.Kind is "WAV" or "AWB / AFS2" or "CRI UTF（可能 ACB）" or "HCA" or "OGG（需转换）" or "FLAC（需转换）"))continue;
            // Avoid listing a same-stem AWB twice when its ACB exists.
            if(h.Kind=="AWB / AFS2" && File.Exists(Path.ChangeExtension(h.Path,".acb")))continue;
            var key=Key(h.Path); string? cover=null;
            if(images.TryGetValue(key,out var matches)) {
                var local=matches.Where(m=>string.Equals(Path.GetDirectoryName(m),Path.GetDirectoryName(h.Path),StringComparison.OrdinalIgnoreCase)).ToList();
                if(local.Count==1)cover=local[0]; else if(matches.Count==1)cover=matches[0];
            }
            string evidence=cover!=null?"文件名匹配（待核验）":MusicName(h.Path)?"音乐命名候选":"未分类音频";
            songs.Add(new(key,Path.GetFileNameWithoutExtension(h.Path),h.Path,cover,h.Kind,evidence));
        }
        ct.ThrowIfCancellationRequested(); return new(songs.OrderBy(s=>s.Evidence=="未分类音频").ThenBy(s=>s.Title,StringComparer.CurrentCultureIgnoreCase).ToList(),scan,images.Values.Sum(v=>v.Count),issues);
    }
    // Ignore only the old program-generated v2 category art when reloading a BGM manifest.
    // Original resource artwork and user-provided images are otherwise unchanged; never delete files.
    static bool IsLegacyBgmCover(Song song,string path)=>MusicCategory(song)==3 &&
        Regex.IsMatch(Path.GetFileName(path),@"^scsp_bgm_placeholder_v2_(adv|technical|live|home|produce|gasha|enza|stream|photo|runway|competition|seasonal|other)\.png$",RegexOptions.IgnoreCase|RegexOptions.CultureInvariant);
    public static List<Song> LoadManifest(string file) {
        var root=Path.GetDirectoryName(Path.GetFullPath(file))!;
        string Resolve(string p)=>Path.GetFullPath(p,root);
        var items=JsonSerializer.Deserialize<List<Song>>(File.ReadAllText(file),Json)??throw new InvalidDataException("空清单");
        return items.Select(s=>{if(string.IsNullOrWhiteSpace(s.Id)||string.IsNullOrWhiteSpace(s.Audio)||string.IsNullOrWhiteSpace(s.Title)||s.Subsong<1)throw new InvalidDataException("清单缺少音频、标题或子音轨无效"); var a=Resolve(s.Audio);if(!File.Exists(a))throw new FileNotFoundException(a);var c=string.IsNullOrWhiteSpace(s.Cover)?null:Resolve(s.Cover);return s with {Audio=a,Cover=c!=null&&!IsLegacyBgmCover(s,c)&&File.Exists(c)?c:null,Evidence=s.Native.HasValue ? s.Evidence : "清单指定"};}).ToList();
    }
}
