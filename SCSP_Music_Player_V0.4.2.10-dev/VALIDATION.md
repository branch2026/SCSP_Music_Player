## V0.4.2.10-dev

基线为 V0.4.2.9-dev ZIP。126/126 Python、35/35 静态契约（新增4项）首次运行通过。四个旧方法整行字节对照一致；全部原有生产源码除 MainForm 与项目版本外逐字节相同；原开发历史作为完整前缀保留。详见 `validation/v04210-byte-comparison.json`、`v04210-python.log`、`v04210-static.log`。

无.NET SDK/Windows；未执行编译、实际GUI按钮可见性、播放、下载、导出或封面渲染。此前验证日志为历史证据，不视为本版实机复验。解码器条件检查只在启动时验证内置EXE存在，不验证DLL或实际解码。

---

## V0.4.2.9-dev

基线 ZIP 为用户重新上传的 V0.4.2.8-dev，185 个文件；ZIP CRC 全部通过。原基线 126 Python / 31 静态测试均通过；修改后 126 Python / 31 静态测试均通过。新增断言覆盖普通 BGM 无候选状态、展开子音轨无封面、RUNWAY 主题封面候选保留、旧分类图调用和报告字段移除。首轮新增断言误遍历含缺失资源的诊断记录，引发 KeyError；修正测试仅检查已入库歌曲对应记录，产品逻辑无改动。保留首轮日志及最终日志。

C# 自检新增旧清单 v2 分类封面引用忽略、原版图引用保留、音轨字段保留和旧缓存文件不删除的用例；无 .NET SDK，未实际执行。原有 SongGrid 无封面分支和 NativeCovers 原版提取器未改。文件级 SHA-256 差异核查见 `validation/v0429-byte-comparison.json`。未重新获取真实索引、CDN 或游戏资源，未进行 Windows 编译、播放、导出、实际封面渲染。此前真实索引验证日志仍是历史证据，不视为本次复验。

---

## V0.4.2.8-dev

126 Python +31静态测试通过；无映射真实索引对照、586条目/649文件占位回归、29 Bundle/480对象/98纹理/6像素对照、539实际剧情样本复验。21图集427项索引调查；23包缺失、普通BGM封面、Windows编译及试听未验证。详见validation/v0428-*。

---

## V0.4.2.7.2.1-dev

123 Python + 30 静态测试；29实际Bundle、480精确对象、98实际纹理、6历史图像逐像素一致、56跨包引用、故障注入和复跑一致、539剧情及586/649索引占位回归、Linux Tk GUI启动关闭通过。23缺失资源、普通BGM封面、Windows编译/播放及实际CDN获取未验证。见 validation/v042721-*.

---

## V0.4.2.7.2-dev

114 Python + 30 静态测试通过；26真实历史Bundle解包检查；539剧情样本复验；586/649离线回归。Windows/CDN/UI运行时未验证。见 validation/v04272-*。

---

# SCSP Music Player V0.4.2.7.1-dev

105项Python+30项静态测试通过；10真实样本复跑、6二进制重编码、10本地样本复用零网络、4报告确定性验证、586/649离线索引回归、Linux Tk启动关闭通过。初次依赖表固定长度解析不支持及旧版本号断言失败保留日志。未验证Windows编译及606项实际CDN下载。

---

# SCSP Music Player V0.4.2.7-dev · BGM 原版资源关联专项研究版

请先阅读 `CURRENT_VERSION_zh-CN.md`。新增 `BGM_Relation_Research.bat`，只研究原版资源，不修改现有封面。68条音轨有原曲代码候选；606项剧情数据候选。普通BGM原版封面尚未证实，实际剧情样本待获取。

---

92项 Python 与30项静态检查通过；Linux Xvfb 窗口启动/关闭通过；同版真实索引586项、649文件离线回归通过；四份研究输出独立复跑逐字节一致。未测试真实剧情样本下载、Windows 编译及播放。日志见 validation/v0427-*.log、real-index-result-v0427.json 与 bgm-relation-20006600/。

# SCSP Music Player V0.4.2.6.1-dev · BGM 封面显示优化版

原版资源封面优先，普通 BGM 在未提取到原版封面时使用按包名分类的自制文字占位图（明确标注非原版）。保留 BGM 多音轨、SHINY RUNWAY 与既有下载机制。普通 BGM 的游戏原版封面仍未确认。本版源码及离线检查通过，Windows 编译、图片渲染和播放待实机验证。见 `CURRENT_VERSION_zh-CN.md`、永久档案第48章及 `validation/`。

---

# SCSP Music Player V0.4.2.6-dev 验证

本轮最终 Python 83/83、静态契约 27/27；实际资源索引及 Extractor 输出离线测试 PASS_OFFLINE_METADATA（586唯一条目、93映射、71 BGM包指纹、649文件下载计划）。稀疏签名/尺寸占位文件不是真实音频或图像，不能证明内容哈希、实际解码、封面或真实下载成功。当前环境无 dotnet 和 Windows，未完成 C# 编译与实际 GUI/播放/导出。详见 `validation/` 日志与永久档案第47章，保留首次失败记录。以下为历史验证说明。

---

# SCSP Music Player V0.4.2.4.1-dev

## V0.4.2.4.1-dev · 编译修正版（2026-12-02）

以 V0.4.2.4-dev 完整源码为基础，修复用户 Windows 实机编译报告中的 CS7036（`src/IndexEngine.cs(6,91)`）：`RunAudio` 调用 `RunScript` 时漏传必需的第四个参数 `Action<string>? progress`。可空不等于可省略；本版显式传入 `progress:null`，不改变音频解码执行行为。其他两个调用原本已传入 progress。7项 CS1690 是 `SongGrid.layout` 相关编译警告，与本次阻塞编译的错误不同；本版不修改已实机验证的滚动模块，也不声称这些警告已消除。

本版仅修复上述调用、调整窗口标题和 InformationalVersion（程序集数字版本仍为 0.4.2.4）、添加两项针对性静态回归检查并更新文档。所有 Python 引擎、音频逻辑、并发下载、封面与滚动代码、构建脚本和官方 r2168 原始13文件保持不变。仍内置用户提供的 vgmstream 官方 r2168 Windows x64 发行版：https://github.com/vgmstream/vgmstream/releases/tag/r2168 。完整来源、SHA-256 及许可证说明见下方原版记录。

本次重新运行 Python 引擎 58/58、静态及滚动检查 27/27（含新增2项），合计85/85。当前环境无 .NET SDK、C# 编译器及 Windows，未进行实际 C# 编译，不能保证全部编译错误均已排除。用户需解压至新目录，运行 `Build_and_Start.bat` 实机复验。无需更换 SDK、解码器或重下游戏资源。V0.4.2.3-dev 仍为实机稳定下载回退基线。V0.4.2.4-dev 原版保留，但实机编译失败，不作为稳定版。

---

以下为 V0.4.2.4-dev 及更早的历史说明。

# V0.4.2.4-dev 验证报告

| 项目 | 结果 |
|---|---|
| Python 引擎测试 | 58/58（46旧 + 12新） |
| 静态/滚动模型检查 | 25/25（23旧 + 2新） |
| 合计 | 83/83 |
| ACB正常、ACB失败AWB回退、坏WAV、双失败、无AWB、元数据失败、非默认音轨保护 | 模拟CLI测试通过（非真实vgmstream） |
| 旧名称表同游戏版本跨资源版本、错误ID、不同游戏版本、非法表 | 通过 |
| scsp-index.json | 194,545 条，2.20.0 / 20006550 |
| song-names.json | 192 名称，2.20.0 / 20006500 |
| 实际索引+实际名称表匹配 | 192/192歌曲、64/64伴奏；71 BGM 不适用名称表 |
| 四类下载计划 | 327组 / 554文件 / 1,096,923,474字节；规划问题0 |
| 模拟本地资源定位及封面关联 | 327/327音乐包、256/256封面关联（不是实际纹理解码） |
| 已有资源跳过 | 554/554（模拟文件） |
| r2168 用户原始ZIP SHA-256 | 与此前核实官方值一致 |
| r2168 ZIP成员 | 13/13逐字节相同，9 DLL、x64 PE头检查通过 |
| 17个关键保护文件 | 逐字节一致 |
| .NET Windows 编译、r2168 真机启动、真实BGM解码及音轨计数 | 待验收 |

本次真实索引回归使用按原名、原大小构造的稀疏模拟资源文件，未访问 CDN、未真实解码游戏音乐或图片。没有 .NET SDK、Windows 或 Wine，未执行 C# 自测或 GUI。Python 解码测试使用模拟 CLI 返回元数据和人工生成的 PCM WAV，不能代替真实音频。名称匹配不等于从新版本官方主数据验证名称未改。取消强杀可能缺报告。内置上游文件完好不等于完成所有第三方再分发义务。

上一版用户实机验收：2.20.0、四并发、554/554成功、0失败、0未处理、1,046.11 MiB，平均4.48 MiB/s，耗时3分53秒；上一版串行截图约1.00 MiB/s，非严格同条件对比。视频中327包显示，歌曲及伴奏部分正常；BGM `bgm_adv_2025`、`bgm_adv_s44_01120100`、`bgm_stream` 播放失败，提示 bank has no subsongs。以上为用户实机反馈，不是本次开发环境的测试结果。

保护对比：`engine/target_download.py`、`engine/download_transport.py`、`engine/scsp_download.py`、`engine/resource_taxonomy.py`、`engine/audio_companions.py`、`src/NativeCovers.cs`、`src/PublicBgmCover.cs`、`src/SongGrid.cs`、`src/SongGridLayout.cs`、`src/SmoothScroll.cs`、`src/PlaybackEndPolicy.cs`、`src/PortablePaths.cs`、`src/PlayerSettings.cs`、`src/Library.cs`、`Build_and_Start.bat`、`tools/PortableBuildEnv.bat`、`LICENSE`。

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

# V0.4.2.3-dev 验证报告

## 实际执行

| 项目 | 结果 |
|---|---|
| Python 引擎测试 | 46/46 通过（旧34 + 新12） |
| 静态集成和滚动模型 | 23/23 通过（旧20 + 新3） |
| 合计 | 69/69 |
| 环回 HTTP/1.1 串行8文件 | 1个实际连接，峰值1任务 |
| 环回 HTTP/1.1 两任务8文件 | 2个实际连接，峰值2任务 |
| 环回 HTTP/1.1 四任务8文件 | 4个实际连接，峰值4任务 |
| 429长等待、403、302、错误主机、取消、重试进度 | 测试通过 |
| 共享冷却门、代理回退选择、拒绝8任务 | 测试通过 |
| 真实历史2.20.0 Catalog 默认计划 | 192组/384文件/608,668,214字节，与旧版一致 |
| 全选计划 | 327组/554文件/1,096,923,474字节，与旧版一致 |
| 四类文件数 | 歌曲192、伴奏64、BGM106（71组含35 AWB）、封面192 |
| 资源明细、顺序及未规划问题 | 与 V0.4.2.2-dev 一致 |
| 14个受保护源码/配置 | 逐字节一致 |

环回模拟注入 HTTPConnection，不验证真实 CDN TLS、代理或速度。46项引擎测试与23项静态检查不是 Windows C# 编译，当前环境没有 SDK。未执行 Windows 下载窗口、真实声卡、游戏音频或 CDN 测速。用户 V0.4.2.2-dev 截图显示平均约1 MiB/s，不是本版测速结果；Gakumas 录像下载阶段100倍速，不用它推算真实下载速度。须同条件实机比较1/2/4并发。代理路径可能不支持长连接；服务器关闭连接时也不能保证复用。强制进程结束可能残留 .part 或造成报告不完整。无新增依赖。

保护对比：`src/Audio.cs`、`src/NativeCovers.cs`、`src/SongGrid.cs`、`src/SongGridLayout.cs`、`src/SmoothScroll.cs`、`src/PlaybackEndPolicy.cs`、`src/PortablePaths.cs`、`engine/scsp_download.py`、`engine/resource_taxonomy.py`、`engine/audio_companions.py`、`engine/music_index.py`、`Build_and_Start.bat`、`tools/PortableBuildEnv.bat`、`LICENSE`。

---

# V0.4.2.2-dev 验证报告

## 实际执行

- Python 引擎：34/34（原24项 + 新增10项流式路径测试），均通过。使用模拟 HTTP 响应测试分块限制、正常下载、短/超长/坏头/坏 SHA-256、无哈希、取消清理、拒绝覆盖、重试及403、429长等待、生产 execute 进度、重试字节回退及取消标志。
- 滚动模型与静态集成：20/20（原18项 + 新增2项），均通过。合计54/54。静态检查不等于 C# 编译或 GUI 测试。
- 真实历史 2.20.0 Catalog 空目录规划：默认192组384文件608,668,214字节；四类327组554文件1,096,923,474字节；未规划问题0。仅离线读取索引，未访问真实 CDN。
- 核心保护对比：Audio.cs、NativeCovers.cs、SongGrid.cs、SongGridLayout.cs、SmoothScroll.cs、PlaybackEndPolicy.cs、PortablePaths.cs、scsp_download.py、resource_taxonomy.py、audio_companions.py、Build_and_Start.bat 与 V0.4.2.1-dev 逐字节一致。
- 未进行 .NET 实际编译（当前环境无 SDK）、Windows 下载窗口渲染、真实网络下载速度对比或声卡测试。不能保证明显提速，也不保证阻塞期间实时统计持续刷新；取消兜底强制退出可能残留 .part。

---

# V0.4.2.1-dev 验证报告

## 本次实际执行

- Python 资源引擎测试 24/24；滚动模型及静态集成检查 18/18（新增3项），合计42/42。
- 真实 2.20.0 索引离线规划：默认歌曲+封面 192组/384文件/608,668,214字节；四类全选 327组/554文件/1,096,923,474字节，冲突0（空目录）。无真实联网下载。
- 真实索引扩展名审计：194,507项；MP3/WAV/OGG均0，ACB 10,342，AWB 35，PNG 54,398，PNG resource_type 均1。扩展名不等于文件实际编码，也不推断容器内部全部格式。
- 未安装 .NET SDK，本次未执行 C# 实际编译、WinForms 布局、DPI、声卡或真实下载测试。底栏动态高度方案需在 Windows 下验证；静态检查不能证明滚动条修复实机成功。
- 回退 V0.4.2-dev，保留 V0.4.0-dev 已验证下载基线。既有实机反馈不等于新版验收。

---

# V0.4.2-dev 验证报告

## 实际执行
- SCSP V0.4.1-dev 与 Gakumas V0.1.4.3-dev ZIP CRC 核验（见历史记录及本版核验）。
- Python 引擎 24/24：旧 20、新增 4；模拟文件及网络。
- 滚动模型、静态集成 15/15：旧 12、新增 3；首次旧版本号断言失败，更新为 0.4.2 后通过。
- 真实 2.20.0 Catalog 194,507 条，四类下载计划 327 组/554 文件/1,096,923,474 字节，问题0。旧默认规划与 V0.4.1-dev 原计划文件顺序、键及状态一致（384 文件、608,668,214 字节）。
- 554 个按索引大小构造、带模拟资源头的稀疏文件分布于游戏根及独立根；327 项分类正确（192/64/71），256 次编号封面定位成功，重新规划全部554个跳过、缺失0、冲突0。无真实音频或纹理解码。
- 19 个受保护文件与基线逐字节一致：
- `src/Audio.cs`
- `src/NativeCovers.cs`
- `src/SongGrid.cs`
- `src/SongGridLayout.cs`
- `src/SmoothScroll.cs`
- `src/PlaybackEndPolicy.cs`
- `src/IndexEngine.cs`
- `src/ResourceScan.cs`
- `src/PlayerSettings.cs`
- `src/PortablePaths.cs`
- `src/Program.cs`
- `engine/scsp_download.py`
- `engine/resource_taxonomy.py`
- `engine/audio_companions.py`
- `tools/PortableBuildEnv.bat`
- `Build_and_Start.bat`
- `Start.bat`
- `NuGet.Config`
- `LICENSE`

## 未执行及边界
- 当前环境无 dotnet SDK，未编译新 C# 源码，未执行 tests/Program.cs 新增的分类测试、Windows GUI 或声卡测试。
- 未访问真实 CDN 或下载游戏内容。Catalog 没有 SHA-256，文件大小/资源头不足以确认完整内容。
- 每包仅默认子音轨 1； `_bgm` / `_inst` 后缀只是候选，不证明纯伴奏。BGM 的完整 Cue 清单、原名及音轨数量待验证；不虚报 327 首完整歌曲。
- 便携性与临时文件行为沿用 V0.4.1-dev；真实设置、系统缓存及下载中断仍需 Windows 验证。
- 公共封面为新生成图片，非游戏原封面；关闭提取封面时不生成。

以下为旧版验证记录。

---

# V0.4.1-dev 验证报告

## 实际执行

| 验证 | 结果 | 范围 |
|---|---|---|
| Python engine unittest | 20/20 | 原索引与下载15项 + 新增类别、跨根准备、跳过本地、损坏文件补缺、路径/指纹5项 |
| Python tests unittest | 12/12 | 滚动模型3、旧功能契约5、更新/新增下载与便携契约4 |
| 真实 Catalog 空目录规划 | 194507条 → 192首 / 384文件 / 608668214字节 | 无联网，无真实音频纹理 |
| 双目录合并 | 192首 / 192张封面定位 | 384个带资源头的稀疏模拟文件分布两个目录，不解码 |
| 重新规划 | 已有384（本地192+独立192），待下载0 | 同上模拟数据 |
| 保护文件比对 | 14项逐字节一致 | 见 SOURCE_NOTES.md |
| Gakumas 直接复用核对 | 2文件逐字节一致 | PortablePaths.cs、PortableBuildEnv.bat |
| 原始历史档案 | 字节前缀完全相同 | 本版只追加第32章 |
| Windows C# 构建、界面、声卡、真实 CDN | 待验证 | 当前环境无 .NET SDK/Windows |

运行命令（工程根目录）：

```text
python -m unittest discover -s engine -v
python -m unittest discover -s tests -v
```

Python 运行测试设置 PYTHONDONTWRITEBYTECODE=1；未安装依赖、未写游戏文件、未向 CDN 发送请求。真实索引统计是此前用户提供的2.20.0资源索引，不代表当前 CDN 资源状况。V0.4.0 的截图确认单首 Ambitious Eve 下载后有封面并可播放，不代替 V0.4.1 的实机验证。旧静态检查因界面字段/设置位置/版本更新首次失败4项，已按实际新契约更新并全通过，不是 Windows 运行错误。

## Windows 验收建议

1. 全新解压，构建；主资源目录默认空，顶部按钮顺序与 Gakumas 对比；下载窗口每次三个路径为空，默认两个类别与单首测试均选中。
2. 游戏目录留空，选择索引和空独立目录，检查计划，单首测试，关闭后确认刷新；验证一张封面和播放；重复检查自动跳过。
3. 使用原 V0.4.0 已下载目录（包含标记和 D），验证识别、无需重新下载；另指定游戏资源根目录与独立根目录，导入后不重复列歌；如果游戏目录已有完整资源，选择该目录生成计划应跳过有效资源。
4. 分别选择音频/封面类型，验证范围和实际缺项；取消、403/404、目录冲突时不得覆盖游戏文件；SHA-256 覆盖为0时不得描述为完整哈希校验。
5. 正常播放、单击切歌、暂停、跳转、循环、导出、最大化平滑滚动回归。退出后检查根目录 config/settings.json、cache/temp 会话清理；构建临时目录保留属预期。
6. 若编译失败，提供完整控制台输出；若下载或合并读取异常，提供下载日志与脱敏索引报告。可立即回退 V0.4.0-dev。

以下为历史报告（仅历史结论）。

---

# V0.4.0-dev 验证记录（2026-12-01）

- Python unittest engine 15/15、tests 10/10，总计 25/25 通过；含 12 项下载模拟及 2 项新增静态集成检查。
- 真实 Catalog 离线规划：192 组、384 文件、608668214 字节，0 冲突、0 未规划、0 SHA-256。首组 001_ambeve，2430361 字节。
- 旧版音频、封面、滚动、资源索引 Python 核心逐字节一致。
- 无 .NET SDK，未编译 C#；未进行真实 CDN 下载、声卡或 Windows GUI 测试。模拟签名不等于真实音频。
- 实机验收：先生成单首计划并核对容量，确认下载，使用下载目录并导入同一索引，测试封面与播放及导出；重新规划确认跳过，测试取消，原游戏目录与原有功能回归。遇到 403/404 停止并提供日志。
- SHA-256 缺失时仅大小及头检查，无法发现所有损坏。取消可能留 .part；不覆盖冲突文件。无双目录合并，未验证无游戏环境。
- 直接回退 V0.3.8-dev。下方为历史验证记录。

---

# V0.3.8-dev 验证记录（2026-12-01）

## 本次实际执行
- Python 资源索引：3/3 通过（原测试）。
- Python 滚动数学模型：3/3 通过（原测试，含 10,000 组输入）。
- Python 静态集成契约：5/5 通过（新增测试；设置、索引选择、演示迁移、结束状态、依赖与工具栏配置）。共 11 项 Python 测试通过。
- 真索引 + 模拟本地文件：用户提供的游戏 2.20.0、194,507 条真实 Catalog，使用旧 V0.2.2-dev 报告重建曲名表并创建 384 个仅长度及文件名正确的稀疏测试文件。192 项歌曲 ID、名称及哈希文件名与报告完全一致，192 项封面定位成功。测试结束清除模拟文件。未读取实际游戏音频/纹理内容，不代表真实封面解码或音轨播放测试。
- 原生封面、SongGrid、SongGridLayout、SmoothScroll、IndexEngine、Library、ResourceScan、全部 engine Python 文件、构建及启动脚本、NuGet 配置、LICENSE 保持逐字节一致；Audio.Prepare/Export 与 MainForm 的导出方法及后续方法文本完全一致。项目引用的三个 NuGet 包及版本相同，两个 csproj XML 可解析。7 个 Demo 夹具迁移后逐字节一致。
- 新增 C# 纯逻辑自测：5 项设置测试（默认值、保存恢复 Unicode 路径、音量范围及替换、无临时文件、损坏回退），6 项播放结束策略测试。此环境无 .NET SDK，**未执行 C# 自测、未编译 Windows EXE、未进行 GUI/声卡实机测试**；这些新增测试不计入 11 项 Python 通过数。
- 未执行联网资源下载，未修改或发布 GitHub 仓库。

## 实机验收清单（待用户测试）
1. 从新的独立目录运行 Build_and_Start.bat。检查版本号及构建是否成功、顶部控件是否自动换行并完整显示；最大化/还原及较窄窗口都应正常。正式界面没有“演示”按钮；中央列表仍连续滚动。
2. 导入原 official-current-index.json，确认192项歌曲（同一历史索引与同样本地资源）、封面、日文标题。检查解码器仍可选且有效。
3. 调整音量、循环、提取封面选项后正常关闭，再次启动。确认资源目录、音量、循环与封面选项恢复；点击导入资源索引时预选之前成功的索引文件。关闭时生成 app/config/settings.json。无需自动导入；重启后歌曲列表为空是预期。
4. 分别测试关闭/开启单曲循环并等待自然结束：关闭时进度停在末尾并提示播放结束，开启时从头重播。暂停、手动跳到末尾均不自动重播；结束后主动播放重新开始。
5. 播放中单击其他歌曲自动切换；暂停/结束后单击仅选曲。同一首单击不重置。测试正常跳转、暂停恢复、快速切歌（仍有解码忙碌保护）、单首与批量导出。
6. 在默认/最大化窗口滚轮与滑块测试，确认 V0.3.6 流畅度未退化。关闭播放器后可备份并删除 settings.json 以验证默认配置。不要公开包含个人路径的 JSON。

## 已知限制
- 配置保存仅在正常关闭时执行，无法写入会提示；非正常结束可能不保存。多实例最后关闭者可能覆盖设置。
- 不同版本目录相互独立，暂不自动迁移配置；路径失效时需重新选择。
- 新的自然结束逻辑依赖 NAudio 当前输出的成功停止事件，尚待真实声卡验证；循环仍可能有短暂间隔。未改变 SCSP 音频准备流程及默认音轨，不能由正常播放推定全部歌曲均为完整曲目。
- 顶部布局需 WinForms 实机验证；未增加第三方依赖。仍需原有 .NET 9 SDK、Python、资源索引、vgmstream。既有 .NET/播放临时文件可能写入系统盘。
- 新版未实现 Gakumas 的定向下载、独立目录、音乐分类或自动导入，也未移除 Python 索引/准备路径。
- 直接回退：V0.3.7-dev；长期保留 V0.3.6-dev（滚动）、V0.3.0-dev（原版封面及播放）。

---

## 历史验证（V0.3.7-dev）

# V0.3.7-dev 验证记录

- 基线：用户已反馈滚动效果明显的 V0.3.6-dev 原始 ZIP，未覆盖旧版。
- Python 资源索引测试 3/3 通过，原有独立滚动数学模型测试 3/3 通过（并非 C# 或 Windows 渲染测试）。
- 源码差异核对：36 个工程文件中 30 个逐字节不变；改动仅 MainForm.cs、SongGrid.cs、csproj 版本、README、SOURCE_NOTES、VALIDATION。Audio.cs、NativeCovers.cs、SmoothScroll.cs、SongGridLayout.cs、IndexEngine.cs、全部 Python 引擎和构建脚本不变。SongGrid 仅增加单击事件分发和鼠标事件参数，滚动、缓存及绘制代码不变。
- 静态检查：单击事件正确接到 HandleSongClick；先判定同一歌曲及忙碌状态，再在关闭旧音频前记录 PlaybackState.Playing；选择后仅当原来正在播放时调用已有 Play()。键盘方向键与双击事件不变。未执行 C# 运行时交互测试。
- 无 .NET SDK，未编译或实测 Windows 声卡和 UI。首次播放新曲仍可能需要解码时间，忙碌期间新点击不受理（既有行为）。

## Windows 验收
1. 导入原索引，播放任意歌曲，单击其他歌曲封面一次，应自动切换并开始播放。
2. 播放中单击当前歌曲，不应重置进度；暂停后单击另一首，仅选择，不自动播放。
3. 双击歌曲或按 Enter 播放；切歌前后音量、单曲循环设置保持。
4. 默认及最大化窗口滚轮、滑块、搜索、进度条和 WAV 导出回归检查。
5. 快速切歌时若正在解码，等待界面恢复可操作后再选择；发生错误应出现原有错误提示。


## V0.4.2.1-dev 最终文件差异

40 个基线文件逐字节一致；修改 10 个，新增 1 个。修改：`VALIDATION.md`, `DEVELOPMENT_HISTORY_zh-CN.md`, `README_简体中文.md`, `SOURCE_NOTES.md`, `tests/test_v040_contract.py`, `tests/test_v042_contract.py`, `tests/test_v038_contract.py`, `src/SCSPMusicPlayer.csproj`, `src/DownloadForm.cs`, `src/MainForm.cs`。新增：`tests/test_v0421_contract.py`。


## V0.4.2.5-dev 验证（2026-12-02）
- `python -m unittest discover -s engine -q`：64/64（原58项+新增6项），覆盖同名图片候选/图集内容依赖、导出只读、ACB/AWB 独立编号、缺失文件、停止、无效索引。音轨探测用模拟 CLI，不等于真实音频解码。
- `python -m unittest discover -s tests -q`：27/27，原有源码契约及滚动测试；仅更新版本号断言。
- Linux Xvfb 虚拟显示环境实际创建 Tk 窗口、完成布局并正常退出；未在 Windows 验证交互。
- 真实用户索引 CLI 运行成功：194545 条、71 BGM 包、71 ACB+35 AWB、28候选、直接同名图像0；未读取候选资源二进制及实际音频。
- 基线文件逐字节比较仅 MainForm.cs 窗口标题、csproj 版本及两个版本断言修改；所有既有 Python 引擎、下载、播放、封面、滚动及构建脚本保持原样；官方 r2168 13个文件与上传ZIP完全一致。
- 当前环境仍无 .NET SDK、Windows 或 Windows EXE 运行环境；未实际 C# 编译、未运行 Windows r2168、未验证真实 BGM 数量或封面。源码包不含游戏资源或完整用户索引和名称表。

## V0.4.2.5.1-dev 验证（2026-12-02）

- `python -m unittest discover -s engine -q`：73/73 通过（含新增9项研究回归）。本地 HTTP/1.1 测试服务器四并发获取4个模拟候选，峰值4，二次规划无缺失，无临时 part 文件。普通下载及音频回退原测试通过。
- `python -m unittest discover -s tests -q`：27/27 通过。以上合计100项；不是 C# 实际编译。
- 真实 `scsp-index.json`、`BGM_research.json`：28项候选、8669335字节；237条轨道身份匹配（77 ACB / 160 AWB）。不等于真实音频全部解码。
- Linux Xvfb/Tk：新研究窗口1050x730启动通过。仅烟雾测试，未进行 Windows 播放或原生纹理提取。
- 官方 `vgmstream-win64.zip` SHA-256 `692d45070852a35c1fa42726aa3c9de528e44eec925d37d99b1074256b99a229`；13 原版文件逐字节核验。官方来源：https://github.com/vgmstream/vgmstream/releases/tag/r2168 。
- 尚未执行 Windows/.NET SDK 编译、真实 CDN 下载、原版候选图像提取、图集 Sprite 裁切、真实音轨试听或官方名称验证。模拟 PNG 样本仅测试前缀移除/复制，并非图像视觉测试。新 C# 入口实机需要验证。数字版本0.4.2.5，显示版本0.4.2.5.1-dev。保留原播放器的音乐清单、封面关联、默认解码及滚动。
