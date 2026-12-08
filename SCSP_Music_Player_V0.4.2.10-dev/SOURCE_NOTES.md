## V0.4.2.10-dev

仅本项目原有 MainForm 控件注册调整、完成提示及版本更新；不删除四个手动方法，不修改内部清单/报告及解码器优先级。13项官方vgmstream文件、许可证、第三方依赖及研究工具原样保留，无新增来源或依赖。详见开发历史第55章。

---

## V0.4.2.9-dev

删除本项目自制 `PublicBgmCover.cs` 及主窗调用，索引报告不再预告生成分类图。`Library.LoadManifest` 仅识别并忽略 BGM 的已知旧版 v2 分类图文件名，保留原版封面和原文件。原 `NativeCovers.cs`、第三方依赖、音频、下载、滚动与独立研究工具均未更改；不新增依赖、原始游戏资源或候选图。

---

## V0.4.2.8-dev

自动RUNWAY规则由本项目自主实现，依据用户提供20006600索引与Extractor名称表对照；保留旧映射严格验证CLI供研究。没有新第三方依赖或资源内嵌。新增全图集索引审计及真实对照脚本。

---

## V0.4.2.7.2.1-dev

独立解析器基于用户提供的Unity v22实际类型树与标准SerializedFile/DDS布局自主编写；无UnityPy源码复制。新增Pillow==12.3.0（Pillow许可见 https://pillow.readthedocs.io/en/stable/about.html#license，依赖由本地Setup安装，不内置）。复用原GPL研究及传输代码，主下载/播放不改。输入SHA见 validation/v042721-input-sha256.json。

---

## V0.4.2.7.2-dev

新增独立UnityFS目录与字符串扫描器（仅支持未压缩/LZ4、v6–8中符合实际边界的包）；复用既有 lz4、下载及资源校验，无新增依赖；不声称完整对象引用解析。Gakumas源码仅对照，未复制。输入哈希见 validation/v04272-input-sha256.json。

---

# SCSP Music Player V0.4.2.7.1-dev

本版新增解析器依据用户上传的真实10份样本自主推导，复用原研究/下载/解码模块及其GPL-3.0来源记录；没有新增第三方依赖、未复制其他项目源码。实际输入哈希见 validation/v04271-input-sha256.json。

---

# SCSP Music Player V0.4.2.7-dev · BGM 原版资源关联专项研究版

请先阅读 `CURRENT_VERSION_zh-CN.md`。新增 `BGM_Relation_Research.bat`，只研究原版资源，不修改现有封面。68条音轨有原曲代码候选；606项剧情数据候选。普通BGM原版封面尚未证实，实际剧情样本待获取。

---

新独立脚本原创 GPL-3.0；复用工程内 music_index.payload、music_extensions.historical_tracks、scsp_download.decode_asset 与 target_download.execute，历史来源 patchouliwxy/SCSP-Resource-Downloader v0.1.6 及既有 GPL 许可与上游说明保持。研究数据源为用户上传的20006600索引、Extractor V0.3.3-dev 输出、旧 BGM 观察记录；无新增游戏音频/图片随包分发。可选依赖 lz4==4.4.5 / cryptography==46.0.4 仅研究环境使用。

# SCSP Music Player V0.4.2.6.1-dev · BGM 封面显示优化版

原版资源封面优先，普通 BGM 在未提取到原版封面时使用按包名分类的自制文字占位图（明确标注非原版）。保留 BGM 多音轨、SHINY RUNWAY 与既有下载机制。普通 BGM 的游戏原版封面仍未确认。本版源码及离线检查通过，Windows 编译、图片渲染和播放待实机验证。见 `CURRENT_VERSION_zh-CN.md`、永久档案第48章及 `validation/`。

---

# SCSP Music Player V0.4.2.6-dev

本轮从用户提供 V0.4.2.5.1-dev(3).zip 继承，新增的 `engine/music_extensions.py` 为本次独立实现；`engine/bgm_observations.json` 取自用户真实 BGM_research.json 的资源指纹与音轨观测记录，未包含音频、图像、完整索引或本地路径。RUNWAY 映射由用户独立运行 SCSP Master Data Extractor V0.3.3-dev 生成并作为外部输入，不嵌入播放器；资源索引由 SCSP Resource Indexer 获取。原 SCSP-Resource-Downloader v0.1.6、Gakumas Music Player 姊妹项目来源和 GPL 说明继续保留。官方 vgmstream r2168 的13个文件及其许可原样继承。未新增第三方依赖。详见永久档案第46、47章。

---

# SCSP Music Player V0.4.2.4.1-dev

## V0.4.2.4.1-dev · 编译修正版（2026-12-02）

以 V0.4.2.4-dev 完整源码为基础，修复用户 Windows 实机编译报告中的 CS7036（`src/IndexEngine.cs(6,91)`）：`RunAudio` 调用 `RunScript` 时漏传必需的第四个参数 `Action<string>? progress`。可空不等于可省略；本版显式传入 `progress:null`，不改变音频解码执行行为。其他两个调用原本已传入 progress。7项 CS1690 是 `SongGrid.layout` 相关编译警告，与本次阻塞编译的错误不同；本版不修改已实机验证的滚动模块，也不声称这些警告已消除。

本版仅修复上述调用、调整窗口标题和 InformationalVersion（程序集数字版本仍为 0.4.2.4）、添加两项针对性静态回归检查并更新文档。所有 Python 引擎、音频逻辑、并发下载、封面与滚动代码、构建脚本和官方 r2168 原始13文件保持不变。仍内置用户提供的 vgmstream 官方 r2168 Windows x64 发行版：https://github.com/vgmstream/vgmstream/releases/tag/r2168 。完整来源、SHA-256 及许可证说明见下方原版记录。

本次重新运行 Python 引擎 58/58、静态及滚动检查 27/27（含新增2项），合计85/85。当前环境无 .NET SDK、C# 编译器及 Windows，未进行实际 C# 编译，不能保证全部编译错误均已排除。用户需解压至新目录，运行 `Build_and_Start.bat` 实机复验。无需更换 SDK、解码器或重下游戏资源。V0.4.2.3-dev 仍为实机稳定下载回退基线。V0.4.2.4-dev 原版保留，但实机编译失败，不作为稳定版。

---

以下为 V0.4.2.4-dev 及更早的历史说明。

# V0.4.2.4-dev 源码技术说明

- `engine/music_index.py`：同 game_version 的旧资源版本名称表逐项匹配完整 parent_code、严格整数 ID 和有效 title；游戏版本不同或结构非法拒绝使用名称表。报告增加 names_version、localized_audio/instrumental、name_unmatched_audio/instrumental。下载资源分类及 prepare 配对/校验仍保留。新旧索引歌曲代码可同一套名称匹配，但不能证实新版本主数据没有修改名称。
- `src/MainForm.cs`：默认内置解码器相对路径，去掉从索引旁寻找 r2117 的逻辑；保留手动解码器选择但重启优先内置。独立名称表入口、记忆路径与索引解耦；主动更换名称表可刷新最近索引，启动不自动导入。统一分类名称；原播放错误弹窗函数不改。
- `src/DownloadForm.cs`：仅修改「偶像演唱歌曲（ACB / AWB）」文字，下载引擎与传输模块逐字节不变。
- `engine/decode_bank.py`（新增）：参考 SCSP-Resource-Downloader V0.1.6 `source/scsp_audio_export.py` 的 `-m -I` / `streamInfo.total` 约定。采用 ACB-first 保留正常路径，而非照搬上游 AWB-first。按需诊断与 `-i -s N -o` 解码，元数据错误不阻止已有解码能力；仅默认音轨1的 ACB 失败时选择同名已准备 AWB，不能认定 ACB cue 与 AWB wave 序号相同。通过 Python wave 检查非空 PCM WAV，删除失败临时文件；有效输出返回同一独占缓存目录。每次尝试超时300秒，诊断 JSON 记载尝试、元数据、成功来源、回退及错误。无全部音轨枚举/去重/播放界面；强制结束时报告可能未写出。
- `src/Audio.cs`：仅 Prepare 中将 .acb/.awb 交给新诊断脚本，直接 WAV/MP3 等和其他格式仍走旧代码。保留 NAudio 播放状态、Seek、循环及 Export。`src/IndexEngine.cs` 增加 RunAudio；使用旧 Python 环境及取消/进程树终止逻辑。
- `src/SCSPMusicPlayer.csproj`：0.4.2.4、官方工具文件 CopyToOutputDirectory/CopyToPublishDirectory；没有新增 NuGet 或 pip 包。新增二进制是用户明确指定的 r2168。
- `engine/test_decode_bank.py` 12项新增（10项解码模拟、2项名称表兼容）；`tests/test_v0424_contract.py` 2项新增，更新历史版本及名称表静态断言。Gakumas 未修改，不推送 GitHub。

## 内置音频解码器 / Built-in Audio Decoder

本版固定内置 **vgmstream 官方 r2168 Windows x64 发行版**（用户提供的原版 `vgmstream-win64.zip`，发布于 2026-10-25）。

- 官方项目：https://github.com/vgmstream/vgmstream
- **指定官方发行版：https://github.com/vgmstream/vgmstream/releases/tag/r2168**
- 官方 ZIP：https://github.com/vgmstream/vgmstream/releases/download/r2168/vgmstream-win64.zip
- 原始 ZIP 大小：4,574,355 字节；SHA-256：`692d45070852a35c1fa42726aa3c9de528e44eec925d37d99b1074256b99a229`
- 13 个原包文件逐字节保留于 `tools/vgmstream/`：vgmstream-cli.exe、9个 DLL、COPYING、README.md、USAGE.md。官方 EXE PE Machine=0x8664（x64）。编译/发布自动复制到 `app/tools/vgmstream/`，启动默认优先使用该路径；手动解码器入口仅供可选替换，本次会话可指定，重启默认恢复内置版本。不会搜索其它工具的索引旁解码器，不自动下载、不修改系统 PATH 或注册表、不要求管理员权限。
- vgmstream 自身许可见原包 COPYING；配套 DLL 仍受各自许可证约束。上游 r2168 源码：https://github.com/vgmstream/vgmstream/tree/r2168 ，构建说明：https://github.com/vgmstream/vgmstream/blob/r2168/doc/BUILD.md 。本次保留完整上游发行包文档，尚未核实全部第三方 DLL 的对应源码和再分发义务；公开发布含二进制的发行包前需补齐适用许可、对应源码或书面提供方式等要求。SCSP Music Player 自有代码 GPL-3.0 不改变这些第三方组件的许可证。
- 感谢 vgmstream 项目及其开发者。本版未运行 Windows EXE，文件完整性验证并不等于安全审计或真实解码兼容性测试。

---

# V0.4.2.3-dev 源码技术说明

- `engine/download_transport.py`：新增标准库 HTTP/1.1 直接 HTTPS 连接复用，每个 worker 独立实例，固定源及路径前缀、默认 TLS 验证、无重定向；未完整消费响应时丢弃连接，关闭时释放 socket。检测配置代理则回退 urllib 原网络路径，不实现代理隧道池。直接路径非跨 CDN 复用。无新依赖。
- `engine/target_download.py`：有界 ThreadPoolExecutor（1/2/4），共享任务分派、取消及冷却门，单文件128 KiB 流式下载及发布方式保留。全局限流等待，遇不可恢复错误停止整个任务的后续分派，已有在途请求有机会先返回，不能保证立刻中断阻塞读。共享锁保护进度、逐文件结果和计数；失败、取消及重试清除对应部分字节，不影响其他任务；心跳刷新空闲时速度。确认指纹包含 workers；CLI 计划增加按类别文件统计，AWB 从所属组归类，重复封面按唯一资源键去重。历史注入式 fetcher 测试仍串行；旧 fetch/publish 保留供历史测试。生产只使用 stream_publish。
- `src/DownloadForm.cs`：1/2/4任务下拉，默认4；按 Gakumas V0.1.4.3-dev DownloadForm.cs 的分类汇总思路改为汇总和异常，Windows CRLF 正规化，保留速度、ETA、进度条及确认。FILE JSON 事件从子进程收集，默认不显示成功/跳过项，最终在便携根 `data/downloads/` 保存 TXT/JSON；取消时可能只含部分事件。`src/IndexEngine.cs` 排除 FILE 事件进入错误文本。MainForm 仅改分类文字、版本标题；csproj 仅更新版本。
- `engine/test_concurrent_download.py`：12项新增测试，使用环回 HTTP/1.1 服务器及注入 HTTPConnection 工厂，不请求真实 CDN，不属于 TLS 实网测试。`tests/test_v0423_contract.py`：3项静态检查；旧测试适配结构化事件、版本及布局变化。
- 本次直接读取 Gakumas V0.1.4.3-dev ZIP 的 DownloadForm.cs，复用其分类汇总思路；并发与长连接是 SCSP 本次独立实现，不声称来自 Gakumas 原版。未修改 Gakumas 项目、未推送 GitHub。

---

# V0.4.2.2-dev 源码技术说明

- `engine/target_download.py`：新增 `stream_publish`、`DownloadStats`、`FileCancellation`、`valid_header`，生产 execute 使用流式写入；保留旧 fetch/publish 供旧测试注入路径使用，非 GUI 正常下载路径。参考 Gakumas V0.1.4.3-dev 源码（GPL-3.0），采用128 KiB 分块、同目录临时文件、边写入边校验、无覆盖发布；保留 SCSP URL/索引/资源头及 SHA-256 规则，不照搬 Gakumas MD5。HTTP 401/403 不重试；原暂时性错误重试机制保留，长 Retry-After 或非数字形式不提前重试。正常下载不执行每文件 fsync。下载任务复用 opener 对象，不保证底层连接复用。串行，不增加并发。
- `src/DownloadForm.cs`：解析 DOWNLOAD JSON 行，按缺失资源计算总进度，统计接收速度/平均速度/耗时/ETA，日志中文化；保留确认、指纹、类别选择及取消。新增一行统计，旧「校验进度」不再使用。
- `src/IndexEngine.cs`：下载子进程专用取消标志，优先协作退出，25秒后强制终止兜底；标志位于现有便携会话 TEMP，finally 尝试清理。阻塞/异常退出仍可能有 .part 残留。
- `src/MainForm.cs`、`engine/music_index.py`：仅改版本标题或伴奏显示文字，不改变分类、播放和布局。
- `src/SCSPMusicPlayer.csproj`：版本号0.4.2.2，依赖不变。`engine/test_stream_download.py` 新增10项生产流式路径测试；`tests/test_v0422_contract.py` 新增2项静态检查，更新旧版版本号与行布局断言。
- 不修改 Gakumas 工程，不推送 GitHub；不附带实际游戏资源或私人索引。保留原许可、上游文件、音频/封面/滚动模块。

---

# V0.4.2.1-dev 源码技术说明

- `src/DownloadForm.cs`：删除 testOne 字段、按钮栏引用、输入禁用列表引用、`--one` 参数及单组提示；修复 Summary 首行换行转义。保留四类选择、默认选项、确认、计划指纹、取消与日志。
- `src/MainForm.cs`：底部 Panel 与 FlowLayoutPanel 禁用 AutoScroll；FitBottom 使用实际宽度、Padding、seek 高度和 GetPreferredSize 计算高度，防止布局重入；SizeChanged、Layout、Shown 及 DpiChanged 驱动更新。限制长曲名标签最大宽度。未改变播放/导出/列表逻辑。
- `src/SCSPMusicPlayer.csproj`：版本 0.4.2.1，无新增依赖。更新历史静态测试的版本及 UI 断言；新增 `tests/test_v0421_contract.py`。
- 下载引擎、资源索引、封面解析、音频引擎、歌曲网格、便携配置、依赖与许可证保持原样。CLI `--one` 保留，不再从普通界面调用。
- Gakumas V0.1.4.3-dev 原始 DownloadForm.cs 的类别数组包含 MP3/PNG 和 ACB/AWB/AssetBundle；本次不改变游戏专用分类规则。仅本地源码审计，无外部网络访问。

---

# V0.4.2-dev 源码技术说明

- `engine/music_index.py`：新增共用 bank_category/parent_code，依据上游 resource_taxonomy 严格分类；按主歌曲、伴奏候选、BGM 顺序生成清单。Category 为可选 JSON 字段；音轨仍为 1。ACB/AWB 配对、资源定位及 prepare 原逻辑保留。
- `engine/target_download.py`：共用分类器，四类选择、伴奏共享封面、BGM 不强制寻找编号封面，计划新增 category_groups。保留默认旧 CLI 类别、`--code` 测试入口、计划指纹、文件去重及无覆盖发布。单组选择优先主歌曲、伴奏候选、BGM。封面为独立类别。
- `src/DownloadForm.cs`：在原 Gakumas 适配窗口中移除内部代码行，加入四类复选项及类别组数；只默认勾选主歌曲/封面，单组测试默认开启。
- `src/Library.cs` / `MainForm.cs`：适配 Gakumas V0.1.4.3-dev 的 category ComboBox、MusicCategory/Matches 思路及忙碌期控件管理，明确 SCSP Category 值、兼容旧清单 ID。保留原播放方法和导出方法。
- `src/PublicBgmCover.cs`：自制公共封面缓存，保留 NativeCovers 完全不变。公共图不属于真实游戏封面，原生封面报告计数不含公共图。
- `src/SCSPMusicPlayer.csproj` 只更新版本号；未引入新包。
- `engine/test_music_categories.py`、`tests/test_v042_contract.py`、`tests/Program.cs`：新增分类、跨根配对、去重、下载/读取、UI 静态和 C# 分类契约测试；旧版本号静态断言更新。

来源：用户提供的 SCSP V0.4.1-dev、Gakumas V0.1.4.3-dev 和 SCSP-Resource-Downloader 0.1.6。GPL-3.0 及上游声明保留；游戏分类规则来自已存在的 resource_taxonomy，不把 Gakumas 的 MP3 命名规则搬入 SCSP。19 个受保护文件逐字节一致（见 VALIDATION）。未推送 GitHub。

---

# V0.4.1-dev 源码技术说明

## 来源与实际复用

- SCSP V0.4.0-dev：本次基线，原始下载协议和文件保护保留。用户实机截图显示 Ambitious Eve 封面与播放进度，单首定向下载及使用链路获验证；尚不能推断192首全部成功。
- 用户上传 Gakumas_Music_Player_V0.1.4.3-dev(1).zip（51个 ZIP 条目，CRC 检查通过）：`src/DownloadForm.cs` 直接适配，复用 TableLayoutPanel、CheckedListBox、ProgressBar、日志、按钮及异步任务结构；`src/MainForm.cs` 参考并适配工具栏顺序、ChooseExtra/OpenDownload/LoadIndex；`src/PortablePaths.cs`、`tools/PortableBuildEnv.bat` 逐字节复用；`src/Program.cs` 只适配产品名。保留 GPL-3.0；作者项目 https://github.com/branch2026/Gakumas_Music_Player 。
- SCSP-Resource-Downloader v0.1.6：原工程的 scsp_download.py/resource_taxonomy.py/audio_companions.py 保留。没有复制 Gakumas 的 MP3/PNG 下载引擎、资源分类或音频实现。

## 变更

| 文件 | 实现 |
|---|---|
| src/DownloadForm.cs | Gakumas 窗口直接适配；三个路径初始为空、两个可选类别、歌曲代码、默认单首组、重新规划确认、校验进度、日志；旧 SCSP 指纹保护保留 |
| src/MainForm.cs | 工具栏对齐、独立目录入口、合并读取、下载后可选择刷新、资源目录默认留空、配置旧路径兼容 |
| engine/music_index.py | --extra-root；按资源键分别查找主音频、AWB、封面；双根有效候选检查、去重；prepare/payload 不改 |
| engine/target_download.py | --local、--categories；独立目录与本地目录同时校验、只下缺项；指纹覆盖类别/路径/状态；文件完成进度 |
| src/PortablePaths.cs / tools/PortableBuildEnv.bat | Gakumas 文件逐字节复用；运行及构建临时文件/配置/缓存隔离 |
| src/PlayerSettings.cs / Program.cs | 根目录配置及启动初始化、正常退出清理 |
| Build_and_Start.bat / Run_SelfTest.bat | 调用局部环境脚本；不改系统级环境变量 |
| tests/LibraryTest.csproj、tests/test_v038_contract.py、tests/test_v040_contract.py、engine/test_target_download.py | 新增及更新检查；C# 自测链接新模块 |
| csproj、.gitignore | 版本0.4.1、忽略缓存和独立资源；三项依赖版本不变 |

不变文件：Audio.cs、NativeCovers.cs、SongGrid.cs、SongGridLayout.cs、SmoothScroll.cs、PlaybackEndPolicy.cs、IndexEngine.cs、Library.cs、ResourceScan.cs、scsp_download.py、resource_taxonomy.py、audio_companions.py、NuGet.Config、LICENSE，共14项逐字节一致。SCSP 下载 fetch/publish 保持原协议与无覆盖发布，新增计划/执行的本地资源判断。旧版单目录索引行为保留；双根检索先查游戏，再查独立目录，若资源缺失、大小/已知文件头/可用 SHA-256 不符则查下一根。单一索引对应版本，不自动协调跨版本 Catalog。

## 边界

无 Windows GUI/.NET SDK；未重新编译、未联网下载，不承诺新界面视觉效果或全部实际歌曲完整。顺序下载、按文件完成显示进度，不承诺实时速率或多线程；无 SHA-256 的真实索引只能基础检查。取消可能残留 .part，索引不会识别。新版本未实现 BGM、伴奏分类、自动索引、无 Python 构建。保留 V0.4.0-dev 直接回退。

以下为历史源码说明。

---

# V0.4.0-dev 源码说明

新增 `src/DownloadForm.cs` 和 `engine/target_download.py`，下载协议参考工程中原有 SCSP Downloader GPL-3.0 实现；Gakumas 为交互设计参考，本次未取得其子目录源码。修改 `MainForm.cs`、`IndexEngine.cs`、`PlayerSettings.cs`、csproj 及测试。保留原音频、封面、索引及滚动核心。计划指纹、目录标记、长度/资源头及可选 SHA-256 验证、无覆盖发布、失败停止与重新规划见开发档案第31章。无新增依赖。下方为旧版技术记录。

---

# Source and license notices

SCSP Music Player V0.2.2-dev adapter and original player source provided under GPL-3.0. See LICENSE.

Vendored unmodified Python files from SCSP-Resource-Downloader v0.1.6, commit 0b14563ddc8d0ba65c0d9b6ee3a97307c83ba3d3, patchouliwxy: https://github.com/patchouliwxy/SCSP-Resource-Downloader/tree/v0.1.6 (GPL-3.0): `engine/scsp_download.py`, `engine/resource_taxonomy.py`, `engine/audio_companions.py`. Original upstream license included. `music_index.py` is a new adapter; its texture_image function is adapted from upstream `scsp_image_preview.py`. The adapter uses local files only, and does not call upstream CDN or index download routines. The pair lookup follows the upstream exact same-name sidecar logic; no matching by hash guess. MirishitaMusicPlayer v1.8.1 is a UI design reference only; no code copied from it. NAudio is restored using NuGet; UnityPy/Pillow/lz4/cryptography are optional external dependencies. No game content, external executables, or actual game index shipped.

## V0.2.3-dev
实际输入：用户提供的 game 2.20.0 official-current-index.json（194507 条）及 SCSP_index_report_v022(1).json（192 项）。严格匹配 `music_jacket_<无前导零正整数>.png`；共有 193 个不同数字编号条目，192 个音乐代码各匹配唯一条目，均 resource_type=1。非数字 music_jacket_shinyrunway.png 不自动关联。继续使用既有 decode_asset 与 texture_image；不改音频准备算法。安装直接依赖版本取自上传的 SCSP-Resource-Downloader v0.1.6/source/requirements.txt，未声称已验证 Windows wheels。

## V0.2.4-dev
仅新增项目内安装/卸载辅助脚本及版本显示；依赖清单、原有资源引擎、音频和封面提取逻辑不变。保留 v023 内部就绪标志及封面缓存协议以兼容现有代码。

## V0.2.5-dev
仅变更安装器、依赖清单（新增 tpk_ar==0.2.4）、依赖自检、测试及版本标识。tpk_ar 官方 PyPI 发布页：https://pypi.org/project/tpk-ar/0.2.4/ ，源码包构建例外仅针对 tpk-ar；保持原有音乐和封面引擎不变。

## V0.3.0-dev
重新检查用户提供 MirishitaMusicPlayer v1.8.1 的 `AssetsTools/UnityHelpers.cs`、`PinnedBitmap.cs` 和 csproj。仅参考公开 API 的调用思路及 BGRA 上下翻转逻辑，不复制该项目源码。独立实现 `src/NativeCovers.cs`。参考 AssetsTools.NET 官方 Wiki：https://github.com/nesrak1/AssetsTools.NET/wiki/Decoding-Texture2Ds 与 Bundle file reading 页面。NuGet： https://www.nuget.org/packages/AssetsTools.NET/3.0.5 和 https://www.nuget.org/packages/AssetsTools.NET.Texture/3.0.2 （MIT）。Texture 3.0.2 依赖 AssetsTools.NET >=3.0.0 及 AssetRipper.TextureDecoder >=1.3.0。NAudio 原版本不变。Python 原封面实现已从 adapter 删除；保留 upstream 核心库及音频准备逻辑。旧版历史段落保留，仅描述旧版。

## V0.3.1-dev
仅修改 MainForm 的分页/列表展示、版本标识和报告默认文件名，以及 csproj 版本号；资源索引、封面解析、音频和导出实现不变。

## V0.3.2-dev
基于 V0.3.1-dev，移除底部停止按钮，调整 Audio.Seek 和 MainForm 进度条交互。使用独立的新 WaveOutEvent 和 AudioFileReader，不重解码游戏资源。MirishitaMusicPlayer V1.8.1 PlayerForm.cs 的 SeekBar_Scroll 仅作参考，其 SongMixer 与本程序 AudioFileReader 架构不同，不直接复制。资源索引、音频准备和 WAV 导出及原生封面模块不变。

## V0.3.3-dev
基于 V0.3.2-dev 增加单曲循环及移除未分类显示开关。WaveOutEvent.PlaybackStopped 只记录当前输出的结束通知；UI 定时器检查自然 EOF、播放意图和循环开关，使用原 Seek 的重新打开策略重播已准备好的音频。无新依赖，不复制其他项目代码。

## V0.3.4-dev
仅修改 MainForm 的歌曲卡片、控制栏、导出确认文案、报告文件名及项目版本号。保留 Song.Subsong、原生索引默认音轨 1 和导入清单的音轨选择，保留内部诊断字段。Audio.cs、NativeCovers.cs、全部 engine 文件及依赖版本未改。

## V0.3.5-dev
重新检查用户提供的 MirishitaMusicPlayer v1.8.1 `Forms/SongSelectForm.cs` 与 `.Designer.cs`：原项目同样使用 FlowLayoutPanel + AutoScroll，每首歌主要创建一个 PictureBox，并在后台工作任务中构造列表。未发现该处有虚拟化机制。本次不复制其源码，也不照搬其布局；独立实现 SongGrid.cs 和 SongGridLayout.cs，单画布虚拟绘制、独立 VScrollBar、有限缩略图 LRU。MainForm 保留原播放、导出、索引、筛选函数；仅调整列表接入、版本和报告文件名。

## V0.3.6-dev
以 V0.3.5-dev ZIP 为基线。根据用户 59 秒滚动测试反馈及实际 SongGrid.cs 审计，移除绘制路径的 Image.FromFile、160→154 二次缩放和 96 项 LRU 淘汰；独立实现后台分批 154px 缩略图预加载，全部保留于当前歌曲库内存中。新增 SmoothScroll.cs 的纯数学计算，UI Timer 仅驱动滚轮；原生 Scroll 事件/ValueChanged 直接定位，避免滑块追赶动画。SongGridLayout.cs 不变。MainForm 只更新版本、报告名和 Render 的歌曲库参数。无外部新增源码或依赖。

## V0.3.7-dev
以 V0.3.6-dev 原 ZIP 为基线。SongGrid 单独分发鼠标单击事件；MainForm 在 SelectSong 关闭旧音频之前记录 PlaybackState.Playing，仅在该状态自动调用既有 Play()。键盘、双击、滚动保持既有逻辑。无新依赖或外部代码。

## V0.3.8-dev · 姊妹项目通用功能移植
直接基线：V0.3.7-dev 原 ZIP。实际重新阅读 Gakumas V0.1.4.2-dev 的 `src/PlayerSettings.cs`、`src/MainForm.cs`、`src/Audio.cs`、`src/PlaybackEndPolicy.cs` 和 `VALIDATION.md`（2026-12-01）。
参考源码：
- https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/src/PlayerSettings.cs
- https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/src/MainForm.cs
- https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/src/Audio.cs
- https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/src/PlaybackEndPolicy.cs
- https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/VALIDATION.md
同一 GPL-3.0 姊妹项目，参照其完成信号、重播与设置保存设计，适配 SCSP 的既有操作约定。新增 PlayerSettings.cs、PlaybackEndPolicy.cs；修改 Audio.cs 的播放状态前半段、MainForm.cs 的设置/工具栏/状态显示；不复制 Gakumas MP3/PNG 处理、独立库或下载代码。Gakumas 手动跳到末尾的循环行为和自然结束后选曲自动播放不移植，保持 SCSP V0.3.7 的行为。Audio.Prepare、Audio.Export 和 MainForm 的导出方法均与直接基线相同。Demo 仅迁移至测试目录，夹具字节不变。第三方组件无变化。新增 .gitignore 排除本地路径与构建缓存。真实 Catalog 和用户报告只用于回归，不随包公开。


## V0.4.2.5-dev 来源与实现边界
- 完整基线 V0.4.2.4.1-dev；用户实际提供 scsp-index.json 2.20.0/20006550，研究规则基于其资源索引及既有 music_index.py 分类。未复用其它项目的 BGM 映射或编造曲名。研究工具使用原有 local_path/payload、decode_bank.metadata 机制，新增独立扫描与 tkinter GUI。
- 源码新增 engine/bgm_research.py、engine/bgm_research_gui.py、engine/test_bgm_research.py、BGM_Research.bat；C# 仅改 MainForm 标题和 csproj 版本号。两个旧版静态版本断言随版本更新。
- 官方内置 vgmstream r2168 Windows x64 https://github.com/vgmstream/vgmstream/releases/tag/r2168 ，用户上传发行包全部13文件逐字节一致，原ZIP SHA-256 692d45070852a35c1fa42726aa3c9de528e44eec925d37d99b1074256b99a229。继承上一版第三方许可注意事项。
- 研究报告只证明索引线索和本地探测结果；不声称 UI 图标为封面。没有实际 BGM 音频或 Unity 图集，无法确定音轨总数、正式标题及封面映射。无网络请求、无资源自动下载，原 C# 播放器不调用研究模块。

## V0.4.2.5.1-dev 姊妹项目源码审查
- 用户上传 `Gakumas_Music_Player_V0.1.4.3-dev(1).zip`：`engine/gakumas_index.py` 的 `cover_name`、`cover_candidates`、`build` 和 `checked_copy`，以及 `engine/gakumas_download.py` 的 `select`。明确公共封面名 `img_general_music_jacket_bgm-01.png`；唯一记录、大小/MD5/PNG头、缓存复用。这次借鉴验证与关联设计，不复制 Gakumas 游戏资产，也不将 Octo 规则套用到 SCSP。Gakumas 项目：https://github.com/branch2026/Gakumas_Music_Player 。
- 新 `engine/bgm_candidates.py`、`engine/bgm_enhanced_gui.py` 复用 SCSP 已有 `target_download.py` 的 execute/stream_publish（通过可选校验回调扩展研究类型，默认行为保留）、`bgm_research.py`、`decode_bank.py`（可选严格来源标志）、`NativeCovers.cs` 的现有 Texture2D 解码。没有额外第三方代码包。主数据 raw bytes 仅获取/导出，未增加解析依赖。图集内 Sprite 关联待验证。
- vgmstream 固定官方 r2168：https://github.com/vgmstream/vgmstream/releases/tag/r2168 。原始 ZIP SHA-256 `692d45070852a35c1fa42726aa3c9de528e44eec925d37d99b1074256b99a229`；13 文件逐字节保留，适用许可证及再分发义务见前版说明。
