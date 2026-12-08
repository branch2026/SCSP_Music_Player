# SCSP Music Player V0.4.2.10-dev · 主界面按钮精简与功能保留

## 当前版本使用说明
以 V0.4.2.9-dev 为基线，仅精简工具栏入口，不删除原有功能代码。解压到新目录运行 `Build_and_Start.bat`，复用已有资源目录、索引和 `song-names.json`。无需重新下载资源或手动选择解码器。

- 移除「导入歌曲清单」「保存歌曲清单」「索引报告」按钮；保留 `ImportManifest()`、`SaveManifest()`、`SaveReport()`。不新增菜单或快捷键。内部清单和报告仍自动生成于 `app/data/<GUID>/`，原版封面及关联警告逻辑不变；需要诊断时直接复制该次导入的 `SCSP_index_report.json`。
- 内置 `app/tools/vgmstream/vgmstream-cli.exe` 存在时隐藏「解码器…」按钮；启动时缺失则恢复原入口及旧设置回退能力。所有内置组件及音频解码逻辑保留。若内置DLL缺失或损坏，请重新解压完整包并构建；EXE存在检查不是运行自检。
- 保留播放、封面、下载、滚动、导出、自动RUNWAY及研究工具；未增加依赖、删除缓存或改变BGM封面策略。
- 126项Python测试、35项静态契约均通过；未执行.NET编译和Windows实机测试。详见永久开发档案第55章及 `validation/v04210-*`。以下旧版说明仅供历史查阅，涉及旧按钮的操作不再适用当前正常界面。

---

# SCSP Music Player V0.4.2.9-dev · BGM 分类占位封面回退

## 当前版本使用说明
以 V0.4.2.8-dev 为基线，仅回退程序生成的 BGM 分类封面。解压到新目录，运行 `Build_and_Start.bat`，复用已有资源目录、资源索引和 `song-names.json`，无需重新下载音乐或另行运行研究工具。不需要 RUNWAY 映射文件。保留默认“提取封面”选项。

- 原版资源封面提取机制保持不变；未取得封面的 BGM 使用原有灰色“暂无封面”状态，不生成分类图。已关联的 SHINY RUNWAY 主题及原曲封面保留。
- 旧歌曲清单中，BGM 指向已知 `scsp_bgm_placeholder_v2_<family>.png` 的引用将被忽略，不删除实际缓存文件。重新导入资源索引可刷新封面状态；其他图片路径不作主动清理。
- 音频播放、下载、多音轨、分类、滚动、WAV 导出、RUNWAY 自动关联及独立研究工具保留，无新增依赖。普通 BGM 原版公共封面仍未确认。
- 本次在 Linux 复跑 126 项 Python 单元测试、31 项静态契约测试全部通过；当前环境无 .NET SDK / Windows，未执行 C# 编译、自检、真实游戏资源播放或 CDN 下载。本次不宣称已完成 Windows 实机验收。旧版下方说明仅供历史查阅。

---

# SCSP Music Player V0.4.2.8-dev · RUNWAY 自动关联与 BGM 原版公共封面研究

## 当前版本使用说明
解压到新目录，运行 `Build_and_Start.bat`，选择已有资源目录（含D子目录）或独立资源目录，导入资源索引和 `song-names.json`。不再需要RUNWAY映射按钮，也不读取同目录或记忆的 `runway_mapping.json`；下载窗口同样移除映射输入栏，SHINY RUNWAY分类及定向下载保留。下载只需资源索引。可复用上一版649个已下载文件。历史CLI显式 `--runway` 仍可用于验证。旧版本下方说明仅供历史查阅。

## 实际成果及边界
- 真实20006600索引自动关联92首RUNWAY及1个既有BGM主题；92条官方名称、93条音频/封面资源关联与Extractor历史映射一致；586唯一播放条目和649文件下载计划回归，使用稀疏大小/签名占位而非试听。
- 全部21个SpriteAtlas索引成员427项调查，仅命中已有4个音乐封面界面图元。29已有Bundle、480对象、98纹理、6图片像素对照回归；23项缺失资源仍因CDN DNS不可获取。未发现新普通BGM原版公共封面，分类占位封面不变。
- 126 Python +31静态测试；539份真实剧情样本复验。Windows编译及实机播放待验证。无需运行中间研究工具。永久档案追加第53章。

---

# SCSP Music Player V0.4.2.7.2.1-dev · BGM 原版公共封面研究增强版

## 当前试行流程与交付说明
本版为已完成实质性离线研究并回归后的源码交付，不要求用户再次运行中间研究工具并上传报告。播放器功能未改，原版普通BGM封面仍未找到；已有可用版本可继续使用。新版本正常使用请解压到新目录、运行 Build_and_Start.bat，复用已有资源、索引、名称表和RUNWAY映射，无须重新下载649个音乐文件。Windows编译及实际播放尚未验证。

## 实际研究成果
- 29/52个候选Bundle（26历史解包+3当前raw），480/480对象精确长度解析，98/98纹理预览（69 BC7、29 RGBA32），6张历史PNG逐像素一致。1690本地引用、394空引用、290外部引用中56条跨Bundle精确命中、234缺失Bundle。未确认普通BGM新原版封面。23项缺失3285616字节，执行环境CDN DNS不可用；无实际新增下载。
- 研究工具启动预检 LZ4、Pillow、BC7；独立研究队列优先Prefab、SpriteAtlas，再PNG，单文件校验失败继续（其他网络错误仍停止），自动复用同工程历史samples目录。故障注入实际3份raw模拟传输，先2成功1失败，再1补齐2跳过，无坏文件发布。主下载引擎不变。
- 新增 objects、previews、cross_bundle_references.json；解析范围为观察到的Unity SerializedFile v22小端类型树、RGBA32/BC7单mip纹理，不支持的格式如实报告。无自动封面关联。历史解包ZIP不是当前raw证据。
- 123 Python + 30 静态测试，真实索引586项/649文件元数据回归，539份剧情样本回归，Linux Tk GUI启动关闭。见 validation/v042721-*；新增历史第52章。

## 可选研究工具（不是当前必做操作）
`BGM_Public_Cover_Research.bat`；依赖缺失时执行 `Setup_BGM_Relation_Research.bat`（项目内虚拟环境）。既有研究文件可通过本地资源根与旧candidate-assets.zip复用。仅在用户显式确认后联网。开发者复验脚本 `validation/check_real_public_cover.py --help`。

---

# SCSP Music Player V0.4.2.7.2-dev · BGM 原版公共封面专项研究版

## 本版优先任务（暂停扩大剧情样本）
1. 解压到新目录，双击 `BGM_Public_Cover_Research.bat`。若缺少 lz4，运行既有 `Setup_BGM_Relation_Research.bat`。不需要 C# 编译，也不需要 Master Data Extractor。
2. 选择完整索引 `scsp-index(2).json`，可选游戏资源根（含 D）及之前的 `candidate-assets.zip`（旧解包 Bundle，按键/尺寸与 UnityFS 结构检查，非当前 raw SHA 验证）。点击「扫描索引及已有资源」。
3. 点击「获取缺失并检查」并确认。仅获取未成功检查的候选，复用本地有效资源；写到独立研究目录。20006600 基线52项/9035283字节，旧 ZIP 可检查26项，剩余26项/3320423字节；实际以报告为准。无需再下载649音乐文件或67剧情样本。失败可复用同一研究目录重试。
4. 点击「打包研究结果」上传 ZIP。`report*/public_cover_report.json` 包含依赖关系、节点哈希和字节字符串证据；`report*/bundles` 可用已有 AssetStudio 进一步查看 Texture2D/Sprite/Prefab，工具本身没有完整 SerializedFile/PPtr 解析或新图片渲染功能。获取的原始文件在 `samples/D`。历史 ZIP 只作线索，不代表当前文件身份或运行时绑定。
5. 普通 BGM 原版封面仍未确认，原分类占位图与走秀主题图片保持不变。不自动应用候选。旧研究脚本仍可独立运行。

## 已完成的复验
- 52个候选（31 PNG/15 Prefab/6 SpriteAtlas），37条直接依赖边、0项歧义；旧26个 UnityFS 解包成功，20006550/20006600 对应8个索引指纹字段一致。其余26项尚未取得。全量索引21个图集，仅6个纳入本轮优先计划；不代表其余图集已检查。
- 539份剧情样本复验：171章节、99依赖表、170文本解析成功；99日志未支持；67缺失。5553文本、28484指令、203音频路径、40 BGM路径出现、36唯一历史音轨路径匹配、173包依赖命中。暂停扩大剧情样本，保留修正后的解析器。
- 114 Python、30静态测试通过；真实索引稀疏占位回归586项/649文件。未执行Windows编译、新样本CDN获取或游戏运行时UI检查。新增第51章，旧历史逐字节保留。

## 离线 CLI
```
python engine/bgm_public_cover_research.py --index "G:\scsp-index.json" --legacy-bundles "G:\candidate-assets.zip" --output "data\public-cover-scan"
```
输出必须不存在；可加 `--root` 指向含 D 的本地资源根。CLI不联网。

---

# SCSP Music Player V0.4.2.7.1-dev · BGM 剧情调用解析研究版

## 本版研究工具
1. 新目录解压，已有播放器资源根（包含D）可继续使用，不重下649个音乐资源。
2. 如缺少依赖先运行 `Setup_BGM_Relation_Research.bat`（工程内 `.venv-research`，原依赖版本保持）。双击 `BGM_Scenario_Research.bat`，选择 `scsp-index(2).json` 与 `20261206_013219.zip`，可选择此前解压的 samples 根目录（含D）。
3. 默认「全部候选」：点击「获取并解析」，确认后先复用已有可解码小样本，其余才下载到新研究目录。20006600 计划606项、672041字节；已有10个时理论剩余596项/663256字节，实际以日志为准。若只想离线扫描，可点「本地结构解析」。可选择首批样本仅10项。
4. 完成后点击「打包报告及样本」，上传日志中的 `*-upload.zip`。获取模式包含report与samples；纯本地扫描只打包报告。研究目录 `data/bgm-scenario/<时间-随机号>/`，不会写入游戏目录。若有不支持的结构，仍保留实际字节和报告供后续研究。
5. `bgm_mapping.json` 仅研究使用，不导入播放器。普通BGM原版封面仍未确认；原占位、RUNWAY主题图、播放、下载、滚动逻辑保持不变。V0.4.2.6.1-dev为封面显示回退基线。

## 验证边界
10份实机原始样本重新解码并对照哈希通过，4份章节及2份依赖表逐字节重编码一致；630条指令候选、5个音频路径、117条文本、1条唯一历史BGM路径关联。剩余596份未获取/解析。105项Python与30项静态测试通过；真实索引回归586项/649文件，使用稀疏占位；Linux Tk启动关闭通过。未执行Windows编译、真实音频播放、全量606项CDN获取。永久开发档案第50章追加完整记录，旧档案完整保留。

## 离线CLI
```
python engine\bgm_scenario_research.py --index "G:\索引\scsp-index.json" --extractor "G:\提取结果\20261206_013219.zip" --root "G:\samples" --scope all --output "data\scenario-new"
```
输出目录必须不存在。CLI只读本地，不联网。

---

# SCSP Music Player V0.4.2.7-dev · BGM 原版资源关联专项研究版

本版独立研究，不更改播放器的 BGM 分类占位封面、播放、下载、RUNWAY、滚动机制。V0.4.2.6.1-dev 为封面实机回退基线。普通 BGM 原版封面仍未证实，严禁将名称匹配或剧情背景当作游戏官方 BGM 封面。

## 直接使用播放器
解压到新目录，运行 Build_and_Start.bat。选择上一版本已下载资源的**根目录（包含 D 子目录）**，继续导入同版索引、song-names.json、runway_mapping.json。无需重下649个文件。播放器只更新标题/版本；586项候选与下载规划保持原样。

## 新研究工具（独立于播放器）
1. 双击 `BGM_Relation_Research.bat`，选择 Resource Indexer 的完整 `scsp-index(2).json` 及 Extractor 输出 `20261206_013219.zip`。本地游戏/独立资源根目录可空，若填则必须包含 D 子目录；建议填游戏资源根目录以便检查已有剧情数据。
2. 点击「生成关联报告」。严格检查完整资源版本及索引 SHA-256；不匹配则拒绝。默认离线，不联网、不修改游戏文件、不应用封面。输出位于 `data/bgm-relation/<时间-随机号>/`。
3. 如需获取首批优先剧情样本，点击「获取优先样本并扫描」，核对确认框后才会获取。当前样本10个文件，共8785字节，覆盖3组剧情的前两章，全部为 type65/66 的 chapter 或 deps 原始数据；不获取整份606项清单，不写现有游戏目录。使用原下载引擎、单并发；缺少依赖时先运行 `Setup_BGM_Relation_Research.bat`。该可选脚本在工程内创建 `.venv-research`，安装 lz4 4.4.5、cryptography 46.0.4；不修改全局 Python、PATH 或注册表。需要安装包网络访问。仅离线索引研究无需安装。
4. 报告记录本地文件缺失/错误/解码、原始资源身份和解码 SHA-256；仅扫描完整 ASCII/UTF-16LE 字节标记及偏移，不宣称已解析剧情命令格式、曲目播放关系或封面语义。type65 检查 LZ4 头，type66 在解码前仅校验大小和索引提供的哈希（如有）。下载失败不覆盖已有资源。取消只请求中止下载，已完成的研究文件保留；本地扫描不强制中断。
5. 上传工具生成的 `bgm_relation_candidates.json`（含 local_scan / sample_download 时优先）和 `scenario_payload_plan.csv`；如有错误提供日志截图。可将研究目录下 samples/D 的原始小样本打包上传，以继续解析实际结构。不要上传整个游戏目录或个人配置。

## 已完成真实研究
- `validation/bgm-relation-20006600/`：237条音轨；68条有唯一官方歌曲代码候选，涉及39首歌，全部存在对应原曲封面候选。另39组包有剧情命名模式，其中38组匹配 AdvInfos 与同编号剧情数据，1组未匹配。606个数据候选672041字节，首批10个8785字节。8组存在 EpisodeZeroStories/ExtraStories 显式剧情引用。反向扫描目录依赖/内容/地址字段没有命中完整音频包或非纯数字 cue 名。不等于游戏运行时没有引用。
- `song_candidates.csv` 仅研究候选，`scenario_payload_plan.csv` 仅资源计划，`bgm_relation_candidates.json` 不作为播放器 bgm_mapping.json 消费。未确认任何新的普通 BGM 原版封面，不将候选自动应用。现有 SHINY RUNWAY 主题封面不变。
- Python 92/92（含9个新增研究测试）；静态30/30；Linux Xvfb 新研究窗口启动/关闭通过；真实索引离线回归586项/649文件，研究报告复跑逐字节一致。未实际获取/解码真实剧情样本，未进行 Windows 编译、新研究 GUI Windows 实测或新音频播放测试。首轮 UTF-16 测试错误及修订见永久档案第49章。

## CLI 可选方式
```
python engine\bgm_relation_research.py --index "G:\索引\scsp-index.json" --extractor "G:\提取结果\20261206_013219.zip" --output "data\relation-new"
```
可追加 `--root "G:\游戏资源根目录"`（可重复）进行只读本地扫描；`--priority-only` 仅检查首批样本。输出目录必须尚不存在。CLI 不联网。

---

# SCSP Music Player V0.4.2.6.1-dev

BGM 封面显示优化与原版资源继续研究。原版资源封面优先，普通BGM按包名生成分类占位图，明确标注非原版。没有新游戏图片随包分发。Windows编译和图片显示待实机测试。

## 使用步骤
1. 解压到新目录，运行 `Build_and_Start.bat`。不要覆盖上一版本。
2. 点「独立资源目录…」选择 V0.4.2.6-dev 下载的资源根目录（包含 D 子目录）；无需重下649个文件。导入同一份20006600资源索引、song-names.json 与 runway_mapping.json，勾选「提取封面」再刷新。
3. BGM类别应显示不同文字占位图，若原版候选成功提取则优先保留。检查 SHINY RUNWAY 主题与其它歌曲封面；保存索引报告，核对 bgm_generated_placeholders、bgm_resource_covers 及逐项 cover_display_source。不要把分类占位看作官方封面。
4. 586个候选播放条目及649文件下载计划保持不变。普通BGM原版封面仍未找到。原有 BGM_Research_Enhanced.bat 仍可研究本地候选。

## 同版本原版封面证据审计（可选，不需要运行才能播放）
在源码目录打开命令提示符，运行以下命令；路径替换为实际文件，输出必须为不存在的新文件：

```bat
python engine\bgm_cover_audit.py --index "G:\你的索引目录\scsp-index.json" --extractor "G:\你的输出目录\20261206_013219.zip" --output "bgm-cover-audit.json"
```

输入为 Resource Indexer 完整索引及 Extractor 同版本完整提取结果 ZIP。脚本只读取JSON，不下载或改写游戏资源；版本、索引哈希、RunwayBgms身份不一致时报错。结果仅供研究，绝不直接给曲目指定图片。已附真实20006600研究报告及初次数字碰撞报告。83项Python测试、30项静态检查通过；原始C#未实机编译。原永久档案完整保留并追加第48章。

---

# SCSP Music Player V0.4.2.6-dev

当前源码开发版：BGM 多音轨与 SHINY RUNWAY 音乐扩展版。真实索引基线 2.20.0 / 20006600，离线验证 PASS_OFFLINE_METADATA；Windows 实机编译、真实播放和导出尚待确认。

## 使用

1. 解压到新目录，运行 `Build_and_Start.bat`，沿用原 Python / .NET 9 SDK 环境。
2. 从用户自己的 `20261206_013219.zip` 提取 `song-names.json`、`runway_mapping.json`；与 `scsp-index(2).json` 放在同目录或手工选择。完整索引、Extractor 输出、音频和封面不打包。
3. 选择已有本地资源目录或独立资源目录。若资源缺失，在定向下载窗口选择正确索引与映射、独立目录，勾选需要的类别（包括 SHINY RUNWAY），检查计划后下载。旧文件按原规则跳过。
4. 主窗口通过“歌曲名称表…”和“RUNWAY 映射…”选择同版本 JSON，然后导入资源索引。已记忆的路径优先，更新资源版本后请重新选择。索引同目录或名称表同目录的映射可自动发现。
5. 全量候选目标 586 项：193 歌曲、64 伴奏、237 BGM 音轨、92 RUNWAY。实际数量取决于本地资源和数据版本。BGM 历史音轨 metadata 不是独立作品数；普通 BGM 仍使用占位封面。

## 档案导航
- `README_简体中文.md`：现版本使用说明，保留历史使用说明。
- `DEVELOPMENT_HISTORY_zh-CN.md`：原45章、3252行完整前缀，第46章同版兼容研究、第47章本版开发与失败/测试记录。
- `SOURCE_NOTES.md`：来源与许可；`VALIDATION.md`：本次验收证据边界。
- `validation/real-index-result.json`：真实索引离线测试；`validation/check_real_index.py` 可复现。
- `validation/python-tests.log`、`validation/static-tests.log`、`validation/first-test-attempt.log`：最终及初次失败测试。

回退：保留 V0.4.2.5.1-dev 原目录，原始解码器、网络引擎与 GUI 通用模块仍保留。若新版无法编译或播放异常，请提交完整报错及索引报告。
