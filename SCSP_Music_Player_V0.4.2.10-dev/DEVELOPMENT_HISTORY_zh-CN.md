# SCSP Music Player 开发全记录

> アイドルマスター シャイニーカラーズ Song for Prism / THE IDOLM@STER SHINY COLORS Song for Prism / 偶像大师 闪耀色彩 Song for Prism
>
> 当前公开版本：**V0.3.7-dev — 单击切歌版**
>
> 文档范围：V0.1.0-dev Python 独立验证原型 → V0.1.0-dev C# 初版 → V0.2.0-dev → V0.2.1-dev → V0.2.2-dev → V0.2.3-dev → V0.2.4-dev → V0.2.5-dev → V0.3.0-dev → V0.3.1-dev → V0.3.2-dev → V0.3.3-dev → V0.3.4-dev → V0.3.5-dev → V0.3.6-dev → V0.3.7-dev → GitHub 公开发布及姊妹项目移植规划
>
> 更新日期：2026-12-01
>
> 文档性质：开发历史、技术设计、源码差异审计、失败尝试与问题诊断、实机测试证据、使用与升级手册、公开发布说明及后续维护指南。
>
> 项目仓库：[SCSP Music Player](https://github.com/branch2026/SCSP_Music_Player)；姊妹项目：[Gakumas Music Player](https://github.com/branch2026/Gakumas_Music_Player)。

## 目录

- [1. 项目起源与目标](#1-项目起源与目标)
- [2. 开发基线与完整版本时间线](#2-开发基线与完整版本时间线)
- [3. 游戏资源目录与原始数据调查](#3-游戏资源目录与原始数据调查)
- [4. V0.1.0-dev：Python 独立验证原型](#4-v010-devpython-独立验证原型)
- [5. V0.1.0-dev CSharp：C# 播放架构初版](#5-v010-dev-csharpc-播放架构初版)
- [6. V0.2.0-dev：封面网格与单曲播放器](#6-v020-dev封面网格与单曲播放器)
- [7. V0.2.1-dev：快速诊断与扫描优化](#7-v021-dev快速诊断与扫描优化)
- [8. V0.2.2-dev：SCSP 原生资源索引突破](#8-v022-devscsp-原生资源索引突破)
- [9. V0.2.3-dev：歌曲封面匹配与 Python 环境隔离](#9-v023-dev歌曲封面匹配与-python-环境隔离)
- [10. V0.2.4-dev：本地安装与一键卸载](#10-v024-dev本地安装与一键卸载)
- [11. V0.2.5-dev：依赖兼容性修复](#11-v025-dev依赖兼容性修复)
- [12. V0.3.0-dev：C# 原生封面重大突破](#12-v030-devc-原生封面重大突破)
- [13. V0.3.1-dev：连续滚动浏览](#13-v031-dev连续滚动浏览)
- [14. V0.3.2-dev：进度条跳转修复](#14-v032-dev进度条跳转修复)
- [15. V0.3.3-dev：单曲循环](#15-v033-dev单曲循环)
- [16. V0.3.4-dev：界面精简与导出体验](#16-v034-dev界面精简与导出体验)
- [17. V0.3.5-dev：自绘虚拟化列表](#17-v035-dev自绘虚拟化列表)
- [18. V0.3.6-dev：平滑滚动与性能突破](#18-v036-dev平滑滚动与性能突破)
- [19. V0.3.7-dev：单击切歌与公开发布基线](#19-v037-dev单击切歌与公开发布基线)
- [20. 当前工程结构与技术架构](#20-当前工程结构与技术架构)
- [21. 资源索引与歌曲名称处理](#21-资源索引与歌曲名称处理)
- [22. 封面提取与缓存机制](#22-封面提取与缓存机制)
- [23. 音频解码、播放状态与 WAV 导出](#23-音频解码播放状态与-wav-导出)
- [24. 歌曲列表布局、滚动及交互](#24-歌曲列表布局滚动及交互)
- [25. 构建、安装、使用及升级手册](#25-构建安装使用及升级手册)
- [26. 实机验收、测试证据及故障排查](#26-实机验收测试证据及故障排查)
- [27. GitHub 发布、依赖许可证与隐私](#27-github-发布依赖许可证与隐私)
- [28. Gakumas Music Player 与反向移植规划](#28-gakumas-music-player-与反向移植规划)
- [29. 技术复盘、维护路线与验收标准](#29-技术复盘维护路线与验收标准)
- [附录 A：历史源码包审计与 SHA-256](#附录-a历史源码包审计与-sha-256)
- [附录 B：原始输入与证据索引](#附录-b原始输入与证据索引)
- [附录 C：测试记录与后续提交模板](#附录-c测试记录与后续提交模板)

---

## 1. 项目起源与目标

SCSP Music Player 是为 SCSP DMM Windows 版设计的非官方本地音乐播放器。它不是游戏客户端、资源全集下载器、Unity Viewer 或 MMD 模型转换器。它的核心任务是在用户已经拥有的游戏资源中定位音乐和原版歌曲封面，建立一个可以直接浏览、播放和导出音乐的桌面软件。

### 1.1 最初的研究方向

项目最初关注游戏音乐的离线读取，参考 UmaMusumeExplorer 的音乐相关功能。随后将 MirishitaMusicPlayer V1.8.1 确定为主要播放器参考，因为该项目提供了完整的桌面音乐浏览和播放体验，同时使用 C# / Windows Forms 技术路线。SCSP-Resource-Downloader 则成为 SCSP 特有资源格式、索引和曲名数据的核心技术参考。

早期还曾考虑 `歌い分け`（按角色演唱、多音轨组合）功能，但这会牵涉角色、歌曲场景、站位、人声轨道和演唱时间段。初版原型曾为此引入混音、轨道增益及时间段等功能。之后用户明确收缩目标：**只需要读取游戏资源后，有音乐封面、能听歌、能导出音乐的播放器即可。** 这个决定改变了整个开发路线。

| 范围 | 当前决策 |
|---|---|
| 游戏原版歌曲封面、曲名、歌曲列表 | 核心功能 |
| 播放、暂停、进度拖动、音量 | 核心功能 |
| 单首 WAV 导出、批量导出 | 核心功能 |
| 单曲循环、快速切歌、连续滚动 | 体验优化 |
| 资源目录与索引版本一致性 | 可靠性要求 |
| 人物、服装、舞台、编队与 3D Live | 不属于当前播放器开发范围 |
| 自由站位、角色歌い分け、时间轴编辑 | 早期探索，未成为现行产品需求 |
| 自动资源下载、独立资源目录 | 后续与 Gakumas 姊妹项目研究移植 |
| 无需 Python、SDK、手动安装库的发行版 | 长期目标，当前尚未完成 |

### 1.2 参考项目及其职责

| 项目 | 参考版本/范围 | 实际用途 |
|---|---|---|
| [UmaMusumeExplorer](https://github.com/MarshmallowAndroid/UmaMusumeExplorer) | V1.3.7-Hotfix | 最早的音乐功能及资源浏览参考 |
| [MirishitaMusicPlayer](https://github.com/MarshmallowAndroid/MirishitaMusicPlayer) | [V1.8.1](https://github.com/MarshmallowAndroid/MirishitaMusicPlayer/releases/tag/v1.8.1) | WinForms 播放器设计、曲目选择、图片解析架构、音频交互、发行方式 |
| [SCSP-Resource-Downloader](https://github.com/patchouliwxy/SCSP-Resource-Downloader) | [V0.1.6](https://github.com/patchouliwxy/SCSP-Resource-Downloader/releases/tag/v0.1.6) 源码 | SCSP Catalog、文件名映射、曲名数据生成、CRI 音频准备及资源格式 |
| [Tenkabana](https://github.com/misaki1301/Tenkabana) | 前期资源研究参考 | SCSP 本地 Unity 资源名称、AssetBundle 处理思路；并未作为现行播放器的直接依赖 |
| [PrismCatalogDownloader](https://github.com/LukeFZ/PrismCatalogDownloader) | 前期 Catalog 调查参考 | 理解 SCSP 资源清单；现行版本未直接集成该项目 |
| [Gakumas Music Player](https://github.com/branch2026/Gakumas_Music_Player) | V0.1.4.2-dev 公开版本 | SCSP V0.3.7-dev 衍生的姊妹项目；后续通用功能反向移植来源 |

必须区分技术参考与源码引入：MirishitaMusicPlayer 的 UI 及 API 使用方式用于学习，未声明获得其整套源码的再分发授权；SCSP-Resource-Downloader 的三个 Python 核心文件则在 GPL-3.0 条件下随本工程分发，来源见 `SOURCE_NOTES.md`。不同游戏的清单、角色 ID、资源命名和音频容器不能因为游戏同属偶像大师系列就直接通用。

### 1.3 开发与使用环境

- 首要测试平台为 Windows 10 22H2 x64（DMM Windows 游戏版本）；不将未测试系统描述为已经支持。
- 初期 Python 原型使用 tkinter；之后改为 C#、.NET 9、Windows Forms 和 NAudio。
- 历史实机 Python 版本为 3.14.10。Python 图片依赖曾在该环境出现安装问题；当前 V0.3.7-dev 不再要求 Python 图片库。
- 开发阶段提供源码 ZIP，由 Windows 端通过 .NET SDK 编译。文档整理环境不是 Windows 实机，没有可用的 dotnet 命令，不能代替实际声卡及 GUI 验收。
- 用户重视软件便携性、C 盘占用、系统环境污染、能否直接卸载；安装脚本、缓存位置和第三方库方案都曾因此调整。
- 游戏资源原则上只读使用；不要修改原始文件、删除游戏缓存或用网络图片替换游戏原版封面。

### 1.4 证据分级与本档案的编写范围

本文采用以下口径，避免把历史开发答复中的“完成”误读为完整稳定发行：

| 状态 | 含义 |
|---|---|
| 源码已实现 | 在历史 ZIP 中可查看实现；不等于 C# 已编译运行 |
| 自动测试通过 | 有历史 `VALIDATION.md` 或本次可复现的测试输出；注明测试范围 |
| 索引/文件清单匹配 | 已读取真实 JSON 或目录报告，但不代表读取了真实游戏文件内容 |
| 实机验证 | 有用户明确反馈、截图、报告或视频支持 |
| 待验收 | 缺少对应 Windows 或真实资源测试证据 |
| 历史尝试 | 曾开发但已停用、未形成长期基线或后来替换 |

本档案参考 Gakumas 项目的 [DEVELOPMENT_HISTORY_zh-CN.md](https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/DEVELOPMENT_HISTORY_zh-CN.md) 的档案组织方式，内容以 SCSP 历史聊天、实际保留的源码 ZIP、用户上传的真实索引/报告、历史测试记录以及公开仓库为准。已对 16 个历史源码包进行 ZIP CRC 检查与内容 SHA-256 对比。早期部分逐轮对话没有完整逐字档案，故不虚构原话、精确开发时刻或失败截图中无法确认的字段。用户截图与报告仅作为私人测试证据引用文件名，不随本文公开分发。

## 2. 开发基线与完整版本时间线

### 2.1 版本总览

| 序号 | 版本 | 阶段定位 | 关键结果 | 维护状态 |
|---:|---|---|---|---|
| 1 | V0.1.0-dev（Python） | 独立验证原型 | 签名扫描、人工 WAV 多轨混音 | 历史原型 |
| 2 | V0.1.0-dev_CSharp | C# 初版 | .NET 9 / NAudio，人工测试音轨 | C# 技术起点 |
| 3 | V0.2.0-dev | 单曲播放器与封面网格 | 转向简单播放器，通用扫描仍慢 | 历史 GUI 基线 |
| 4 | V0.2.1-dev | 快速诊断 | 5000 文件 / 301 音频候选 / 0 封面 | 资源调查基线 |
| 5 | V0.2.2-dev | 原生资源索引 | 192 项官方曲名与主音频候选；实机可播放 | **音乐播放回退基线** |
| 6 | V0.2.3-dev | Python 封面提取 | 数字封面规则修复，独立 venv | 历史依赖方案 |
| 7 | V0.2.4-dev | 依赖安装隔离 | G 盘项目内环境及一键卸载；实机 tpk_ar 安装失败 | 停用 |
| 8 | V0.2.5-dev | 依赖兼容修复 | tpk_ar 源码包例外 | 未完成 Windows 全链路验收；停用 |
| 9 | V0.3.0-dev | C# 原生封面 | **实机封面与音乐同时正常** | **核心技术回退基线** |
| 10 | V0.3.1-dev | 连续滚动 | 删除分页；全部歌曲同列表 | 历史交互基线 |
| 11 | V0.3.2-dev | 跳转修复 | 新建音频输出处理 Seek；删除停止按钮 | 回退备份 |
| 12 | V0.3.3-dev | 循环播放 | 自然结束后重播；删除未分类开关 | 回退备份 |
| 13 | V0.3.4-dev | 界面精简 | 去掉调试字段、子音轨框及关联封面；简化导出 | 自绘改造前基线 |
| 14 | V0.3.5-dev | 虚拟列表 | 单画布与独立滚动条，仍有卡顿 | 性能调查基线 |
| 15 | V0.3.6-dev | 平滑滚动 | 全量缩略图预加载，用户反馈效果明显 | **滚动性能稳定回退基线** |
| 16 | V0.3.7-dev | 单击切歌 | 播放中单击另一封面自动播放；公开仓库版本 | **当前公开开发版** |

V0.1.0-dev 的两个 ZIP 使用同一产品版本号，但技术栈与文件布局不同，分别登记为 Python 和 CSharp 原型。后续 V0.2.0 至 V0.3.7 使用 SCSP 自己的版本序列。Gakumas 的 V0.3.7-dev 兼容性测试版是从 SCSP 派生的独立历史，不应混入 SCSP 正式版本序列。

### 2.2 关键决策的因果关系

```mermaid
flowchart TD
    A[Python 原型与多音轨设想] --> B[C# / NAudio 初版]
    B --> C[用户明确只需要封面 听歌 导出]
    C --> D[通用文件扫描与封面网格]
    D --> E[5000 文件快速诊断]
    E --> F[SCSP 专用 Catalog 索引]
    F --> G[真实曲名与音乐播放]
    G --> H[封面编号规则修复]
    H --> I[Python 依赖隔离与安装失败]
    I --> J[参考 Mirishita 改为 C# AssetsTools.NET]
    J --> K[原版封面与音乐均成功]
    K --> L[取消分页 进度跳转 循环 界面精简]
    L --> M[虚拟化列表]
    M --> N[后台全量缩略图与平滑滚动]
    N --> O[单击切歌与 GitHub 发布]
    O --> P[Gakumas 衍生开发与反向移植规划]
```

### 2.3 长期保留策略

V0.2.2-dev、V0.3.0-dev、V0.3.6-dev、V0.3.7-dev 是最重要的四个保留点。前者用于判断音频资源问题，V0.3.0 用于判断原生封面兼容性，V0.3.6 用于判断滚动性能回归，V0.3.7 是当前公开源码与 Gakumas 衍生开发的基础。不要直接覆盖已验证的旧目录。后续每个新版本应保留源码包、版本说明、差异审计、测试报告及用户实机反馈。

历史 ZIP 的字节数、文件数、内容变化及 SHA-256 见附录 A。本次审计对比的是本地历史交付包，不把它们等同于 GitHub 的每个 commit 或 tag。

## 3. 游戏资源目录与原始数据调查

### 3.1 目录与文件名问题

SCSP DMM 版历史测试使用的 Unity 游戏数据根为：

```text
%USERPROFILE%\AppData\LocalLow\BNE\imasscprism
├── B/
├── Cache01/
├── D/
│   ├── 2V/
│   ├── WS/
│   ├── Z7/
│   └── ...
├── M/
├── Unity/
├── __info
├── Player.log
└── Player-prev.log
```

`D` 目录中的文件名通常为无扩展名的 26 字符 Base32 字符串，例如 `Z72FP27MYDHUSKHUCTZ32PWY2Q`。扩展名和可读业务名称不能仅通过文件名猜出。同一目录可能包含音乐、语音、材质、场景、模型、封面等不同类型的资源。

注意：这里指游戏数据目录，不是 DMM 游戏 EXE 安装目录。当前 SCSP 导入明确要求所选根下存在 `D` 子目录；选中 `D` 本身会导致程序继续查找 `D/D`，并提示选择正确目录。与 Gakumas 的 Octo 缓存路径不同，二者不可以互换。

### 3.2 Snap2HTML 目录报告

用户曾提供 `imasscprism.html`，由 Snap2HTML 2.52 生成。它是本地目录清单，不包含文件正文。历史统计为：

| 项目 | 数值 |
|---|---:|
| 文件数 | 193,564 |
| 目录数 | 1,034 |
| 资源目录累计字节数 | 28,299,437,661 |
| 换算大小 | 约 26.36 GiB |
| D 中的文件数 | 约 193,525 |

这份文件报告的价值不仅是展示规模，还能在没有上传几十 GB 游戏文件的情况下，对已知哈希文件名和字节数进行离线匹配。报告记录的文件可能随着游戏更新变化，因此必须注明快照时间。索引定位到清单中的名字与大小，只说明目录快照存在相应资源，不代表已验证内容正确或仍在当前电脑上。

### 3.3 M 目录数据库尝试

早期曾怀疑 `M` 目录包含能够直接读取的 SQLite 资源数据库。用户提供 `M.zip`，历史调查发现 3 个非空文件和 1 个空 journal。以下是本次重新读取压缩包得到的大小、文件头及首 1 MiB（不足则全文件）信息熵：

| 文件 | 字节数 | 前 16 字节（十六进制） | 熵（bit/byte） |
|---|---:|---|---:|
| `3NE4CUCVDJKIVDWTNDY3XT3L6Y` | 65,400,832 | `4eaa256c14155643695c156c7c7d4be2` | 7.999826 |
| `3NE4CUCVDJKIVDWTNDY3XT3L6Y-journal` | 0 | 空 | — |
| `4PDE67KAS5EM3QQX2756AXR4WM` | 12,288 | `b9a5bf48f4bd6d8731d9675b261404be` | 7.985724 |
| `5DRHNXQRJDXUDPHV3O7YUML3PY` | 73,728 | `6ec726e0a446c56af4c485224025a5a0` | 7.997577 |

三个非空文件大小均是 4096 的整数倍，且不是普通 SQLite 文件头。历史使用标准 sqlite3 只读查询 `sqlite_master` 报告 `file is not a database`。这说明不能把这些文件直接当作普通 SQLite 数据库使用，但不能由此证明某一种加密算法，也不能把它们直接断言为 SQLCipher 或某个特定 Master Database。

开发决策：没有继续围绕这几个文件盲目猜测数据库格式，而是转向 SCSP-Resource-Downloader 已实现的 Catalog 与歌曲名称数据。这避免了将不确定的数据库研究作为播放器核心功能的前置条件。工具 `tools/inspect_sqlite.py` 仍作为历史诊断辅助保留，并非当前索引导入必经步骤。

### 3.4 两条完全不同的数据处理路线

| 路线 | 输入 | 优点 | 局限 |
|---|---|---|---|
| 文件签名扫描（早期） | D 中所有文件的文件头 | 不依赖索引即可识别部分容器 | 文件数量巨大，缺少业务名称、歌曲 ID 与可靠封面关系 |
| 资源索引驱动（V0.2.2 起） | Catalog 导出的 JSON、名称表、资源目录 | 已知名称与哈希，可直接定位少量目标文件 | 依赖正确版本的索引，未解决独立生成官方数据的问题 |

实际项目证明，识别一个 ACB 容器与识别一首歌曲是不同的任务。前者是文件类型判断，后者需要业务数据及音轨语义。这个认识是后续技术突破的重要基础。

## 4. V0.1.0-dev：Python 独立验证原型

### 4.1 开发任务

最初希望快速验证 Windows 本地资源浏览与音轨播放方案。这个版本没有获得可直接使用的 MirishitaMusicPlayer V1.8.1 源码，也不是原项目的 Python 移植。采用 Python + tkinter 编写独立实验程序，不要求额外第三方 Python 包。

### 4.2 实际源码结构

| 文件 | 职责 |
|---|---|
| `app.py` | tkinter 界面及用户操作 |
| `core.py` | 本地扫描、PCM WAV 处理等核心逻辑 |
| `test_core.py` | 人工数据单元测试 |
| `Start_SCSP_Music_Player.bat` | 调用 Python 启动 |
| `README.txt` | 运行说明和明确的未实现范围 |

支持导入已解码的 16-bit PCM WAV，要求轨道采样率一致，允许单声道或双声道。通过人工设置轨道用途、音量、偏移、静音等参数生成混音。试听路径会先写出临时 WAV，而不是成熟的实时多轨播放器。输出可能出现削波，原说明有相关提醒。

### 4.3 历史验证与问题

原 README 记载 Python 单元测试 2 项通过；尚未验证 Windows GUI、真实 SCSP 游戏资源解码或音频播放。即使演示音轨工作，也不能证明可以从无扩展名的 SCSP 本地资源中获得音乐。

### 4.4 为什么没有继续采用这一方案

这个实验更像音轨编辑验证器，距离用户后来明确的封面音乐播放器相差较大。它缺少成熟播放器事件处理、SCSP 索引、真实曲名、游戏原版封面，以及可以直接使用的音频解码模块。后续重心转为 C#，这一包仅作历史保留。

## 5. V0.1.0-dev CSharp：C# 播放架构初版

### 5.1 参考项目源码到位后的调整

用户提供 MirishitaMusicPlayer V1.8.1 的源码和 Windows x64 发行包；实际源码审计文件是 `SOURCE_AUDIT.md`。在该阶段确认了 NAudio 与 WinForms 架构，并对原项目的混音、场景、资源数据库等模块进行职责映射，而不是将 MLTD 资源格式直接假定为 SCSP 格式。

| MirishitaMusicPlayer 参考文件 | 原项目职责 | SCSP 初版设计 |
|---|---|---|
| `Audio/SongMixer.cs` | 组合多路采样流、背景和人声 | `AudioEngine.cs` 采用统一采样时钟和手动增益 |
| `Audio/VoiceTrack.cs` | 按场景时间控制演唱段 | `Models.cs` 与 `AudioEngine.cs` 的显式时间区间 |
| `Common/SongScenario.cs` | Unity 歌曲场景数据 | SCSP 自动适配尚未实现 |
| `Common/SongScenarioConfiguration.cs` | 根据配置定位音频 | 使用人工选择的已解码轨道 |
| `Common/DatabaseService.cs` | 资源索引 | SCSP `ResourceScan.cs` 通用签名扫描 |

### 5.2 实际工程

新增 `src/SCSPMusicPlayer.csproj`、`src/Program.cs`、`src/MainForm.cs`、`src/Models.cs`、`src/ResourceScan.cs`、`src/AudioEngine.cs`，以及 `tests/SelfTest.csproj`。`Demo` 目录内有 `backing.wav`、`singer_a.wav`、`singer_b.wav` 及人工描述 JSON。三条 WAV 用于测试混音功能，不是游戏原始音乐。

### 5.3 .NET SDK 的早期问题

用户电脑最初安装的是 .NET Desktop Runtime，但源码版需要 SDK 来编译。此时需要区分：Runtime 可以执行已经构建好的程序，SDK 则提供编译器、项目构建和 NuGet 还原工具。历史聊天记录显示用户随后安装了 .NET 9 SDK，C# 程序能够在 Windows 端启动。

开发包中的 `VALIDATION.md` 只记录 XML、演示文件及参数一致性通过；在生成包的环境中未执行 .NET 编译和 Windows 运行。后续用户实机反馈补充了启动证据，但仍不能推导真实游戏资源解码已成功。

### 5.4 用户重新定义产品方向

重要决策：停止将多音轨、站位及角色演唱编辑作为首要功能。核心 UI 改为音乐封面网格、曲名、简单播放控制和 WAV 导出。此后不会为了完整复制 MirishitaMusicPlayer 的歌い分け功能而拖延基础播放器的完成。

## 6. V0.2.0-dev：封面网格与单曲播放器

### 6.1 开发内容

在 C# 技术基础上替换原先的多轨编辑界面，增加歌曲清单与网格浏览，设计单曲播放器。增加 `Library.cs` 负责歌曲、封面、扫描结果与 JSON 清单关联；`Audio.cs` 负责音频准备及播放；`ResourceScan.cs` 负责文件签名识别；辅助 `tools/extract_jackets.py` 和 `tools/inspect_sqlite.py` 分别用于图片提取及数据库探查。

### 6.2 当时的资源匹配策略

从文件头识别 WAV、CRI UTF、AFS2 等格式，对有可读文件名的资源尝试进行名称匹配，必要时可接入外部 vgmstream。未知音频仍只是候选；没有实际 SCSP Catalog 和曲名表时无法可靠定位游戏歌曲。原始的 Mirishita 资源名 `jacket_<six-character ID>.unity3d` 只用于理解其设计，没有被当作 SCSP 命名规则。

### 6.3 实机出现的主要问题

自动扫描庞大的本地游戏数据目录需要时间，用户反馈扫描非常慢、界面等待时间长。这个现象与 19 万以上文件的实际目录规模一致。开发时仅验证了 3 张人工 PNG、3 段人工 WAV、清单及辅助脚本；真实扫描性能、vgmstream 解码和 Unity 图片提取尚未验证。

### 6.4 后续决策

不要让软件启动后立即进入全量文件扫描。先实现可中止、可保存报告、可以快速诊断的入口，取得真实目录及资源类型分布，再研究更有效的读取方案。

## 7. V0.2.1-dev：快速诊断与扫描优化

### 7.1 本版修复

- 取消默认自动扫描，由用户手动启动。
- 快速诊断最多读取 5000 个文件；读取循环设有 15 秒软上限，并以 `IsPartial` 标记部分结果。
- 增加节流进度更新、计数、错误信息、取消令牌以及全量扫描的独立选择。
- 文件头读取保持短小，缓冲策略避免为每个资源分配大块内存。
- 扫描后可保存 JSON，便于下一轮研究，不必上传全部游戏资源。

### 7.2 真实报告的本次复核

用户提供 `SCSP_scan_v021.json`。本文重新解析原始 JSON 得到：

| 字段 | 数值 |
|---|---:|
| `Scan.Files` | 5000 |
| `Scan.IsPartial` | true |
| `Scan.Errors` | 0 |
| `Songs` | 301 |
| `Images` | 0 |
| `CRI UTF（可能 ACB）` | 301 |

扫描条目使用类似 `D/Z7/Z72FP27MYDHUSKHUCTZ32PWY2Q` 的实际路径，标题是哈希文件名，`Cover` 为 null，`Evidence` 为未分类音频，`Subsong` 为 1。截图与报告均证明扫描流程能够返回结果，但 **301 是音频容器候选数，不是游戏歌曲数量**，更不能用它推算全库歌曲总数。

### 7.3 诊断价值与失败边界

快速扫描解决的是界面阻塞和可观察性问题，没有解决资源身份问题。无可读歌曲名、无封面、音频包用途未知等缺陷仍然存在。目录报告及 M.zip 的调查进一步证明：需要成熟的 SCSP 专用索引，而不是继续优化同一套通用扫描器。

## 8. V0.2.2-dev：SCSP 原生资源索引突破

### 8.1 关键输入到位

用户上传 `SCSP-Resource-Downloader-0.1.6.zip`。与此前只能查看 README 不同，这次取得实际 Python 源码，能够定位资源名称计算、原版歌曲元数据、ACB/AWB 配对、游戏资源解码和图片处理函数。最重要的技术路线从“打开每个文件并猜测”变为“从真实 Catalog 中选择目标条目，然后直接访问文件”。

| 上游模块 | 研究价值 |
|---|---|
| `scsp_download.py` | Catalog、文件名计算、资源类型处理 |
| `resource_taxonomy.py` | 资源业务分类 |
| `audio_companions.py` | ACB/AWB 配对规则 |
| `build_song_names.py` | 主数据与本地化数据生成曲名表 |
| `scsp_audio_export.py`、`scsp_audio_index.py` | CRI 容器及导出技术参考 |
| `scsp_image_preview.py` | Unity 图片解析思路 |
| `scsp_listen.py` | 试听参考 |
| `scsp_update.py`、`prepare_runtime.py` | 索引及运行环境参考 |

实际随播放器引入的只是三个上游 Python 文件，其他模块不应被描述为全部集成。新适配器 `engine/music_index.py` 组织本地歌曲数据；`src/IndexEngine.cs` 连接 C# 与 Python；`Audio.cs` 扩展原生资源准备流程。许可证文件自此随工程分发。

### 8.2 实际导入方式

从 Downloader 发行版选择 `official-current-index.json`，同目录放置版本一致的 `song-names.json`。播放器按索引计算并检查哈希文件名，直接定位 `D` 下的主音频包；必要时按原始名称匹配 AWB。歌曲封面当时仍是初步候选提取方案。旧版通用扫描器退居辅助诊断位置。

### 8.3 开发时测试与用户实机反馈

原 `VALIDATION.md` 记载两个 Python 测试通过，使用模拟数据验证文件名、路径、大小、主 ACB、AWB、曲名及带前缀的 PNG。交付时还没有取得完整实际索引文件，不能宣称真实解码已经成功。

随后用户跳过 `Install_Image_Dependencies.bat`，直接导入真实索引。实际反馈：**可以找到音乐并播放，但没有封面。** 截图显示 192 项歌曲，日文/英文官方曲名，`Going my way` 正在播放，进度约 00:54 / 02:02。这个实机结果独立证明音乐读取、曲名显示和音频播放链路已工作；没有证明 192 项均经过完整试听。

### 8.4 真实索引报告

用户之后上传 `SCSP_index_report_v022(1).json` 与 `official-current-index.json`。两者的版本字段完全一致，详见第 21 节。本次重新计算 V0.2.2 报告：

| 检查项 | 数值 |
|---|---:|
| Catalog 条目 | 194,507 |
| `localized` | 192 |
| `identity_supported` | 192 |
| `local_candidates` | 192 |
| `catalog_main_codes` | 192 |
| `issues` | 空数组 |
| 无封面候选 | 70 |
| `No module named 'PIL'` | 122 |
| `awb` 字段为空 | 192 |

注意 AWB 为空只说明这些报告项没有匹配到外置 AWB 条目；不表示所有 SCSP 音频都不使用 AWB，也不代表这些容器没有内部音频库。192 项均为主歌曲包候选，仍需要核验实际子音轨。

### 8.5 为什么这是第一次重大突破

不再需要在数十 GB 的游戏缓存中逐个打开资源；曲名、音频逻辑名称与本地路径建立了实际关联，已具备播放器的核心输入能力。V0.2.2-dev 因此被确立为音频播放回退基线。后面所有封面和界面开发都应尽量保留它已经验证的音频处理路径。

## 9. V0.2.3-dev：歌曲封面匹配与 Python 环境隔离

### 9.1 从真实索引发现命名规则

V0.2.2 的封面规则对三位编号有依赖，导致很多不补零的封面名找不到对应候选。真实索引证明 SCSP 歌曲封面命名为 `music_jacket_<十进制正整数>.png`，例如编号 005 的歌曲对应 `music_jacket_5.png`，而不是 `music_jacket_005.png`。歌曲编号可有缺号，也不是按当前歌曲数量连续排列。

本次重新遍历真实 Catalog，获得 193 个不同数字封面编号，全部 `resource_type=1`。192 项历史歌曲都具有唯一匹配条目，剩余编号为 175（不在当时主歌曲报告中）。非数字 `music_jacket_shinyrunway.png` 不按上述规则自动匹配。将 192 个封面键与 Snap2HTML 文件清单比对，192 个文件名与大小全部一致。完整证据见第 22 节。

### 9.2 两类失败不能混为一谈

- 70 项：旧规则没有发现封面候选，单纯安装图片库不会解决。
- 122 项：已经进入图片处理路径，但缺少 `PIL`（Pillow 的导入模块）；必须处理依赖或换用其他图片引擎。

因此本版同时修复数字编号规则与依赖安装方式，而不是仅仅让用户重装 Python。

### 9.3 独立 `.venv` 方案

用户此前担心旧版 `python -m pip install` 会把库安装进主 Python 环境。V0.2.3 改为播放器目录内的独立 Python 虚拟环境，新增 `requirements-cover.txt` 和 `engine/check_cover_env.py`。虚拟环境只服务于封面相关处理，音频 `prepare` 仍使用原先已验证的 Python 调用路径。

| 直接依赖 | 历史固定版本 | 用途 |
|---|---|---|
| UnityPy | 1.25.4 | 读取 Unity 资源 |
| Pillow | 12.3.0 | 图片解码、导出 |
| lz4 | 4.4.5 | 资源解压 |
| cryptography | 50.0.2 | 上游资源格式处理 |
| numpy | 2.5.4 | 数据和图像计算 |

这些是当时脚本选择的版本，不代表全部间接依赖已锁定，也不代表所有 Wheel 在 Windows/Python 3.14 兼容。安装成功前需检查虚拟环境位置及导入测试，不允许失败后静默转为全局安装。

### 9.4 历史验证及风险

真实索引与稀疏模拟文件测试得到 192 项音乐记录和封面定位；与 V0.2.2 的关闭封面输出一致。音频核心文件和 `prepare` 未改。图片测试使用人工带四字节前缀的 PNG，不代表真实 Unity 封面解码成功。仍未取得 Windows 联网安装或完整封面实测结果。

## 10. V0.2.4-dev：本地安装与一键卸载

### 10.1 用户关心的实际问题

除了不污染全局 Python，用户进一步明确：是否写入 C 盘、是否修改注册表、是否只删一个文件夹即可卸载干净。V0.2.3 虚拟环境虽然位于项目内，但 pip 默认下载缓存和安装临时文件仍可能写入系统盘。因此新增更严格的安装隔离和一键卸载机制。

### 10.2 新增文件与职责

| 文件 | 职责 |
|---|---|
| `tools/cover_environment.py` | 安装、临时目录隔离、位置检查、卸载 |
| `tools/test_cover_environment.py` | 安装器模拟测试 |
| `Uninstall_Image_Dependencies.bat` | 关闭播放器后确认清理项目依赖 |
| 修改 `Install_Image_Dependencies.bat` | 调用新的项目内安装器 |

安装器只在项目根创建 `.venv` 和 `.cover-install-tmp/setup-*`。清理自己的 pip/Python 环境变量输入，设置子进程的 TEMP、TMP、TMPDIR，验证临时目录实际位置后才继续。使用 `venv --without-pip` 创建环境，通过 `ensurepip` 提供 pip，再用虚拟环境 Python 的 pip 安装。`--require-virtualenv`、`--no-user`、`--no-cache-dir`、`--only-binary=:all:` 等参数限制安装范围；明确使用 PyPI 地址。完成后 `pip check` 和导入自检，最后写入就绪标志 `.scsp-cover-ready-v023`。

正常结束或安装失败都会尝试清理本次新建的临时目录；失败时 `.venv` 可能保留，需要用户通过卸载入口清理。不会默认清理共享 pip 缓存。卸载前检查根目录项是否为链接或重解析点，避免误删除指向其他位置的目录。

### 10.3 实机第一次反馈：文件夹不存在

用户先误运行卸载脚本。窗口输出 `Not present: ...\.venv` 与 `Not present: ...\.cover-install-tmp`，表示该项目没有需要清理的目标；不是文件夹被隐藏，也不是程序安装到其他磁盘的证据。安装脚本与卸载脚本含义必须明确区分。

### 10.4 实机第二次反馈：tpk_ar 安装失败

执行安装后，G 盘软件目录中出现 `.venv`，pip 能识别多个依赖包，但最终报错：

```text
ERROR: Could not find a version that satisfies the requirement tpk_ar (from unitypy)
ERROR: No matching distribution found for tpk_ar
```

随后安装器提示失败，并且没有执行全局 pip 备用安装。该问题与代码中的 `--only-binary=:all:` 限制相关：UnityPy 的间接依赖 `tpk_ar` 当时仅提供源码分发包。不能把它简单解释为 Python 3.14 损坏，也不应直接删除用户已有的主 Python 环境。

### 10.5 结论

隔离机制本身可以通过模拟测试，但依赖集没有完成真实安装。当前不使用该历史安装器作为正常功能的前提。即使隔离成功，也只能保证脚本的目标和指定缓存范围，不能承诺 Windows 运行历史、安全软件日志、.NET SDK 缓存等完全没有 C 盘写入。

## 11. V0.2.5-dev：依赖兼容性修复

### 11.1 修复方向

针对 V0.2.4 的实机错误，固定 `tpk_ar==0.2.4`，依据 [该版本的 PyPI 发布页](https://pypi.org/project/tpk-ar/0.2.4/#files) 所显示的分发形式，只对 tpk-ar 允许源码包；其他依赖继续限制为 Wheel。保留项目内安装目录、缓存限制、临时目录隔离及一键卸载，不要求用户降级 Python。

此处不应把对一个纯 Python 源码包的例外当作对所有源码构建的许可。源码包构建仍然可能执行其构建逻辑；即使在 venv 里，也不构成对第三方代码的安全沙箱。

### 11.2 测试与状态

原 `VALIDATION.md` 记录安装器 5 项测试、资源索引 3 项测试通过。本文再次执行 V0.2.5 的 `tools/test_cover_environment.py` 单元测试，5/5 通过；V0.2.4 的同类测试 3/3 通过。测试模拟安装和失败清理，不进行真实 PyPI 下载或 Windows 安装。

V0.2.5 没有后续成功显示真实封面的实机验收记录。用户提出关键问题：MirishitaMusicPlayer 好像根本不需要这样反复安装 Python 库，是否真正参考了它的实现？这个问题促成下一次底层架构转型。

### 11.3 经验教训

在确认某技术路线长期适用之前，不应投入过多精力解决其附带的安装与兼容问题。已经存在成熟 C# 桌面播放器参考，而主要界面和音频本来就在 C# 中，继续依赖 Python 图片库会增加交付和维护复杂度。V0.2.3–V0.2.5 的尝试仍具有环境隔离经验价值，但不再作为现行封面引擎维护。

## 12. V0.3.0-dev：C# 原生封面重大突破

### 12.1 重新审查 MirishitaMusicPlayer

重新阅读用户提供的 V1.8.1 源码，重点转到 `AssetsTools/UnityHelpers.cs`、`PinnedBitmap.cs`、`Forms/SongSelectForm.cs` 与 `.csproj`。发现原项目通过 AssetsTools.NET / Texture 读取 Unity 纹理并转换成 C# 图像对象，发行版不要求用户配置 UnityPy 或 pip。

开发决定：保留已成功的 SCSP Catalog 和音频准备模块，封面单独迁移到 C#。这属于针对一个模块的架构替换，不是把整个项目或第三方播放器直接覆盖。

### 12.2 新版技术组件与文件

| 项目 | 版本/处理 |
|---|---|
| AssetsTools.NET | 3.0.5 |
| AssetsTools.NET.Texture | 3.0.2 |
| NAudio | 保持 2.2.1 |
| `src/NativeCovers.cs` | 新增的 C# 原生封面模块 |
| `src/IndexEngine.cs` | Python 索引调用统一跳过 Python 封面提取 |
| `engine/music_index.py` | 提供封面条目、路径和报告给 C# |
| `NuGet.Config` | 新增，控制依赖还原来源 |
| `Build_and_Start.bat` | 项目内 NuGet 缓存及构建 |

从当前发布路径删除 `Install_Image_Dependencies.bat`、`Uninstall_Image_Dependencies.bat`、`requirements-cover.txt`、`engine/check_cover_env.py`、`tools/cover_environment.py` 等不再需要的封面依赖文件，以及旧 `tools/extract_jackets.py`。并不是把整个 Python 引擎删除；`music_index.py` 与 `scsp_download.py` 仍然负责索引和音频资源准备。

### 12.3 封面处理的基本原理

真实索引中的歌曲封面是 `resource_type=1`。上游 `decode_asset` 对这类资源移除四字节前缀。C# 在验证文件名和大小后，读取有效负载，若是 PNG/JPEG 则直接读取，若是 `UnityFS` 则加载 AssetBundle，定位唯一与资源名相符的 Texture2D，使用 `TextureFile.ReadTextureFile`、`FillPictureData`、`DecodeTextureRaw` 得到像素，处理 BGRA 的上下翻转并存成 PNG。

这个策略之所以可行，是因为真实的封面业务名称已知，不再需要在一个 Unity 包内随意挑选最大图或第一张纹理。匹配失败时报告原因，不使用网络图片冒充游戏封面。对于其他资源类型或 Unity 版本支持问题仍需进一步验证。

### 12.4 实机验收：封面与播放同时成功

用户上传 V0.3.0-dev 的实际界面截图，并明确反馈：**有封面了，也能正常播放音乐。** 截图显示 192 项歌曲，包括 Ambitious Eve、夢咲きAfter school、ヒカリのdestination、Spread the Wings!! 等带原版封面的卡片，底部正在播放 VOY@GER，播放区同样显示相应封面，进度约 01:03 / 02:07。

这是第二次核心技术突破。它确认 C# AssetsTools.NET 方案在用户的真实 SCSP 数据上可工作，也避免了前面多次 Python 图片依赖安装的障碍。但是截图只覆盖部分封面，不能将其写成全部 192 张均已视觉校验；单首、批量导出和全音轨也仍需单独验收。

### 12.5 维护决定

正式将 V0.3.0-dev 定位为音乐播放及 C# 原版封面回退基线。停止继续修补 Python 图片环境；后续只在有明确收益时改动已成功的音频及封面核心。

## 13. V0.3.1-dev：连续滚动浏览

### 13.1 用户需求

用户不希望每次浏览歌曲都点击“上一页／下一页”，而是想在同一个歌曲库中一直向下滑动。V0.3.0 以每页 60 项显示，192 项分成 4 页。该方式对初期减少界面控件数量有帮助，但歌曲浏览体验不自然。

### 13.2 实际修改

移除页码及上一页、下一页按钮，不再按每页 60 项截断过滤结果；保留自动换行、封面、曲名、搜索、歌曲总数及底部播放器。仍使用当时已有的 `FlowLayoutPanel`。实际相邻 ZIP 对比显示，只修改 `MainForm.cs`、项目版本号及三个说明/验证文档，其他 27 个文件内容一致。

### 13.3 后续暴露的问题

取消分页后，一次创建的歌曲卡片数量从最多 60 增至全部 192。每张卡片主要包含 Panel、PictureBox、Label，约 576 个子控件（不含其他界面部分）。连续列表有了，但大量控件重排、绘制以及图片对象管理没有得到相应优化。V0.3.4 时用户报告滚动渲染问题，后来由 V0.3.5、V0.3.6 专门解决。

### 13.4 与开发环境有关的用户疑问

用户还询问 `.NET 9 SDK` 与 `Build_and_Start.bat`、`Run_SelfTest.bat` 的关系，以及误运行自检是否会影响系统。该阶段明确区分开发构建和日常运行；自检是开发工具，不需要普通用户每次执行，可能产生 tests/bin、tests/obj 和 NuGet 缓存。详见第 25 节。

用户观察到导入索引对话框似乎默认打开以前的 Downloader 目录。源码中只设置 `FileName = "official-current-index.json"` 与筛选、标题，没有把某个个人 Downloader 路径设为 `InitialDirectory`。Windows 文件选择对话框可能记住上次位置，这不是播放器已经实现设置记忆的证据。

## 14. V0.3.2-dev：进度条跳转修复

### 14.1 真实问题

用户上传 `11月28日.mp4`，反馈拉动音乐进度条会停止播放。旧版 `Audio.Seek` 在同一输出对象上执行 Stop，修改 `AudioFileReader.CurrentTime` 后立即 Play。NAudio 输出线程停止过程可能异步完成，因此存在停止与重新启动竞争的风险。历史调查确认了这一可疑实现，但没有取得 Windows 线程跟踪来证明唯一根因。

旧流程可以概括为：记录是否播放 → 停止当前输出 → 设置时间 → 若原来播放则立即重新播放同一输出。这个逻辑在快速拖动或输出未完成清理时可能产生意外停止。

### 14.2 修复方式

保留已经解码的文件路径及当前音量，重新创建 `AudioFileReader` 与 `WaveOutEvent`。跳转时打开同一已准备文件，定位新的时间，再根据旧播放状态决定是否播放，不重新解码 ACB。底部时间显示在拖动过程中显示目标时间，松开鼠标后再实际跳转。避免在每一个微小拖动事件中重复构建输出。

| 场景 | 设计行为 |
|---|---|
| 播放中向前或向后跳转 | 定位后继续播放 |
| 暂停中跳转 | 保持暂停，等待继续 |
| 拖到末尾 | 到达 EOF；不是自动循环指令 |
| 结束后播放 | 从头重播已准备的文件 |
| 切歌或关闭窗口 | 正常释放旧的 reader 与输出对象 |

### 14.3 同时移除停止按钮

用户指出底部“停止”按钮没有必要，保留播放/继续与暂停即可。新版只去掉 UI 按钮，内部 `Stop`、`Close` 和释放逻辑仍有资源管理意义，不能为了界面精简直接删除所有停止能力。

### 14.4 验证边界

`Audio.cs` 与 `MainForm.cs` 发生实际修改。索引测试通过属于与音频跳转相互独立的回归检查。Windows 声卡实际跳转体验、输出释放时间及异常重启行为仍需实机测试。

## 15. V0.3.3-dev：单曲循环

### 15.1 新需求与状态管理

用户希望增加循环播放功能。新增底部 `单曲循环` 复选框，默认关闭。该版本的循环专指当前歌曲自然播放完毕后重复，并非随机播放、列表循环或全库自动下一首。

原始做法若只看 `PlaybackState.Stopped`，可能将手动停止、切歌、跳转、错误等情况误判为歌曲自然结束。新版通过每个输出实例独有的完成通知及播放意图进行约束：`PlaybackStopped` 只更新对应完成对象，UI 定时器根据自然 EOF、状态、错误结果、循环开关以及 `repeatArmed` 判断是否重播。具体代码见第 23 节。

### 15.2 同时移除未分类音频入口

用户询问“显示未分类音频”是否还有价值。它来自最初通用扫描器；目前的主资源索引已专门筛选歌曲，不需要日常展示语音、音效和身份未知的容器。删除复选框，但保留默认过滤，内部诊断字段仍在清单及报告中。不会删除游戏原文件。

### 15.3 实机证据与未完成项

后续用户的 V0.3.3 截图显示复选框已勾选，Black Reverie 正在播放，界面与歌曲封面正常。截图证实控制项存在及正常播放，不能单独证明歌曲自然结束后的循环边界完全正确。Gakumas 后续又专门改善了自然结束状态处理，值得反向研究，但不应直接覆盖 SCSP 版本的 ACB 处理模块。

## 16. V0.3.4-dev：界面精简与导出体验

### 16.1 历史调试信息的处理

用户询问封面下方“主歌曲包候选（音轨待核验）”与右下角“子音轨”的意义。前者表示根据索引选中主歌曲音频包，尚未核验其中所有音轨；后者对应 vgmstream 的 Subsong（`-s`）参数。它们最初为技术验证而设置，不是普通播放器日常必须展示的操作。

用户也询问“关联封面”，该按钮是旧版手动指定图片的功能；现行原生封面可以自动关联，故不需要在主界面保留。导出窗口的原始警告每次都会提醒“不保证完整歌曲”，影响体验。用户希望精简。

### 16.2 实际 UI 修改

| 旧功能或文案 | 新处理 | 内部保留情况 |
|---|---|---|
| 卡片灰色诊断文字 | 从卡片删除 | `Evidence` 和索引报告保留 |
| 子音轨数字框 | 删除可见控件 | `Song.Subsong` 保留；原生索引默认 1 |
| 关联封面按钮 | 删除 | 已验证的自动封面解析保留 |
| 单首导出警告 | 取消前置确认 | 保存路径与已有文件保护保留 |
| 批量导出长警告 | 简化为当前列表数量确认 | 每项错误记录保留 |
| 歌曲卡片高度 | 缩短 | 封面及曲名保留 |

源码中仍可见旧扫描或补充封面辅助函数，没有可见入口不等于所有内部代码均已清理。导入旧歌曲清单时，可以继续使用清单中的有效 Subsong。取消提示不意味着完整音轨已经核验。

### 16.3 导出行为的边界

单首导出直接打开保存窗口；批量导出以当前筛选列表为范围，不一定是整库。原音频解码、WAV 写出、文件名处理与不覆盖已有文件的保护机制均保留。用户截图记录的是确认窗口，而非导出成功文件，所以本档案不把这些截图当作全量导出通过证据。

### 16.4 为什么要继续精简

目标是让用户看到真正需要的封面、曲名、播放与导出功能。开发诊断信息应留在报告中，而非铺满主界面。删除 UI 之前必须核实内部字段是否仍被解码、导出或兼容功能使用。

## 17. V0.3.5-dev：自绘虚拟化列表

### 17.1 实机问题与专业术语

用户上传 `Desktop 2026.11.28 - 09.10.16.71.mp4`，反馈拉动右侧“条”会出现 Bug。右侧整体是垂直滚动条（Vertical Scrollbar），可拖动的部分是滚动滑块（Scroll Thumb）。历史视频分析描述了滚动时的空白、重影、画面错乱及窗口调整后部分恢复现象。

此前 V0.3.1 的连续滚动采用大量 WinForms 子控件，V0.3.4 的 192 个卡片需要约 576 个主要子控件，属于很可能加重重绘负担的实现方式。但没有 Windows GPU/绘制调用跟踪，不能断言每一处异常都由控件数单独造成。

### 17.2 重新审查参考实现

MirishitaMusicPlayer 的 SongSelectForm 也使用 FlowLayoutPanel，但主要使用一个 PictureBox 表示一首歌。没有发现其该处实现虚拟化列表。因此 SCSP 并非直接照搬 Mirishita 的布局，而是独立实现更适合当前全量浏览的自绘方案。

新增 `SongGrid.cs` 与 `SongGridLayout.cs`，改为单个双缓冲画布和独立 VScrollBar。屏幕只绘制与裁剪区域相交的歌曲卡片，点击位置由布局计算映射到歌曲索引。底部控制条、索引和音频模块不属于本次改造范围。

### 17.3 首版虚拟化的缓存策略

最初缓存最多 96 项，未缓存的封面在绘制路径中使用 `Image.FromFile` 并创建 160px 位图，显示时再绘制到 154px。采用 LRU 释放旧图片，以控制内存。对于歌曲库较大的软件，此类限制有合理性；但对当时 192 张封面，它会造成不必要的重复读取、解码及缩放。

### 17.4 结构性进步及未完成的优化

解决了大量独立子控件移动与绘制的问题，新增选中边框、布局可见区域计算、滚动末项可达性、窗口缩放适配。历史验证文档记载 12,000 组布局模型测试，但没有真实 Windows 绘制帧率测试。后续用户继续报告默认窗口轻微卡顿、最大化卡顿更加明显，右侧滑块表现仍然不自然。这说明只做虚拟化并不充分。

## 18. V0.3.6-dev：平滑滚动与性能突破

### 18.1 用户实机反馈与视频调查

用户上传 `Desktop 2026.11.28 - 09.40.30.72.mp4`，明确反馈最大化窗口时滚轮滚动卡顿、滑块拖动异常，默认窗口也可能存在类似问题。曾发生文件处理环境异常，第一轮无法读取视频和旧版工程，未生成新版。随后恢复访问，读取了 V0.3.5 源码并提取视频画面。

历史视频调查记录约 59.45 秒、2560×1440、120 FPS；前段为默认窗口，后段为最大化窗口。视频录制帧率不是程序实际绘制帧率，不能据此认定程序实现了 120 FPS。用户反馈是优化的主要实机依据。

### 18.2 实际源码审计发现的五类问题

| 问题 | V0.3.5 的实际机制 | 影响 |
|---|---|---|
| UI 线程读磁盘 | 绘制过程中缓存未命中时调用 `Image.FromFile` | 读盘、解码、缩放阻塞绘制 |
| 缓存容量 | `CacheLimit=96` | 往返浏览全库时可能淘汰并重载 |
| 二次缩放 | 160px 缓存绘制至 154px，使用插值 | 最大化可见封面多时增加绘制成本 |
| 滚轮步长 | Windows 3 行设置下约一整排 193px | 位置跳变明显，不够自然 |
| 重绘调用 | 滚动条值变化与 `ScrollTo` 路径均可能 `Invalidate` | 冗余重绘请求，滑块与画面同步不够理想 |

每个问题均在旧源码中有对应代码；它们是否贡献了全部实际卡顿，仍不能在没有性能采样的情况下精确量化。

### 18.3 V0.3.6 的设计

1. 在后台 `Task.Run` 分批读取和缩放图片，禁止绘制路径读取文件或生成新位图。
2. 缩略图统一为 154×154 像素的 32 位预乘 Alpha 位图，直接用于网格。
3. 每批最多 8 张，返回 UI 线程后由当前歌曲库缓存接管；过期任务的位图释放。
4. 缓存完整导入歌曲库的有效封面路径，而不再只保留 96 项；搜索改变可见列表但不重新解码同一批封面。
5. 鼠标滚轮产生目标位移，通过约 15ms 的 UI 定时器与实际经过时间产生平滑动画。
6. 垂直滚动滑块/轨道直接定位，按下时取消滚轮动画，避免动画把滑块拖回旧位置。
7. 程序主动更新滚动条时屏蔽重复回调；相同整数偏移不重复刷新。
8. 窗口大小改变时重新计算列数及有效范围，尽量保留浏览锚点；最大化仍是同一个列表，不恢复分页。

### 18.4 为什么全量缓存更合适

192 × 154 × 154 × 4 = 18,213,888 字节，约 17.37 MiB，只是缩略图像素的理论内存量，不包括 Bitmap、GDI、集合及窗口其他对象。对当时的歌曲库，使用这部分内存可减少滚动过程中重复加载成本。未来歌曲数显著增长时应重新测量内存，不需要机械保持全量缓存策略。

### 18.5 实际新增模块与回归保护

新增 `src/SmoothScroll.cs` 与 `tests/test_smooth_scroll_model.py`；`SongGridLayout.cs`、`Audio.cs`、`NativeCovers.cs`、`IndexEngine.cs`、上游 Python 引擎及构建依赖均不变。`MainForm.cs` 只更新版本、默认报告名及列表接入参数。源文件中的鼠标滚轮动画、位移计算、取消动画、缓存所有权等实现独立于音乐播放。

### 18.6 用户实机验收：性能明显改善

用户提供 `Desktop 2026.11.28 - 10.06.43.74.mp4` 并明确反馈：**解决的很好，效果明显。** 这是第三个特别重要的长期回退节点（音频、封面之后的界面性能）。它证明优化方向在实际使用体验上有效，但未获得平均帧率、P95 帧耗时、内存曲线或完整多分辨率压力测试，不应将 60 FPS 目标写成实测稳定指标。

后续开发应保留 V0.3.6 的滚动和缩略图架构。若新功能造成卡顿，优先比较该版本与新版本的 `SongGrid.cs`、`SmoothScroll.cs` 和 `SongGridLayout.cs` 差异。

## 19. V0.3.7-dev：单击切歌与公开发布基线

### 19.1 用户需求

播放音乐时，点击其他歌曲封面直接播放新歌，而不必再点击一次“播放 / 继续”。暂停状态是否自动播放并未被要求，因此为了避免浏览时意外播放，现行实现保留暂停时仅选中的行为。

### 19.2 实际实现

`SongGrid` 新增单击事件，与键盘选择和双击激活事件分开。`MainForm.HandleSongClick` 先检查忙碌、关闭及同一歌曲，再在 `SelectSong` 关闭旧音频之前取得 `audio.State == PlaybackState.Playing`。选中新歌后，只有旧状态为播放中才调用原 `Play()`。

| 操作 | 预期行为 |
|---|---|
| 播放中单击其他封面 | 自动切歌并播放 |
| 单击当前正在播放的歌曲 | 不重复打开，不重置进度 |
| 暂停时单击其他封面 | 仅选择 |
| 双击封面、按 Enter | 激活并播放 |
| 键盘方向键 | 选择、滚动到可见位置 |
| 首次播放需要解码 | 保留原忙碌限制；忙碌时暂不接收下一次切歌 |

重要细节是先保存旧播放状态，再执行会关闭音频的选曲函数。如果颠倒顺序，选曲完成后读取到的状态通常已是 Stopped，自动播放就不会触发。此版本不尝试实现无间隙切歌或多任务预解码。

### 19.3 本次源码差异及验证

V0.3.6 与 V0.3.7 共 36 个文件，其中 30 个逐字节一致，只有 6 个文件发生变化：`src/MainForm.cs`、`src/SongGrid.cs`、`src/SCSPMusicPlayer.csproj`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`。本次重新运行现行 Python 索引测试和独立滚动数学模型测试，共 6/6 通过。没有可用 Windows/.NET SDK，单击切歌的完整实机回归仍需要用户确认。

### 19.4 GitHub 公开发布与姊妹项目

用户已明确告知 SCSP Music Player 发布到 GitHub。本次打开公开仓库，确认 main 分支包含 `SCSP_Music_Player_V0.3.7-dev`、根 README 和 LICENSE，仓库展示 GPL-3.0。此处确认的是公开仓库的当前可见内容，不虚构 Releases 中存在预编译安装包，也不宣称本地历史 ZIP 已与远端每个文件重新逐字节核对。

以 SCSP V0.3.7-dev 为基础，Gakumas Music Player 随后完成自己的资源索引适配、下载、分类等开发。它们共享播放器架构，但仍是两个独立游戏适配项目。当前 SCSP 的新功能移植规划见第 28 节。

---
## 20. 当前工程结构与技术架构

### 20.1 V0.3.7-dev 源码包目录

以下为本次从真实 V0.3.7-dev ZIP 中读取的结构（共 36 个文件，不计目录条目）。生成后的 app、缓存及数据子目录不属于原始源码包。

```text
SCSP_Music_Player_V0.3.7-dev/
├── Build_and_Start.bat
├── Start.bat
├── Run_SelfTest.bat
├── LICENSE
├── NuGet.Config
├── README_简体中文.md
├── SOURCE_NOTES.md
├── VALIDATION.md
├── data/
│   └── README.txt
├── Demo/
│   ├── jacket_demo_01.png
│   ├── jacket_demo_02.png
│   ├── jacket_demo_03.png
│   ├── music_demo_01.wav
│   ├── music_demo_02.wav
│   ├── music_demo_03.wav
│   └── scsp_music_manifest.json
├── engine/
│   ├── audio_companions.py
│   ├── music_index.py
│   ├── resource_taxonomy.py
│   ├── scsp_download.py
│   └── test_music_index.py
├── src/
│   ├── Audio.cs
│   ├── IndexEngine.cs
│   ├── Library.cs
│   ├── MainForm.cs
│   ├── NativeCovers.cs
│   ├── Program.cs
│   ├── ResourceScan.cs
│   ├── SCSPMusicPlayer.csproj
│   ├── SmoothScroll.cs
│   ├── SongGrid.cs
│   └── SongGridLayout.cs
├── tests/
│   ├── LibraryTest.csproj
│   ├── Program.cs
│   └── test_smooth_scroll_model.py
└── tools/
    └── inspect_sqlite.py
```

### 20.2 模块职责、输入与输出

| 模块 | 主要职责 | 输入 | 输出/状态 |
|---|---|---|---|
| `Program.cs` | 初始化 WinForms 并启动主窗口 | 程序入口 | MainForm |
| `MainForm.cs` | 文件选择、索引任务、搜索、选曲、播放、导出及状态栏 | 用户操作、Song 列表 | UI 状态、任务、报告及导出请求 |
| `Library.cs` | Song 数据模型、清单 JSON、历史扫描与名称匹配 | JSON 或扫描结果 | `List<Song>` |
| `ResourceScan.cs` | 历史通用资源扫描 | 目录、取消令牌 | 文件类型候选 |
| `IndexEngine.cs` | 管理 Python 子进程及输出、取消 | 命令与参数 | stdout、stderr、返回码 |
| `music_index.py` | SCSP 专用本地索引、音频准备 | Catalog、名称表、本地目录或 Song 请求 | 清单、报告、ACB/AWB 有效负载 |
| `scsp_download.py` | 上游资源名算法与资源格式处理 | 条目及资源数据 | 哈希键、解码数据 |
| `resource_taxonomy.py` | 上游资源分类 | 资源元数据 | 分类信息 |
| `audio_companions.py` | 上游同名配套资源处理逻辑 | 音频资源条目 | 配套关系（历史参考；现适配器也实现同名查找） |
| `NativeCovers.cs` | C# Unity 封面解码与 PNG 缓存 | 已验证的封面索引与文件 | Cover 路径、逐项诊断 |
| `Audio.cs` | 音频准备、vgmstream 解码、NAudio 输出与导出 | Song、解码器、音量 | WAV/可播放路径、播放状态 |
| `SongGrid.cs` | 自绘网格、后台缩略图、滚动、鼠标键盘交互 | 全量库及筛选列表 | 可见卡片和选曲事件 |
| `SongGridLayout.cs` | 列数、行数、可见范围、命中、滚动边界 | 尺寸及数量 | 纯数学布局结果 |
| `SmoothScroll.cs` | 滚轮距离、反向目标与时间插值 | delta、系统行数、经过时间 | 目标及中间偏移 |
| `inspect_sqlite.py` | 历史 SQLite 诊断工具 | 用户指定数据库 | 结构诊断，非正常播放器入口 |

### 20.3 当前完整工作流

```mermaid
flowchart TD
    UI[MainForm 导入资源索引] --> IE[IndexEngine 启动 Python]
    IDX[official-current-index.json] --> PY[music_index.py]
    NAMES[song-names.json] --> PY
    DISK[SCSP DMM 数据根 D] --> PY
    IE --> PY
    PY --> LIB[scsp_music_library.json]
    PY --> REP[SCSP_index_report.json]
    LIB --> NC[NativeCovers 可选]
    REP --> NC
    DISK --> NC
    NC --> PNG[项目内 PNG 封面缓存]
    NC --> REP
    NC --> GRID[SongGrid 自绘列表]
    PNG --> GRID
    GRID --> SEL[选中歌曲]
    SEL --> AUDIO[Audio.Prepare]
    AUDIO --> PREP[Python prepare]
    DISK --> PREP
    PREP --> CRI[临时 ACB/AWB]
    CRI --> VGM[vgmstream CLI]
    VGM --> WAV[已解码 WAV]
    WAV --> NA[NAudio 播放]
    WAV --> EXP[安全 WAV 导出]
```

这是一条本地读取链路。虽然随附的上游 Python 源码中含有资源下载能力，V0.3.7 的正常播放器调用并未使用上游网络更新/CDN 下载流程；不能因此认为当前产品已经具有定向下载功能。

### 20.4 程序的状态与线程边界

`MainForm` 持有原始歌曲列表 `songs`、搜索结果 `filtered`、当前选中记录 `selected`、已准备音频路径 `prepared`、音频对象 `audio`、任务忙碌状态 `busy`、关闭状态 `closing` 以及生命周期取消令牌。选曲会关闭旧音频并重置准备路径；播放时如果已准备同一文件，则复用，否则进入异步准备流程。

索引构建使用独立的 Python 进程，标准输出与标准错误通过重定向读取，进度通过 `Progress<string>` 返回界面。封面解码通过 `Task.Run` 执行，列表缩略图也在后台生成，但 UI 控件与已接管的 Bitmap 缓存由 UI 线程处理。音频输出使用 NAudio；输出结束事件只记录通知，具体循环决策由界面定时器执行。滚轮动画另有约 15ms 的 UI Timer，与播放进度约 250ms 的 Timer 分开。

`Run` 在繁重操作期间禁用主按钮、网格、资源目录与进度条，结束后恢复；索引使用关联取消令牌。窗口关闭时若任务仍忙碌，先发出取消请求，等任务退出后继续关闭。Python 子进程取消时尝试终止进程树。以上是源码设计，不是所有异常退出场景均已经经过 Windows 压力测试。

### 20.5 当前运行依赖的真实情况

| 依赖 | 当前用途 | 是否随源码包附带实际二进制 |
|---|---|---|
| .NET 9 SDK x64 | 编译源码 | 否 |
| .NET 9 Desktop Runtime x64 | 运行 framework-dependent WinForms 程序 | 否 |
| Python 3 | 索引与音频有效负载准备 | 否 |
| NAudio 2.2.1 | 音频读取、声卡输出、PCM WAV 写入 | 否，NuGet 还原 |
| AssetsTools.NET 3.0.5 | Unity AssetBundle 与资源对象解析 | 否，NuGet 还原 |
| AssetsTools.NET.Texture 3.0.2 | Texture2D 解码 | 否，NuGet 还原 |
| AssetRipper.TextureDecoder | Texture 包的间接依赖 | 随 NuGet 依赖还原，不单独让用户安装 |
| vgmstream CLI | CRI 等游戏音频转 WAV | 否，用户提供兼容工具及配套文件 |
| UnityPy / Pillow / NumPy | V0.2.x 历史 Python 封面方案 | 当前不需要 |
| lz4 / cryptography | 上游部分特殊资源类型可能需要 | 不是当前已验证主歌曲/封面流程的常规安装前提 |
| Unity Editor | 不参与播放器运行 | 不需要 |

特别注意：当前“不需要 pip”指已验证的索引与音频流程、C# 封面处理不要求历史 Python 封面依赖。不能把上游支持的所有特殊资源类型都解释为无条件不需要第三方 Python 模块。若未来资源采用不同类型，必须重新验证依赖与处理策略。

## 21. 资源索引与歌曲名称处理

### 21.1 实际测试索引版本

本次直接读取用户提供的 `official-current-index.json`，文件为 131,096,887 字节（约 125.0 MiB）。以下字段均来自该实际文件，而非推测：

| 字段 | 值 |
|---|---|
| `schema` | 1 |
| `game_version` | `2.20.0` |
| `resource_version` | `20006500@J4DbvtN7JR5o2Fo2/VknA0Y=` |
| `catalog_count` | 3 |
| `catalog_bytes` | 4,723,253 |
| `entries` | 194,507 项 |
| `source_kind` | `official_catalog` |
| `version_source` | `user game console/version arguments` |
| `official_live_latest_verified` | false |
| `sha256_covered_entries` | 0 |

194,507 指资源索引条目数量，不是本地文件数量，也不是歌曲数量。原始 Catalog 的字节数与转成详细 JSON 后的文件体积属于不同表示方式。该快照没有确认当日游戏服务器的最新版本，本文不将它称为截至 2026-12-01 的最新官方游戏索引。索引还明确没有覆盖条目的内容 SHA-256 值，因此当时实际的本地匹配依据是索引文件名及大小，不是对所有资源正文的密码学完整性认证。

### 21.2 资源索引字段

| 字段 | 适配器中的作用 |
|---|---|
| `id` | Catalog 条目标识，用于识别资源、去重候选 |
| `name` | 原始业务文件名，例如 `001_ambeve.acb` |
| `label` | 资源逻辑标签 |
| `type` | ACB、AWB、PNG 等逻辑类型 |
| `resource_type` | 有效负载处理方式；不等于文件扩展名 |
| `file` | 游戏缓存中的哈希式文件名 |
| `size` | 预期本地原始文件字节数 |
| `checksum` | 上游用于计算真实缓存文件名的校验字段 |
| `label_crc` | 标签 CRC 字段，用于名称计算 |
| `seed` | 特定上游资源处理所需字段；不是歌曲 ID |
| `contents`、`content_addresses` | 包内内容及地址信息；当前主歌匹配不需要遍历全部内容 |
| `dependencies` | 资源依赖关系；当前封面方案并未实现任意复杂图集依赖回溯 |
| `sha256`（可选） | 若条目提供，则在实际提取时按内容核对 |

不应混淆 `file`（缓存文件名）、`name`（业务名称）、`id`（Catalog 条目标识）与歌曲编号。真实数据中的 `music_jacket_5.png` 逻辑类型是 png，但本地文件可能是带前缀的 Unity AssetBundle，不能只根据逻辑扩展名使用普通图片查看器打开。

### 21.3 哈希文件名映射算法

实际来源是上游 `scsp_download.py` 的 `real_name(info)`。算法顺序为：8 字节大端 checksum + 上游定义的 size varuint 编码 + 8 字节大端 label_crc；对拼接结果计算 MD5，再作 Base32 编码并删除尾部 `=`。不是对业务文件名直接求 MD5，也不是对实际文件正文求 MD5 得到这个文件名。

```text
metadata: checksum | size | label_crc
        ↓ 固定宽度大端 / varuint 编码
        ↓ MD5
        ↓ Base32（去掉填充字符）
26 字符缓存键
        ↓ 前两位作为子目录
D/<key[:2]>/<key>
```

因此只有缓存键时不能简单反向还原业务文件名；必须取得对应 Catalog 条目或其他可靠映射。此算法用于定位合法已有的本地资源，不是解密任意数据库的方法。索引适配器会重新计算并检查文件名，拒绝与 `[A-Z2-7]{26}` 不符或计算不一致的值。

### 21.4 主歌曲筛选与 ACB/AWB 配对

`music_index.py` 主要选择原始文件 stem 满足三位数字、下划线及小写字母数字代码的主 ACB/AWB，并通过上游 `classify_resource` 判断 `audio_song` 类别。利用 `discover_songs(entries)` 的身份结果和可信名称表辅助识别，而不是依赖 `@UTF` 签名就把容器列为歌曲。

具体步骤：

1. 检查根目录下 `D` 与索引 schema、版本字段。
2. 建立 ACB/AWB 原始名称索引、歌曲代码分组及数字封面编号分组。
3. 按歌曲代码遍历主音频组，优先主 ACB；只有没有 ACB 条目时才允许 AWB-only。
4. 主资源必须唯一；重复条目报告 `ambiguous primary`，不任意选择。
5. 重新计算缓存键并检查对应本地文件、字节数。
6. 若 ACB 在索引中存在唯一同名 AWB，则该 AWB 必须实际存在且大小匹配；缺失时报告并跳过，不使用相似哈希猜测。
7. 读取版本一致的名称表，按 code 与三位编号确认身份；无可信名称时回退内部代码。
8. 关联封面索引，生成 Song 清单与逐项报告。

本地资源未下载与文件大小不符在索引阶段可能共用一个状态；应结合目录检查判断原因。存在条目并不代表已下载，因此不可以对任何索引文件机械地宣称“可播放全部歌曲”。

### 21.5 曲名数据的实际来源

上游 `build_song_names.py` 研究的官方游戏数据包括：

| 游戏资源 | 数据表 | 作用 |
|---|---|---|
| `masterdata.bytes` | `MstSong` | 歌曲 ID 与内部歌曲代码的身份关联 |
| `localizetext.bytes` | `mlMusic_Name` | 日文/官方曲名 |
| `localizetext.bytes` | `mlMusic_Artist` | 歌手/演唱者文本 |
| `localizetext.bytes` | `mlMusic_ReadName` | 曲名读音文本 |

上游脚本针对特定历史 MstSong 布局进行解析，其源码注释明确提及 2.18.0 的字段结构。不能据此认定所有后续游戏版本字段不变。现行播放器并没有直接内置完整 `build_song_names.py` 或从 M 目录解密数据库，而是消费其生成的 `song-names.json`。历史实机名称表来自用户已取得的 Downloader 发行版；本次没有收到该实际名称表本身，仅通过 V0.2.2 报告确认 192 项名称已关联。

名称表必须具有与资源索引一致的 `(game_version, resource_version)`，`songs` 为映射；当条目 ID 不等于歌曲代码前三位的数值或标题为空时，退回内部歌曲代码。名称表缺失或不匹配并不要求用户重新安装游戏，也不阻止对可定位音频建立基本清单。歌手及读音虽然是上游可提取的数据，当前 `Song` 模型没有专门 Artist 或 Reading 字段，不应宣传已经具备歌手筛选。

### 21.6 Song 数据模型

当前 `Library.cs` 定义：

| 属性 | 含义 |
|---|---|
| `Id` | 内部歌曲代码，例如 `001_ambeve` |
| `Title` | 可信曲名或内部代码 |
| `Audio` | 本地源音频路径 |
| `Cover` | 已提取封面路径，可为空 |
| `Kind` | 音频类型标记 |
| `Evidence` | 歌曲身份/来源诊断 |
| `Subsong` | 子音轨编号，默认 1 |
| `Native` | 原生资源索引条目，可为空 |
| `Companion` | 配套 AWB 等条目，可为空 |
| `CompanionAudio` | 配套本地文件路径，可为空 |

导入 JSON 清单时要求 ID、标题、音频路径及有效正数 Subsong；相对路径以清单所在目录解析，并检查音频存在。缺少封面时可保留音频条目，非原生清单的 Evidence 设为清单指定。这个机制可用于测试、保存本地库、导入合法已解码音频，并非自动生成索引的替代方案。带 Native 的清单仍需要后续原生资源准备；移到其他电脑时绝对路径可能失效。

### 21.7 示例：同一首歌的三种身份

| 曲名 | 内部代码 | 音频业务文件名 |
|---|---|---|
| Ambitious Eve | `001_ambeve` | `001_ambeve.acb` |
| 夢咲きAfter school | `002_yumeas` | `002_yumeas.acb` |
| ヒカリのdestination | `003_hikari` | `003_hikari.acb` |
| Spread the Wings!! | `005_stwing` | `005_stwing.acb` |
| Going my way | `051_goingm` | `051_goingm.acb` |
| 青空 | `100_noctaz` | `100_noctaz.acb` |

用户历史报告中的 192 个代码各对应一个本地主候选。内部代码保留了编号与缩写，实际显示优先使用日文官方标题。不要为了缩短曲名而修改原始索引或删除内部代码。

### 21.8 索引报告的用途和输出位置

每次导入创建独立的 `app/data/<GUID>/`，其中有 `scsp_music_library.json` 与 `SCSP_index_report.json`。原始 Python 清单包含封面候选元数据所需的报告；C# `NativeCovers.Apply` 返回附带真实 Cover 路径的新 Song 列表并更新报告，并非把原先的清单文件重新写成含已提取封面路径的最终列表。需要可重新导入的最终清单时，应使用主窗口“保存歌曲清单”。

报告中的 `counts`、`issues`、`details`、版本字段用于区别缺资源、名称不匹配、封面提取失败、多个候选等情况。当前“索引报告”默认另存名 `SCSP_index_report_v037.json`，包含本地路径与索引元数据，不宜未经清理直接上传公开仓库。因为每次导入新建数据目录，长期重复导入可能积累旧报告及清单，这是后续可优化的缓存维护事项。

## 22. 封面提取与缓存机制

### 22.1 真实封面规则的证据

历史测试索引共 193 个严格匹配 `music_jacket_[1-9][0-9]*.png` 的唯一数字编号资源，全部 `resource_type=1`。192 项 V0.2.2 报告中的歌曲编号均能唯一关联，目录清单显示这 192 个候选文件名和大小匹配。示例来自本次原始 JSON 读取：

| 歌曲 | 原始封面名 | 缓存文件名 | 字节数 |
|---|---|---|---:|
| Ambitious Eve | `music_jacket_1.png` | `2VNRZSAMJD6CTYM3U7XJ2GUP6E` | 442,553 |
| 夢咲きAfter school | `music_jacket_2.png` | `3IBNCFQEINJIACXIPIRNV4VBFU` | 292,871 |
| Spread the Wings!! | `music_jacket_5.png` | `WSPWDW5KDPEAPPLFC6Q2UGPKAQ` | 373,657 |
| Going my way | `music_jacket_51.png` | `XM4FCOW35YFXNBOHNTM2JFE3TM` | 320,282 |
| 青空 | `music_jacket_100.png` | `DNDBNAYSHFY7TZUAE5ZSBTPNSM` | 335,326 |

其中 `Spread the Wings!!` 的位置是 `D/WS/WSPWDW5KDPEAPPLFC6Q2UGPKAQ`。表格提供的是资源定位证据，不包含实际图像或音频内容。文件名与大小匹配不能代替解码或视觉验证；已见的真实封面显示证据来自 V0.3.0 之后的用户截图。

### 22.2 C# 真实解码路径

`IndexEngine` 在调用 `index` 时确保带 `--skip-covers`，Python 只负责定位原始封面。若勾选“提取封面”，C# 再使用 `NativeCovers.Apply`：

```text
报告中的 cover_native / cover_resource / cover_path
  → 核对键格式、实际文件名、业务资源名
  → 检查文件存在、长度与资源类型
  → 如有 SHA-256 则检查内容（首次提取）
  → type 1 去掉 4 字节前缀；0 / 64 原样
  → 检查 PNG/JPEG/UnityFS 签名
  → 查找唯一同名 Texture2D（UnityFS 路径）
  → 解码 BGRA 并转换 Bitmap
  → 保存 PNG 临时文件并移动到缓存目标
  → 更新 Song.Cover 与报告
```

`NativeCovers` 的文件输入上限为 64 MiB，像素数上限为 16,000,000。该限制是程序保护性选择，不是游戏协议所规定的所有封面最大值。`Texture2D` 匹配接受原始名称或去掉扩展名后的名称，要求唯一，不默认选择不相关纹理。加载 Unity 包时创建临时 `.bundle`，正常流程卸载 AssetsManager 后清理；失败也有清理路径。PNG 先写临时目标，正常移动后删除临时文件。缓存检查会尝试读取 PNG 并核验尺寸，但不是每次命中缓存都重新比较图像与原始包的内容。

### 22.3 封面异常处理

| 情况 | 当前处理 |
|---|---|
| 没有匹配编号 | 无封面候选，保留音乐 |
| 多个匹配编号 | 拒绝自动关联，保留诊断 |
| 资源未下载/大小不符 | 记录缺失 |
| 有效负载签名无法识别 | C# 提取失败，不强行按 PNG 打开 |
| Texture2D 不是唯一同名 | 失败信息包含部分可见纹理名称 |
| 资源类型不支持 | 明确报告，不自动套用其他解码方式 |
| 尺寸超限或损坏 | 拒绝提取，保留音频 |
| 用户取消 | 取消本次任务；既有缓存可能仍保留 |
| 不勾选提取封面 | 仍可建立歌曲列表并播放 |

如果某些 Unity 包缺少内嵌类型树，源码允许在 `app` 放置兼容的 `classdata.tpk`，但不自动下载；必须先根据真实错误判断是否需要。当前未实现 Sprite-only 的独立提取、任意外部图集或复杂依赖回溯。不要未经验证为特殊资源更改名称规则或选择包中第一张图片。

### 22.4 两级缓存必须区分

| 层级 | 路径/位置 | 目的 | 生命周期 |
|---|---|---|---|
| 原版封面 PNG | `app/cache/jackets/v030_<key>.png` | 避免重复解析 Unity 包 | 磁盘持久保存；删除后可重提取 |
| 154px 网格缩略图 | SongGrid 内存字典 | 流畅绘制，避免滚动时读盘 | 当前完整歌曲库；重导入或关闭时释放 |
| 当前播放封面 | `PictureBox.Image` 的单张 Bitmap | 底部播放区显示 | 选曲时读取、替换并释放旧图 |
| 临时 Unity bundle | 封面缓存目录内随机名 | C# 解码中间文件 | 正常任务清理 |

`v030_` 是原生封面缓存协议前缀，不表示软件仍为 V0.3.0。搜索不清理网格缩略图；如果重新导入完整库则取消旧后台任务并释放旧图片。当前播放区的封面显示路径与滚动绘制路径不同，后者才实现了滚动期间不读盘的优化。

### 22.5 全量视觉验收尚需完成

推荐利用报告中的 `cover_candidates_extracted`、`cover_failed`、`cover_skipped` 统计，并随机查看多页或全量封面。报告中的成功代表能够解码出合规图像，不自动等于曲名与图像语义正确。历史 V0.3.0 截图已经确认至少可见部分歌曲封面和 VOY@GER 的播放封面；本次没有取得 V0.3.7 的全量 192 张验收报告，因此保留该测试项为未完成。若将来加入 BGM，不能假定每一段 BGM 都有数字歌曲封面；应另设计公共封面或明确占位规则。

## 23. 音频解码、播放状态与 WAV 导出

### 23.1 真实音频从何而来

SCSP 的主音频候选是 ACB/AWB 等 CRI 资源。ACB 可提供 Cue、音频引用或内嵌数据，AWB 通常用于音频数据容器；两者不一定总是成对以独立文件存在。历史报告中的 192 项均没有外置 AWB 关联，但这只反映该索引的匹配结果。vgmstream 的 Subsong 是选择可解码音频流的编号，并不等于固定的角色数量、声道数量或完整演唱版本。

现行项目对于合法已取得的本地资源恢复原始名称及扩展名，供外部解码器识别；不要求用户把游戏文件批量改名，不修改原始游戏文件。

### 23.2 Audio.Prepare 处理分支

| 源音频情况 | 实际处理 |
|---|---|
| 已有 WAV、MP3、M4A、AAC、WMA、AIFF 等识别扩展名 | 直接返回输入路径，交由 AudioFileReader；实际解码能力依赖系统及 NAudio |
| WAV 签名但无 `.wav` 扩展名 | 拷贝到项目本次音频临时目录并添加扩展名 |
| 原生 Song 带 `Native` 条目 | 启动 Python `prepare`，检查资源并恢复逻辑文件名 |
| 无扩展名、历史签名扫描得到的 ACB/AWB/HCA/OGG/FLAC 等 | 使用已识别类型建立临时文件名，必要时拷贝同名 AWB |
| 需要 CRI 或其他外部解码 | 执行已选择的 vgmstream CLI，将音频写成 `decoded.wav` |
| 外部解码器不存在 | 明确提示需要选择 vgmstream-cli.exe |

Python `prepare` 请求包含当前 Song JSON，复核哈希与本地文件大小，并在有内容 SHA-256 时校验。上游资源有效负载处理支持原样和去头等类型，另有特殊压缩与加密类型分支；后者不是现阶段所有资源已经成功支持的证明。现行封面仅使用自己的 C# 类型处理，不会擅自调用 Python 图片库。

### 23.3 vgmstream 的调用与限制

程序创建独立随机工作目录，并使用 `ProcessStartInfo.ArgumentList` 传参。当前调用形式为：

```text
vgmstream-cli.exe -i -s <Song.Subsong> -o <decoded.wav> <prepared-input>
```

其中 `-i` 为现有解码调用的忽略循环处理选项，`-s` 选择子音轨，`-o` 指定输出文件；具体支持情况参照 [vgmstream 官方文档](https://github.com/vgmstream/vgmstream/blob/master/doc/USAGE.md) 与用户所用版本。程序检查进程退出码、输出文件存在及长度大于 WAV 最小头部，并在失败时报告输出日志。不能因为生成了 WAV 就证明一定是有完整人声的游戏歌曲；试听与容器元数据核验仍有价值。

默认尝试使用 `app/tools/vgmstream-cli.exe`；导入索引时还会检测该索引目录下 `tools/vgmstream/r2117/vgmstream-cli.exe`。没有找到时可通过主窗口“解码器…”选择。当前源码包不含第三方解码器二进制，必须保留其配套 DLL/文件，不要从未知来源单独获取同名 EXE。

### 23.4 播放、暂停和选曲

`Audio.Open(path, volume)` 关闭旧对象，创建新的 `AudioFileReader` 和 `WaveOutEvent` 并设置音量。`Play()` 已处于播放状态时直接返回；自然到达 EOF 且再次播放时重新打开已准备文件。`Pause()` 清除循环准备状态并暂停输出。主窗体的 `prepared` 仅对当前选择缓存已准备好的音频路径；切歌时重置，首次播放其他歌仍可能重新准备和解码。它不是全库永久音频解码缓存，也不支持跨曲无间隙播放。

默认音量滑块 70（转换为 0.7f）；单曲循环默认关闭。切歌时应用当前滑块值和现有循环开关。两者只在当前运行中保持，没有现行 `settings.json` 持久化机制。进度条范围 0–1000 表示相对时间，音量条范围 0–100。

### 23.5 跳转与自然结束是两套逻辑

V0.3.2 的 Seek 会记录原状态、文件路径和音量，创建新的 reader/output，再将新 reader 定位至目标位置。原来在播放且未到结尾时继续播放；原来暂停则保留暂停状态。若手动跳转至末尾，代码把 reader.Position 设为 Length，并不自动开启播放意图，因此不应触发自然循环。

V0.3.3 的循环使用每个输出实例独立的 `Completion` 标志。事件结果为成功结束或发生错误；旧输出释放后的迟到通知只影响旧标志，不会覆盖新输出的完成信息。UI 定时器中的 `TryRepeat` 依次确认：

- `repeatArmed` 仍有效，并存在 reader、output、completion。
- 当前状态确实为 Stopped，且已收到输出停止通知。
- 本次通知没有异常，reader 已到达真实 EOF。
- 用户当前开启单曲循环，存在有效源文件路径。

符合条件后消费本次结束，重新打开已准备的音频并播放。暂停、切歌、关闭及手动跳转会清除或重建相关状态。循环可能有声卡缓冲或重新打开的短间隔，不承诺无缝。当前播放结束边界仍是后续重点回归项；不能仅凭状态判断代码存在就宣称所有 NAudio 设备均正常。

### 23.6 单首 WAV 导出

单首导出取当前选中的 Song，弹出保存窗口，默认文件名由歌曲标题转换为安全文件名。存在已准备音频时复用，否则调用准备流程。`Audio.Export` 使用 `AudioFileReader` 和 `WaveFileWriter.CreateWaveFile16` 写出 16-bit PCM WAV。采样率、声道等取决于输入及解码结果，并非统一声称 44.1 kHz 或 48 kHz。

`ExportSafe` 使用同一目标目录中的唯一 `.tmp` 文件进行写入，完成后 `File.Move(..., overwrite:false)`，以避免在写失败时留下已命名为最终 WAV 的半成品。单首明确拒绝覆盖已有文件和源音频路径。它不尝试修改游戏源文件的标签或内容。

### 23.7 批量 WAV 导出

范围是当前 `filtered` 列表。搜索框为空时通常等于全部可见歌曲；有搜索时只导出筛选结果。用户先确认数量，再选择目标目录。逐个准备并导出，重名时使用 `_2`、`_3` 等后缀选择新文件名，不覆盖已有音乐。单项失败记录到 `SCSP_export_errors_<GUID>.txt`，其他项目继续处理；结束状态显示成功/失败数。窗口关闭的生命周期令牌可取消相关任务，但不能将其描述为已有独立的批量下载进度/暂停/恢复系统。

当存在大量歌曲时，输出空间、临时 WAV 和解码工作目录可能增长。当前实现正常关闭时尝试删除本次音频缓存目录，非正常关闭则可能留下临时文件。应在正式版增加导出前容量估算、单独取消入口与更强的清理策略；这些属于后续规划，并未在 SCSP V0.3.7 实现。

### 23.8 完整歌曲与音轨语义的未解决问题

当前原生索引默认 `Subsong=1`。这是为了保留已验证的音频处理行为，并非已经识别每个 ACB 中最合适的完整演唱流。真实用户试听证明若干歌曲正常播放，未获得全 192 项的音轨枚举、声音内容、时长及导出质量验证。未来若需要演唱版本、伴奏、BGM 分类，必须结合游戏实际名称、Cue 信息或可信元数据，不要根据时长、曲名猜测或把所有其他流统一当作伴奏。

## 24. 歌曲列表布局、滚动及交互

### 24.1 当前列表的绘制原则

V0.3.7 的 SongGrid 不为每首歌创建独立的 Panel / PictureBox / Label；它管理一个自绘 Canvas 和原生 VScrollBar。`Canvas` 启用 UserPaint、AllPaintingInWmPaint、OptimizedDoubleBuffer、ResizeRedraw、Opaque 等样式。在 Paint 事件中清除脏区域，按可见范围绘制卡片背景、已缓存封面、文字及选中边框。这样在正常滚动过程中不需要移动大量子控件，也避免未重绘的旧像素形成残影。

### 24.2 布局参数与公式

`SongGridLayout.cs` 的逻辑像素常量：

| 参数 | 值 |
|---|---:|
| Padding | 8 |
| CellWidth | 172 |
| CellHeight | 193 |
| Margin | 5 |
| TileWidth | 162 |
| TileHeight | 183 |
| ThumbnailSize（SongGrid） | 154 |

列数按 `(width - 2*Padding)/CellWidth` 的整数商计算，至少一列；行数由歌曲数向上取整；总高度为两端 Padding 加行数乘 CellHeight（空列表高度 0）。最大滚动偏移是 `max(0, height - viewport)`。先按窗口宽度判定是否需要滚动条，再在实际可用画布宽度中扣除垂直条重新计算布局。原生条的 `Maximum` 设置为 `MaxOffset + max(1, viewport) - 1`，`LargeChange` 为视口高度（至少 1），因此有效最大 Value 对应 `MaxOffset` 而不是整个内容高度。

`Visible` 按裁剪区和当前偏移找到首末可见行；`Hit` 将鼠标坐标加上滚动偏移、扣除 padding，并检查卡片边界与间距，返回对应索引或 -1。这样鼠标点击在卡片之间的空白处时，不应触发相邻歌曲。`OffsetFor` 用于将键盘选中的歌曲滚入视野。窗口宽度改变导致列数变化时尝试保持顶部对应歌曲的锚点；原先在底部时保持底部位置。DPI 不同、极窄窗口与多屏切换仍需真实 UI 验收。

### 24.3 滚轮算法的实际参数

| 条件 | 处理 |
|---|---|
| 系统滚轮每次滚动 0 行 | 不滚动 |
| 系统滚轮设置为按屏滚动（负值） | 每格目标距离为视口高度 |
| 普通 N 行 | 每格 48×N 像素 |
| 高分辨率滚轮 delta | 使用 delta / 120.0 的连续比例 |
| 默认 3 行示例 | 每格 144px，而非旧版 193px 整排跳跃 |
| 快速反向 | 立即从当前位置建立反方向目标，放弃相反方向未完成的积累 |
| 边界 | Clamp 至 0 和 MaxOffset |

`SmoothScroll.Advance` 根据实际经过毫秒数计算指数趋近：`1 - exp(-clamp(elapsedMs,0,50)/42)`；剩余距离小于等于 0.75 像素时直接收敛至目标。这使动画速度受实际时间驱动，而不是假定每帧一定等间隔。UI Timer 15ms 是刷新目标，不是实际帧率承诺。

### 24.4 垂直滑块为什么不应带平滑动画

用户拖动滚动滑块时，希望画面立即对应鼠标控制的位置。若沿用滚轮的目标追赶动画，滑块会被定时器重新设值或画面滞后。现行 `GridScrollBar.WndProc` 在鼠标按下时取消动画，`Scroll` / `ValueChanged` 走直接定位。程序更新 bar.Value 使用 `syncingBar` 防止回调反复触发；偏移未变时不重绘。点选歌曲时也会取消动画，以免点击时命中位置发生变化。

### 24.5 缩略图后台加载的所有权

后台任务只创建与原图片分离的 Bitmap；UI 线程接管当前库的缓存。每次重新导入先取消旧任务并清理已拥有的图片，之后检查返回批次是否仍对应当前任务，过期结果立即 Dispose。搜索只重新设置显示列表并回到顶部，使用同一完整歌曲库引用复用内存缓存。关闭时取消任务、停止动画定时器并释放图片。

未完成的首次后台预加载可能显示“封面加载中…”之类的占位；缺图或读取失败则用空封面占位。不能为了避免占位在 Paint 路径临时同步读取硬盘，否则会重新引入 V0.3.5 的性能瓶颈。当前缓存没有固定 96 项上限，对超大音乐库要重新评估内存、批次大小与资源释放。

### 24.6 键盘与鼠标行为

| 输入 | 现行行为 |
|---|---|
| 鼠标滚轮 | 平滑纵向浏览 |
| 垂直滚动条滑块 | 直接定位 |
| 单击卡片 | 选择；若原来正在播放且是新歌则自动播放 |
| 双击卡片 | 激活播放 |
| 方向键 | 在网格按行列选曲（焦点在歌曲区） |
| Home / End | 选择首项/末项 |
| PageUp / PageDown | 滚动一个视口，而非恢复分页 |
| Enter | 播放所选歌曲 |
| 搜索 | 按标题、ID、音频路径进行不区分大小写的包含筛选 |

目前键盘选曲调用原选择逻辑，不同于播放中鼠标单击自动播放；选中另一首会关闭旧音频，但不会自动播放新歌。这是当前明确区分的交互，不应误称所有选择方式均自动播放。若后续想改变，必须先定义键盘浏览、已选歌曲与正在播放歌曲的关系。

## 25. 构建、安装、使用及升级手册

### 25.1 普通用户首次使用当前源码版

1. 从可信项目来源获取完整 V0.3.7-dev 源码包，解压至可写目录。可以使用非系统盘；目录位置由用户决定。不要覆盖 V0.3.6 等已验证目录。
2. 准备 Windows x64、.NET 9 SDK 与相应 Desktop Runtime，以及可在命令行调用的 Python 3。当前源码发布需要 SDK；只安装 Runtime 不足以编译。SDK 通常包含相关运行组件，但运行时实际情况以安装环境为准。
3. 准备与本地游戏版本一致的 `official-current-index.json` 和 `song-names.json`，尽量放同目录。准备可信 vgmstream 及配套文件。当前工程研究和适配基线是 Downloader v0.1.6；公开 README 使用说明还链接了 v0.1.7，使用较新发行版时仍须检查格式及版本一致性，不能假定所有新索引兼容。
4. 双击 `Build_and_Start.bat`。首次构建需要联网还原 NuGet 包。无需运行任何历史 pip 安装脚本或创建 `.venv`。
5. 将资源目录指向包含 `D` 的 imasscprism 根，勾选提取封面，导入资源索引。
6. 单击或双击歌曲，根据当前播放状态开始播放；可拖动时间、调节音量或开启单曲循环。切换时保留当前音量和循环开关。
7. 通过“导出 WAV”或“批量导出”保存到用户选定目录；出现错误时保存索引报告并提供版本与错误文本。
8. 后续可直接使用 `Start.bat` 或 `app/SCSPMusicPlayer.exe`，不需要每次重新编译源码。

官方依赖来源：[.NET 9 下载](https://dotnet.microsoft.com/download/dotnet/9.0)、[Python](https://www.python.org/downloads/)、[NuGet](https://www.nuget.org/)、[vgmstream](https://github.com/vgmstream/vgmstream)。这里保留历史目标 .NET 9 以支持可复现构建，未来应评估受支持的 .NET 版本、库兼容性和用户环境后再升级，不在文档整理时静默修改项目目标框架。

### 25.2 Build_and_Start.bat 的实际行为

当前脚本先 `cd /d "%~dp0"`，通过 `where dotnet` 与 `dotnet --list-sdks` 检查 dotnet/SDK 是否存在（不是严格验证一定已安装 9.x SDK）。使用 `setlocal` 设置仅该批处理作用域内的变量：

| 环境变量 | 位置/用途 |
|---|---|
| `NUGET_PACKAGES` | `<项目>/.nuget/packages` |
| `NUGET_HTTP_CACHE_PATH` | `<项目>/.nuget/http-cache` |
| `NUGET_PLUGINS_CACHE_PATH` | `<项目>/.nuget/plugins-cache` |
| `DOTNET_CLI_TELEMETRY_OPTOUT` | 1；对该构建流程设置退出遥测的变量 |

核心命令为：

```bat
dotnet restore "src\SCSPMusicPlayer.csproj" -r win-x64 --configfile "%~dp0NuGet.Config"
dotnet publish "src\SCSPMusicPlayer.csproj" -c Release -r win-x64 --self-contained false --no-restore -o "%~dp0app"
```

还原或发布失败会提示错误、暂停并返回，不继续启动不存在的 EXE。成功检查 `app/SCSPMusicPlayer.exe` 后启动。`NuGet.Config` 清除原有源列表并加入 NuGet.org 源；项目的 PackageReference 声明三项直接库及版本，间接依赖由 NuGet 解析。当前没有声称完整锁定所有间接依赖，也没有证据表明已经完成离线构建打包。

### 25.3 SDK、Runtime、源码版与发行版

| 名称 | 用途 |
|---|---|
| SDK | 编译、还原依赖、构建、发布及运行开发测试 |
| Desktop Runtime | 运行已编译的 Windows Forms / WPF 桌面程序 |
| 当前源码包 | 包含 .cs/.py/项目文件，需要用户本地构建 |
| Framework-dependent 发行物 | 已编译，但目标电脑需对应 .NET 运行时 |
| Self-contained 发行物（未来） | 随软件分发所需 .NET 运行环境，通常不另装 Runtime |
| 完整独立播放器（未来） | 除 .NET 自包含外，还需解决 Python、索引与解码器依赖 |

`--self-contained false` 明确说明当前构建不是 .NET 自包含发布。即使后续改为 true，也不会自动把 Python 解释器和 vgmstream 整合进去。不能将自包含 .NET 等同于所有功能均完全独立运行。GitHub 的 Source code 自动 ZIP 也不是已编译发行版。

### 25.4 各 BAT 的区别与误运行处理

| 文件 | 日常是否使用 | 实际作用 |
|---|---|---|
| `Build_and_Start.bat` | 首次或修改源码后 | restore、publish、启动 |
| `Start.bat` | 日常 | 已有 app EXE 则启动，否则调用构建脚本 |
| `Run_SelfTest.bat` | 普通用户不必运行 | dotnet run 测试工程及 Demo 参数 |
| `Install_Image_Dependencies.bat` | 仅旧 V0.2.x | 历史 Python 图片依赖安装，当前已移除 |
| `Uninstall_Image_Dependencies.bat` | 仅旧 V0.2.4/V0.2.5 | 删除旧项目内虚拟环境及安装临时目录 |

当前 `Run_SelfTest.bat` 执行 `dotnet run --project "tests\LibraryTest.csproj" -- "%~dp0Demo"`。它没有安装 Python 库或修改注册表的命令，也不是游戏资源扫描的正式入口，但可能产生编译输出、测试临时文件及共享 NuGet 缓存。与主构建不同，此 BAT 未显式配置项目内 NuGet 缓存路径。若误运行，通常关闭窗口即可；需要清理时可删除 tests/bin 和 tests/obj，不应为了清理一次自检而盲目删除共享 NuGet 包或卸载 SDK。

`Demo` 包含人工音频及图片，不是游戏资源。删除 Demo 会影响“演示”入口和依赖演示资源的测试；普通音乐播放不需要它，但仍应保留完整源码工程用于开发复现。未来发布版可将演示资源与开发测试分离，Gakumas 已尝试相关精简。

### 25.5 缓存、个人路径及系统盘影响

| 目录/文件 | 当前来源 | 可清理性 |
|---|---|---|
| `.nuget/` | 指定的 NuGet 包及缓存 | 可删除；下次构建重新还原 |
| `src/bin`、`src/obj` | .NET 构建产物 | 可删除；下次构建重新生成 |
| `tests/bin`、`tests/obj` | 运行自检 | 可删除 |
| `app/` | 发布的播放器与其运行文件 | 可删除；需要重新构建 |
| `app/cache/jackets/` | 原生封面 PNG | 可删除；下次导入重新提取 |
| `app/data/<GUID>/` | 导入任务的报告和清单 | 确认不再需要后可删除；注意已保存的诊断证据 |
| `%TEMP%/SCSPMusicPlayer/<GUID>/` | 当前运行音频准备、解码临时文件 | 正常退出尝试清理；异常退出可有残留，关闭程序后核实清理 |
| `.venv/`、`.cover-install-tmp/` | 旧 Python 封面安装方案 | 在对应旧版目录卸载；现行版本不创建 |
| Windows / SDK 共享缓存与运行记录 | 系统与工具链 | 不属于播放器独占目录，不建议随意清理 |

新版本没有主动修改注册表、永久系统环境变量或安装系统服务的命令，不需要管理员权限来运行通常的可写目录构建。指定 NuGet 缓存在软件目录不等于整个进程绝不写 C 盘；音频临时缓存仍使用系统临时目录，Windows 文件对话框也可能记忆近期位置，.NET SDK 及系统可能留下正常运行记录。删除项目目录可以清理该目录内的依赖与缓存，不会卸载已经安装的 Python 或 .NET SDK。后续的“完全便携化”应将音频临时文件、报告、设置及构建缓存的所有权作为明确设计事项，而非承诺绝对零系统痕迹。

### 25.6 升级与回退

建议每个版本解压至新目录，保留自己的源码和依赖配置。升级前保存有价值的本地清单、索引报告与个人导出 WAV。不要把某版 `.venv` 直接复制到另一版；不要把其他游戏的资源索引强行导入 SCSP。若新版本出现故障，以同一资源版本、同一解码器及同一测试歌曲对照回退版：音频问题对照 V0.2.2，封面对照 V0.3.0，滚动对照 V0.3.6，单击切歌则对照 V0.3.7。回退应以保留的完整源码包重新构建，不混合不同版本的 DLL、Python 模块或 EXE。

## 26. 实机验收、测试证据及故障排查

### 26.1 截至本档案的实机状态

| 功能 | 证据 | 结论 |
|---|---|---|
| V0.1.0 C# 启动 | 历史用户安装 SDK 后的启动记录 | 历史启动可用，早期资源未解码 |
| 快速扫描 | V0.2.1 真实 JSON | 5000 文件，301 候选，0 错误、0 封面 |
| 原生音乐与曲名 | V0.2.2 截图、报告及用户反馈 | 192 项识别；若干歌曲实机可播放 |
| 封面规则 | 真实 Catalog、报告、目录清单重新比对 | 192/192 资源定位，尚非全部视觉确认 |
| Python 依赖隔离 | V0.2.4 安装/卸载截图 | 项目目录创建；tpk_ar 安装失败 |
| C# 原版封面 | V0.3.0 截图及用户反馈 | 已验证真实封面显示及音乐播放 |
| 连续列表 | V0.3.1 后截图 | 已实现，后续解决重绘问题 |
| 进度条跳转 | V0.3.1 视频故障记录、V0.3.2 源码修复 | 修复已实现；缺少单独完整实机验收 |
| 单曲循环 | V0.3.3 截图、源码 | 控件和播放存在；自然结束边界待完整验证 |
| 导出操作 | V0.3.3 两张确认窗口截图、V0.3.4 源码 | 功能实现；未获全量导出成功报告 |
| 滚动性能 | V0.3.5 故障视频、V0.3.6 用户正向反馈 | 优化效果明显，已形成回退基线 |
| 单击切歌 | V0.3.7 源码及回归测试 | 已实现；独立 Windows 验收仍待记录 |
| 公开发布 | 用户反馈、GitHub 仓库页面 | V0.3.7-dev 已公开 |
| 自动索引/下载/设置记忆 | Gakumas 已有相关功能 | SCSP 尚未移植 |

### 26.2 本次实际重新执行的测试

本次从原始 ZIP 解压至临时目录，不修改原始压缩包或游戏文件。在 V0.3.7 运行：

```bash
python -m unittest discover -s engine -p 'test*.py' -v
python -m unittest discover -s tests -p 'test*.py' -v
```

| 测试 | 结果 |
|---|---|
| `test_music_index.IndexTests.test_pipeline` | PASS |
| `test_music_index.IndexTests.test_real_jacket_names` | PASS |
| `test_music_index.IndexTests.test_reject_wrong_hash` | PASS |
| `test_smooth_scroll_model.ScrollModelTests.test_10000_random_inputs` | PASS |
| `test_smooth_scroll_model.ScrollModelTests.test_native_bar_ranges` | PASS |
| `test_smooth_scroll_model.ScrollModelTests.test_wheel_modes` | PASS |
| 旧 V0.2.4 `tools/test_cover_environment.py` | 3/3 PASS |
| 旧 V0.2.5 `tools/test_cover_environment.py` | 5/5 PASS |
| 16 个历史源码 ZIP 的 CRC 完整性 | 全部 PASS |
| 相邻版本逐文件 SHA-256 差异检查 | 已完成，见附录 A |
| 真实索引/报告/目录清单交叉匹配 | 192 项全部定位 |

总计重新执行 14 项 Python 测试（现行 6 项、历史安装器 8 项），另有实际数据交叉匹配及 ZIP 审计。滚动测试包含 10,000 个随机数学输入及 150 个布局范围组合，但这些不是 10,000 次真实 Windows UI 交互。由于当前环境无 dotnet 命令，本次没有执行 .NET 自检、WinForms 构建、声卡播放、真实 Unity 封面解码及全量 WAV 导出。不可把这些缺失项目计为通过。

### 26.3 推荐的 Windows 完整验收矩阵

| ID | 操作 | 合格标准 | 当前建议记录 |
|---|---|---|---|
| BUILD-01 | 新目录首次构建 | 成功生成 app EXE，无需 pip | 编译日志、SDK 版本 |
| BUILD-02 | 关闭后 Start.bat 重开 | 不重复编译已有 EXE | 启动行为 |
| IDX-01 | 导入历史 2.20.0 索引 | 正确显示 192 项及官方曲名（前提资源未变化） | 报告 counts |
| IDX-02 | 不提供曲名表 | 退回代码，不伪造标题 | issues |
| IDX-03 | 使用不匹配的名称表 | 明确拒绝名称表，保留合理回退 | issues |
| IDX-04 | 缺少 D 或配套资源 | 提示对应原因，原文件不修改 | 错误与资源路径 |
| IDX-05 | 导入中取消 | 可恢复界面，不显示过期任务结果 | 操作时间及报告 |
| COVER-01 | 首次提取真实封面 | 正确显示真实图像 | 成功数、失败数 |
| COVER-02 | 检查首、中、末曲及随机样本 | 曲名与封面语义对应 | 逐项验收 |
| COVER-03 | 再次导入同一索引 | 复用有效 PNG 缓存 | 耗时及缓存数 |
| COVER-04 | 关闭提取封面 | 音频仍可识别与播放 | 清单数量 |
| PLAY-01 | 播放不同歌曲 | 有声音，进度正常 | 曲名、长度、输出设备 |
| PLAY-02 | 暂停/继续 | 位置合理，音量保留 | 状态与录屏 |
| PLAY-03 | 向前/向后拖动 | 播放状态下跳转后继续 | 音频与进度 |
| PLAY-04 | 暂停状态跳转 | 不自动播放 | 状态 |
| PLAY-05 | 播放自然结束，循环关 | 停止且可以重新播放 | 实际末尾时间 |
| PLAY-06 | 播放自然结束，循环开 | 从头开始，非错误重复 | 连续多轮 |
| PLAY-07 | 手动拖到结尾，循环开 | 不误触发自然循环 | 状态 |
| PLAY-08 | 播放中单击其他封面 | 新歌准备完成后自动播放 | 状态、切歌耗时 |
| PLAY-09 | 单击当前歌曲 | 不重置进度 | 进度 |
| PLAY-10 | 暂停时选择其他歌曲 | 仅选中，不意外播放 | 状态 |
| SCROLL-01 | 默认窗口滚轮 | 平滑、无明显卡顿与残影 | 分辨率/缩放及录屏 |
| SCROLL-02 | 最大化窗口滚轮 | 与 V0.3.6 对比无明显退化 | 分辨率/缩放及录屏 |
| SCROLL-03 | 从首项拖滑块到末项 | 滑块与画面一致，末项可达 | 录屏 |
| SCROLL-04 | 动画中立即拖滑块 | 无追赶旧目标或被拉回 | 录屏 |
| SCROLL-05 | 快速反向、搜索、清空 | 正确响应，无错位 | 录屏 |
| SCROLL-06 | 播放期间连续滚动 | 音频不中断，选曲不误触 | 录屏 |
| SCROLL-07 | 调整尺寸、最大化和还原 | 布局更新、尾部可达 | 录屏 |
| EXPORT-01 | 单首 WAV 导出 | 文件可打开，声音与所选流一致 | WAV 元数据 |
| EXPORT-02 | 导出同名文件 | 不覆盖旧文件 | 目录及校验 |
| EXPORT-03 | 搜索后批量导出 | 数量对应筛选项 | 成功/失败统计 |
| EXPORT-04 | 全库批量导出 | 统计清楚、失败报告可追踪 | 空间、耗时、日志 |
| CLEAN-01 | 正常关闭播放器 | 本次临时音频目录被清理或可定位 | 临时目录检查 |
| REG-01 | 新版本与保留基线对照 | 核心功能及性能不倒退 | 版本及差异 |

建议用合法已有资源测试，在导出目录预留空间，避免把测试结果写入游戏目录。测试矩阵是验收标准，不表示这些条目已通过。

### 26.4 常见故障与处理建议

| 现象 | 优先检查 | 处理与注意事项 |
|---|---|---|
| `dotnet` 找不到或提示 SDK | `dotnet --list-sdks` | 安装/修复正确 SDK；不要只装 Runtime |
| NuGet 还原失败 | 网络、证书、包源、具体错误 | 保留完整日志；不要无依据关闭 TLS 检查或下载未知 DLL |
| Python 找不到 | `python --version` | 确认命令可用；现行不要求 pip 图片库 |
| 提示包含 D 子目录 | 资源目录层级 | 选择 imasscprism 根而不是 D 本身 |
| 不支持索引格式或缺少版本 | JSON schema、游戏类型 | 使用 SCSP 索引；不要选择 Gakumas 索引 |
| 显示内部代码而非曲名 | song-names 位置与版本 | 使用一致名称表，检查报告 issues |
| 资源条目少于历史 192 项 | 当前索引与本地资源 | 不一定是 Bug；检查缺失或大小不匹配 |
| 全部无封面 | 版本是否为 C# 原生封面版、勾选状态 | 确认 V0.3.0+、提取封面、逐项报告 |
| 部分封面失败 | resource_type、同名纹理、长度、缓存 | 提供对应报告；不要随意安装历史 UnityPy |
| `No module named 'PIL'` | 是否误运行 V0.2.x | 使用 V0.3.0+；历史错误并非现行 C# 依赖 |
| `No matching distribution found for tpk_ar` | 历史安装器 | 清理旧项目 `.venv`，改用 C# 原生封面版 |
| 解码器未找到 | vgmstream 位置与配套文件 | 使用可信发行版工具，主界面手动选择 |
| 某首歌是伴奏或片段 | ACB 子音轨身份 | 记录 code、报告和音频流；默认 1 未全量验证 |
| 进度条跳转后停止 | 版本、输入音频、输出状态 | 对照 V0.3.2+ 及具体播放反馈 |
| 自然结束循环异常 | 结束事件、播放意图、EOF | 记录是否暂停/拖到末尾/切歌；避免只凭 Stopped 判断 |
| 滚动卡顿或滑块异常 | 是否 V0.3.6+、首次加载状态、窗口大小 | 对照已验证 V0.3.6，保留录屏及 DPI 信息 |
| 单击其他封面不自动播放 | 是否正在播放、忙碌状态、版本 | V0.3.7 仅播放中自动切歌；等待解码结束后重试 |
| 批量导出数量不对 | 当前搜索结果 | 导出范围是当前筛选列表 |
| 提示已有文件 | 导出路径 | 选择新文件名；现行设计禁止覆盖已有文件 |
| C 盘空间增加 | .NET、TEMP、共享 NuGet 或运行记录 | 区分项目独占与共享目录，不盲目删除系统缓存 |

## 27. GitHub 发布、依赖许可证与隐私

### 27.1 当前公开仓库状态

截至本次核对日期 2026-12-01：[branch2026/SCSP_Music_Player](https://github.com/branch2026/SCSP_Music_Player) 的公开页面显示 V0.3.7-dev 源码目录、根 README 和 GPL-3.0 LICENSE。公开 README 介绍了原版封面、音乐播放、WAV 导出及源码构建要求。README 的角色是面向普通用户的快速说明，本开发档案的角色是长期维护与技术历史；二者应并存，不需要用上千行开发档案替换简洁主页。

推荐将本文件置于 `SCSP_Music_Player_V0.3.7-dev/DEVELOPMENT_HISTORY_zh-CN.md`（与 Gakumas 当前目录风格一致），或者统一放仓库根目录。若放版本子目录，根 README 可添加：

```markdown
完整开发记录：[DEVELOPMENT_HISTORY_zh-CN.md](SCSP_Music_Player_V0.3.7-dev/DEVELOPMENT_HISTORY_zh-CN.md)
```

不要在链接指向根目录时把文件只放到版本子目录。若以后移动至 docs/，应一起修改相对链接。

### 27.2 Code 与 Releases 的区别

Code 页面上传的是解压的源代码、项目声明、测试、说明与许可证；Releases 用于发布明确版本的打包产物。可在公开发布时使用开发版标识 `v0.3.7-dev` 并说明是源码版（若实际创建 Release，则适合标记为 pre-release）。GitHub 自动生成 Source code (zip/tar.gz) 不等于用户能直接运行的已编译软件。本文不代为执行上传、修改仓库或建立 release/tag。

### 27.3 来源与许可证

| 来源 | 当前处理 |
|---|---|
| SCSP-Resource-Downloader V0.1.6 | GPL-3.0；保留上游来源说明及许可证；三个 Python 文件随项目分发 |
| MirishitaMusicPlayer V1.8.1 | 用于设计和 API 研究；上传源码包未见明确根 LICENSE，子模块内容不完整；不宣称整套代码可自由再分发 |
| AssetsTools.NET | 采用 MIT 许可的公共库；版本 3.0.5 |
| AssetsTools.NET.Texture | 采用 MIT 许可的公共库；版本 3.0.2 |
| NAudio | NuGet 版本 2.2.1；保留其对应许可及通知，发布二进制前审查 |
| vgmstream | 当前外部工具不随源码 ZIP 分发；若未来打包须检查其许可证及各配套库条件 |
| Gakumas Music Player | 姊妹项目公开 GPL-3.0 源码；反向复用时保留来源、修改记录及相关第三方许可证 |

实际 `SOURCE_NOTES.md` 记录上游 Downloader 版本、来源提交 `0b14563ddc8d0ba65c0d9b6ee3a97307c83ba3d3` 及引入文件。现行 zip 中 `engine/scsp_download.py`、`resource_taxonomy.py`、`audio_companions.py` 是该上游版本来源的文件。当前 GPL-3.0 许可证适用于本项目相关源码，不使游戏音乐、图片、游戏商标或其他第三方资产自动成为 GPL 内容。正式二进制发布前还需检查完整依赖树、版权通知与相应源码提供义务，不只依据仓库显示的一个许可证徽标。

### 27.4 不应公开上传的内容

- 游戏原始资源目录、私人游戏数据、原始主数据文件、带完整资源内容的私人数据库。
- 从游戏中提取的音乐、原版封面全集、未经授权的第三方游戏素材。
- 含真实个人路径、索引缓存、完整目录树、游戏日志、身份凭据或网络访问令牌的文件。
- `.nuget`、`.venv`、`bin`、`obj`、`app/cache`、本地临时 WAV、实际资源索引报告等不必要的生成文件。
- 不明许可证的第三方 EXE/DLL、私有解码密钥、账户数据等。

建议在公开仓库增加 `.gitignore`，区分真实数据与用于自检的人工 Demo；如 `app/`、`.nuget/`、`.venv/`、`**/bin/`、`**/obj/`、`**/__pycache__/`、项目专用缓存路径及本地生成报告。不要使用过于宽泛的忽略规则误删需要提交的 `data/README.txt` 或开发测试 fixture。本开发档案已用 `%USERPROFILE%` 等通用变量代替个人路径；原始截图/视频仅作为私人证据文件名，不附带资源文件。

### 27.5 非官方项目说明

本项目与游戏官方、Bandai Namco Entertainment 等权利方无隶属关系。软件目的是对用户合法取得的本地游戏资源进行个人浏览及播放等操作；软件代码开源不代表游戏内容授权。使用、导出、下载及再分发应遵守适用许可、服务规则和法律。本项目不以绕过鉴权、访问拒绝、付费限制或服务器限流为开发目标。

## 28. Gakumas Music Player 与反向移植规划

### 28.1 两个项目的关系

Gakumas Music Player 以 SCSP V0.3.7-dev 为技术基线，沿用了成熟的 C# 播放器、封面网格、自绘列表、平滑滚动与单击切歌等架构，然后独立适配学园偶像大师的资源索引与实际音乐格式。根据本次查看的 [Gakumas GitHub 仓库](https://github.com/branch2026/Gakumas_Music_Player) 和其 [开发档案](https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/DEVELOPMENT_HISTORY_zh-CN.md)，当前公开版本为 V0.1.4.2-dev。其开发序列与 SCSP 无关，版本号不必追求一致。

Gakumas 的成功为 SCSP 后续开发提供了成熟功能来源，用户已明确提出，希望把其中很多新功能加到 SCSP Music Player 上。此前讨论将两个项目视为姊妹项目，共同维护通用播放器能力，游戏资源层分别适配。这是规划，不是本次文档交付已实现功能。

### 28.2 可以共享与必须独立的部分

```mermaid
flowchart TB
    SHARED[可共享的播放器层: UI 布局 滚动 设置 播放状态 导出 下载任务框架]
    SHARED --> SCSP[SCSP 专用索引与资源处理]
    SHARED --> GKM[Gakumas 专用索引与资源处理]
    SCSP --> S1[SCSP Catalog / 哈希路径 / Unity 封面 / CRI 音频]
    GKM --> G1[Octo 索引 / 本地缓存 / MP3 / PNG]
```

双方游戏数据格式差异决定了不应该用 Gakumas 的整个 `Audio.cs`、资源引擎或下载脚本直接覆盖 SCSP。可复用的是通用 UI、配置序列化、播放结束策略、下载队列及进度等设计，必须重新适配 SCSP 资源命名、校验字段、有效负载与所需配套资源。

### 28.3 新功能反向移植建议

以下基于 Gakumas 公开 README 和开发档案的功能范围作规划，不把其全部 Windows 验收自动迁移到 SCSP。

| 功能 | SCSP V0.3.7 状态 | 移植方案与优先级 |
|---|---|---|
| 设置记忆 | 尚无 | 优先；记录资源目录、索引、解码器、音量、循环等，建议项目内配置文件 |
| 自然结束状态改进 | 旧循环逻辑 | 优先研究 Gakumas 播放结束策略，保留 SCSP 的原生音频准备 |
| 移除演示按钮 | 仍有 | 可移除正式 UI 入口，开发测试 fixture 保留 |
| 顶部工具栏布局 | 固定高度且可滚动 | 适配窗口宽度，避免重现界面滚动缺陷 |
| 独立资源目录 | 尚无 | 为本地库引入可选外部资源根，不与原游戏写入目录重叠 |
| 定向下载 | 尚无 | 重新审计 SCSP 合法资源获取方式、索引版本与依赖关系 |
| 容量预估/测试下载 | 尚无 | 通用任务框架可复用，实际大小与配对规则由 SCSP 引擎提供 |
| 已有文件验证/跳过 | 本地索引检查名称及大小 | 依据 SCSP 真正支持的校验字段设计，不照搬 Gakumas 内容 MD5 |
| 游戏目录与独立库合并 | 尚无 | 明确优先级、冲突处理、版本一致性及诊断来源 |
| 音乐分类 | 主歌曲候选为主 | 先验证 SCSP 演唱、伴奏、BGM 的真实业务分类 |
| BGM 公共封面 | 尚无 | 新分类稳定后设计公共占位/可合法使用的图片，不冒充原版专属封面 |
| 官方曲名/歌手信息 | 曲名已有，歌手未专门显示 | 利用 SCSP 名称表可信元数据，避免臆测 |
| 纯 C# | 部分完成 | 中长期研究；索引与音频准备渐进迁移 |
| 解压即用 | 仍需源码构建 | 完成稳定性与依赖审计后进行预编译发布 |

SCSP 当前 `file` 由 checksum、size、label_crc 的组合计算得到，不是资源正文的 MD5。Gakumas 的校验字段及命名不能直接替代它。真实历史 SCSP 索引 `sha256_covered_entries=0`，因此将来下载验证应明确“已有文件名/大小验证”和“正文强完整性验证”的差别；不能宣称已有 MD5 校验通过，除非获得可信对应校验字段并真正校验文件内容。

### 28.4 设置记忆与便携性决策

Gakumas 历史记录包含设置持久化，而 SCSP 用户此前多次关心系统盘与注册表。反向移植建议将配置放在程序自己的 `config/settings.json`（具体相对程序根还是 app 根需要后续实现时明确），采用安全的临时文件写入与替换，支持读取失败时回退默认。这个位置是规划建议，不是现行 SCSP 已存在的目录或已征得用户确认的最终路径。

Gakumas 对定向下载窗口的路径留空要求是其明确历史决策；SCSP 现行默认资源路径由 UserProfile 拼接 imasscprism。不能无声地将 Gakumas 的留空策略当作 SCSP 当前决定，移植时应保持现有默认行为或明确记录用户选择。Windows 文件对话框记忆不是播放器设置文件，二者需分别处理。

### 28.5 定向资源库的约束

若用户将来不安装完整游戏，仅下载音乐和封面，技术上需要先验证 SCSP 索引、合法获取资源的入口、可选文件、ACB/AWB 关系、封面依赖与资源版本。独立目录写入必须避免覆盖原游戏缓存；下载失败、用户取消、容量不足、版本更新时应保留可理解的报告，支持验证后跳过已存在文件，并尊重访问权限和服务端限制。本档案不包含私有 CDN 凭据、绕过访问保护的实现或游戏资源内容，也没有替用户执行下载。

### 28.6 移植的前置审计

正式改版前建议取得两个仓库完整源码及对应版本哈希，建立文件级差异、方法级职责、依赖变化及测试证据表；尤其研究 Gakumas 的设置、播放结束、下载窗口和分类实现。此次仅参考公开项目与开发档案进行功能规划，未逐一重新下载和完整审计 Gakumas 所有源码文件，不能把这些建议写成已经完成的反向移植。第一版通用移植应尽可能不涉及 SCSP 音频解码、原版封面提取及 V0.3.6 稳定滚动逻辑。

## 29. 技术复盘、维护路线与验收标准

### 29.1 三个最重要的技术突破

**资源身份突破（V0.2.2-dev）**：从文件头猜测转换为使用 SCSP 真实资源索引，解决了无扩展名哈希文件与可读业务名称之间的对应。用户实机验证曲名与音乐播放，形成后续开发基础。

**原版封面突破（V0.3.0-dev）**：在掌握数字封面规则后，放弃复杂 Python 图片环境，参考成熟 C# 桌面播放器的 AssetsTools.NET 技术路线，实现真实 SCSP 游戏封面显示。由此简化安装前置条件，也为其他 SCSP Unity 资源研究提供经验证的思路，但不等于已经完成通用模型/场景 Viewer。

**交互与性能突破（V0.3.6-dev）**：连续滚动早期暴露重绘问题，先通过虚拟化减少控件，再通过后台缩略图与独立滑块逻辑减少绘制阻塞。用户明确反馈性能改善，证明第二次滚动架构优化有实际价值。V0.3.7 在该基线上增加单击切歌，并未重写核心列表。

### 29.2 失败尝试为什么必须记入开发档案

| 失败或不足 | 产生原因 | 得到的经验 |
|---|---|---|
| 最初过度设计多音轨播放器 | 参考对象的功能超出当前实际需求 | 先明确最小可用功能，不按参考软件全部功能复制 |
| 默认扫描整个游戏目录 | 未掌握资源索引与规模 | 签名识别只适合诊断，业务识别应使用可信元数据 |
| 尝试普通 SQLite 读取 M | 数据格式不明 | 不把高熵或块对齐当作具体加密算法的证明 |
| 首版封面匹配失败 | 编号补零规则不正确，另有依赖缺失 | 真实数据统计优先于命名猜测 |
| 反复修改 Python 安装器 | 图片技术路线与桌面产品交付不够匹配 | 应尽早审查成熟项目完整技术架构 |
| tpk_ar 无 Wheel | 安装策略过严且未实机验证依赖集 | 隔离和兼容性必须分开验收 |
| 取消分页后的重绘异常 | 延续大量独立控件而缺乏性能适配 | 功能改变时考虑数据规模和绘制成本 |
| 虚拟化后仍卡顿 | 在 Paint 中读取图片，缓存与滚轮行为不合适 | 双缓冲并不能解决所有 UI 线程阻塞 |
| 单纯依据 Stopped 做循环的风险 | 自然结束与手动停止可能同状态 | 显式记录意图、完成通知、EOF 和错误 |

这些记录用于避免未来两款播放器重复同样的弯路，而不是隐藏曾经出现的失败或将所有问题归因于用户环境。

### 29.3 未来版本路线（截至本次讨论的建议，不是发布承诺）

| 计划版本 | 目标 | 必须保留的基线功能 | 完成判定 |
|---|---|---|---|
| V0.3.8-dev | 通用功能移植、稳定性及设置 | V0.3.6 滚动、V0.3.7 单击切歌 | 配置保存恢复、自然结束/循环回归、UI 不退化 |
| V0.4.0-dev | SCSP 定向资源下载 | 本地播放与封面 | 合法访问前提下验证下载计划、容量、文件校验及取消 |
| V0.4.1-dev | 独立资源库与合并读取 | 原游戏目录只读 | 独立目录、冲突规则、无需完整游戏的实际验收 |
| V0.4.2-dev | 演唱/伴奏/BGM 分类 | 已有主歌曲与原版封面 | 可信真实资源分类，明确 BGM 封面策略 |
| V0.5.0-dev | 自动索引及更新 | 版本匹配、报告可追踪 | 可验证获取新索引，不依赖手动猜测资源名 |
| V0.6.0-dev | 底层 C# 架构迁移 | 与已验证 Python 引擎输出一致 | 同一索引和测试资源回归；逐步移除 Python |
| V0.9.0-dev | 预编译便携发行 | 播放、封面、下载、设置 | 依赖、许可证、干净 Windows 环境、系统盘写入范围验证 |
| V1.0.0 | 正式稳定版 | 所有已验收核心功能 | 多环境回归及公开发行说明 |

这份路线综合历史讨论及 Gakumas 新功能后的最新规划建议。早期曾计划 V0.4.0 优先迁移纯 C#，后来提出优先引入 Gakumas 的成熟通用功能；此处保留决定演变，而不把早期规划误认为已开发完成。实际版本编号与优先级仍应由后续任务确认。

### 29.4 建议的模块保护策略

| 保护对象 | 当前回退点 | 回归要求 |
|---|---|---|
| 原生资源名称与本地定位 | V0.2.2 / V0.3.7 | 真实索引 192 项匹配；错误哈希、缺少资源拒绝 |
| 原版封面 | V0.3.0 / V0.3.7 | C# 路径保持；真实封面、缓存与异常分支 |
| 音频播放 | V0.2.2 / V0.3.7 | 不重写未经必要性证明的原生准备，播放与导出复测 |
| 跳转及循环 | V0.3.2 / V0.3.3 | 播放、暂停、EOF、错误、切歌区分 |
| 自绘滚动 | V0.3.6 | 默认/最大化、反向、拖动、缩放、可见性与内存 |
| 单击切歌 | V0.3.7 | 原来正在播放时自动切换；同歌不重播 |
| 本地数据安全 | 全版本原则 | 不修改游戏源、拒绝覆盖导出文件、可理解的错误 |

在新增功能时先保存直接基线，计算修改前后核心文件 SHA-256，区分有意改动与意外变化；新增自动化测试后仍进行 Windows 实机验收。若一个版本只修改界面文案，不应连带替换音频引擎或更新多个依赖。若必须修改核心模块，先说明原因、列出与旧版预期等价的行为，保留对照测试。

### 29.5 当前已知限制清单

- 仍依赖 Python 执行 SCSP 索引和音频准备，尚未达到纯 C#。
- 需要用户提供版本合适的 Downloader 索引/名称表以及兼容的外部解码器，尚未内置自动获取和更新。
- 当前 framework-dependent 源码版需要用户本地 .NET SDK 构建，不是可直接运行的自包含发行包。
- 历史 192 项并非所有版本固定数量，也没有全部子音轨、封面视觉及 WAV 输出的完整验收记录。
- 缺少覆盖所有特殊 Unity 资源类型和复杂图集的封面后备方案。
- 循环、跳转、单击切歌的状态逻辑已经实现，但边界情况需要补足真实 Windows 回归。
- 音频临时文件仍可能写系统 TEMP，重复导入可能积累项目内数据目录；没有永久音量/索引设置记忆。
- 不支持 Gakumas 的定向资源下载、独立资源合并及分类功能，计划后续适配而非直接复制。
- 未建立稳定的持续集成、Windows 自动 GUI/声卡测试及完整依赖锁定流程。

### 29.6 总结

SCSP Music Player 的核心方向已经从“探索能否识别游戏音乐”转为“完善可长期维护的独立音乐播放器”。真实歌曲定位、官方曲名、原版封面、音频播放和平滑滚动均已取得明确阶段性成果；对真实音轨、导出及依赖独立性的严谨验收仍是必要工作。Gakumas Music Player 的衍生开发证明 SCSP 的播放器架构具有跨项目复用价值，未来应共享稳定通用模块，同时尊重两个游戏的资源层差异。

---
## 附录 A：历史源码包审计与 SHA-256

### A.1 审计方法

本次实际打开 16 个保留的 SCSP 历史 ZIP，使用 Python `zipfile` 校验压缩包内全部文件的 CRC，随后计算原始 ZIP 字节的 SHA-256 以及每个文件内容的 SHA-256。逐文件对比时去掉各版本 ZIP 的顶层目录名；早期 ZIP 中存在一个中文 README 文件名的编码显示异常，明确将它与 `README_简体中文.md` 视为同一逻辑文档，再比较文件内容。除此之外不对换行、代码、文档内容或二进制数据进行归一化。目录条目不计为文件。

SHA-256 是本次实际取得的历史包的校验值，不是上游游戏资源校验值，也不是当前 GitHub commit SHA。重新压缩即使内部内容完全相同，也可能改变 ZIP 自身的 SHA-256。CRC 通过表示压缩包可完整读取，不代表程序已通过全部功能、安全性、许可证或 Windows 运行测试。

### A.2 历史源码包清单

| 原始文件名 | 文件数 | ZIP 字节数 | CRC |
|---|---:|---:|---|
| `SCSP_Music_Player_V0.1.0-dev.zip` | 5 | 8,749 | PASS |
| `SCSP_Music_Player_V0.1.0-dev_CSharp.zip` | 18 | 37,119 | PASS |
| `SCSP_Music_Player_V0.2.0-dev.zip` | 23 | 195,364 | PASS |
| `SCSP_Music_Player_V0.2.1-dev.zip` | 23 | 194,866 | PASS |
| `SCSP_Music_Player_V0.2.2-dev.zip` | 32 | 227,609 | PASS |
| `SCSP_Music_Player_V0.2.3-dev.zip` | 34 | 231,024 | PASS |
| `SCSP_Music_Player_V0.2.4-dev.zip` | 37 | 235,742 | PASS |
| `SCSP_Music_Player_V0.2.5-dev.zip` | 37 | 236,868 | PASS |
| `SCSP_Music_Player_V0.3.0-dev.zip` | 32 | 231,476 | PASS |
| `SCSP_Music_Player_V0.3.1-dev.zip` | 32 | 231,431 | PASS |
| `SCSP_Music_Player_V0.3.2-dev.zip` | 32 | 232,324 | PASS |
| `SCSP_Music_Player_V0.3.3-dev.zip` | 32 | 233,236 | PASS |
| `SCSP_Music_Player_V0.3.4-dev.zip` | 32 | 233,111 | PASS |
| `SCSP_Music_Player_V0.3.5-dev.zip` | 34 | 238,601 | PASS |
| `SCSP_Music_Player_V0.3.6-dev.zip` | 36 | 243,321 | PASS |
| `SCSP_Music_Player_V0.3.7-dev.zip` | 36 | 243,340 | PASS |

### A.3 原始 ZIP SHA-256

以下可作为归档副本校验记录：

```text
981feb3c36389d4a2e44c1b140f12f404bdb897baf82af3f923b11ce2d2c8203  SCSP_Music_Player_V0.1.0-dev.zip
9080eff9c0b7b3d9ff0986a55686c977419649dee9597a5538872b8061d19676  SCSP_Music_Player_V0.1.0-dev_CSharp.zip
ec733e3d2b044f34b563e67fe5ba3a3480f3dba9dbac5dcc44600486f3fc0989  SCSP_Music_Player_V0.2.0-dev.zip
f538aecc73f695c31e01d896a7ae8487a74a7045ded1e264ecaeeb278c417bd9  SCSP_Music_Player_V0.2.1-dev.zip
f6bb72f887ceb19e545b8957591e93f849ce0e6b83634d39528112e64808c2cf  SCSP_Music_Player_V0.2.2-dev.zip
6ecce203d04fe0b5f0f0716fceb43f3f37885be01624ac5c429f8e3bf22a6d97  SCSP_Music_Player_V0.2.3-dev.zip
24a5b174cc1879f12cef2492e0be7598fe1768a2814e16d20471d470658c39d4  SCSP_Music_Player_V0.2.4-dev.zip
05fef74d19dd75de6420baba03e353e4611b38b6a962bdf673d8fd9b0cd70e05  SCSP_Music_Player_V0.2.5-dev.zip
84c63733bb2d26d7184cab9d5fd8378b00f9134df0599124652709f8346e41da  SCSP_Music_Player_V0.3.0-dev.zip
cc024dffeb4dac8742e7ecf316cb2d27ad0e948e2cbd2cb2a942f61603ed02da  SCSP_Music_Player_V0.3.1-dev.zip
9059c0e4e144158813628754018dcbf32693eb3d43e0d253a1ecf6373198633a  SCSP_Music_Player_V0.3.2-dev.zip
fcfd11b1d20134083de391285c17a397443c2dbfef055230c1b5ff1afa4dcd79  SCSP_Music_Player_V0.3.3-dev.zip
e019e4a13cd9beed4c32e5ca757b951b47419a27db500575ca837033f78d40b7  SCSP_Music_Player_V0.3.4-dev.zip
a43f040714453e8751b1fca891f04ca0ee8d496cb0ed3dc88253ed52ead6cc79  SCSP_Music_Player_V0.3.5-dev.zip
44fea980b29b860b0be82a0b6f05e19c6d96d82416c9b664b2f48a60d0d017b2  SCSP_Music_Player_V0.3.6-dev.zip
3c974a10da3bdcaef72f5ef0b4cd16f2080196179d0261c1bf8b7b5440bac85d  SCSP_Music_Player_V0.3.7-dev.zip
```

Windows PowerShell 核对方法（使用实际包名）：

```powershell
Get-FileHash -Algorithm SHA256 .\SCSP_Music_Player_V0.3.7-dev.zip
```

### A.4 相邻版本内容差异统计

“相同”指同一相对文件名且内容 SHA-256 相同；“修改”指同一路径内容不同。“新增/删除”按相对文件名计算，不推测重命名。

| 基线 → 新版 | 旧文件数 | 新文件数 | 相同 | 修改 | 新增 | 删除 |
|---|---:|---:|---:|---:|---:|---:|
| V0.1.0-dev → V0.1.0-dev_CSharp | 5 | 18 | 0 | 0 | 18 | 5 |
| V0.1.0-dev_CSharp → V0.2.0-dev | 18 | 23 | 1 | 9 | 13 | 8 |
| V0.2.0-dev → V0.2.1-dev | 23 | 23 | 16 | 7 | 0 | 0 |
| V0.2.1-dev → V0.2.2-dev | 23 | 32 | 16 | 7 | 9 | 0 |
| V0.2.2-dev → V0.2.3-dev | 32 | 34 | 23 | 9 | 2 | 0 |
| V0.2.3-dev → V0.2.4-dev | 34 | 37 | 28 | 6 | 3 | 0 |
| V0.2.4-dev → V0.2.5-dev | 37 | 37 | 27 | 10 | 0 | 0 |
| V0.2.5-dev → V0.3.0-dev | 37 | 32 | 21 | 9 | 2 | 7 |
| V0.3.0-dev → V0.3.1-dev | 32 | 32 | 27 | 5 | 0 | 0 |
| V0.3.1-dev → V0.3.2-dev | 32 | 32 | 26 | 6 | 0 | 0 |
| V0.3.2-dev → V0.3.3-dev | 32 | 32 | 26 | 6 | 0 | 0 |
| V0.3.3-dev → V0.3.4-dev | 32 | 32 | 27 | 5 | 0 | 0 |
| V0.3.4-dev → V0.3.5-dev | 32 | 34 | 25 | 7 | 2 | 0 |
| V0.3.5-dev → V0.3.6-dev | 34 | 36 | 26 | 8 | 2 | 0 |
| V0.3.6-dev → V0.3.7-dev | 36 | 36 | 30 | 6 | 0 | 0 |

### A.5 逐版本变更文件详细清单

以下是实际文件差异，不是根据版本名称猜测。项目文件版本号、README、VALIDATION 等文档变化也计入修改。未列出的同路径文件保持字节一致。详细功能原因见正文相应版本。

#### V0.1.0-dev → V0.1.0-dev_CSharp

相同 0，修改 0，新增 18，删除 5。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | `Build_and_Start.bat` |
| 新增 | `Demo/backing.wav` |
| 新增 | `Demo/demo.json` |
| 新增 | `Demo/singer_a.wav` |
| 新增 | `Demo/singer_b.wav` |
| 新增 | `README_简体中文.md` |
| 新增 | `Run_SelfTest.bat` |
| 新增 | `SOURCE_AUDIT.md` |
| 新增 | `Start.bat` |
| 新增 | `VALIDATION.md` |
| 新增 | `src/AudioEngine.cs` |
| 新增 | `src/MainForm.cs` |
| 新增 | `src/Models.cs` |
| 新增 | `src/Program.cs` |
| 新增 | `src/ResourceScan.cs` |
| 新增 | `src/SCSPMusicPlayer.csproj` |
| 新增 | `tests/Program.cs` |
| 新增 | `tests/SelfTest.csproj` |
| 修改 | 无 |
| 删除 | `README.txt` |
| 删除 | `Start_SCSP_Music_Player.bat` |
| 删除 | `app.py` |
| 删除 | `core.py` |
| 删除 | `test_core.py` |

#### V0.1.0-dev_CSharp → V0.2.0-dev

相同 1，修改 9，新增 13，删除 8。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | `Demo/jacket_demo_01.png` |
| 新增 | `Demo/jacket_demo_02.png` |
| 新增 | `Demo/jacket_demo_03.png` |
| 新增 | `Demo/music_demo_01.wav` |
| 新增 | `Demo/music_demo_02.wav` |
| 新增 | `Demo/music_demo_03.wav` |
| 新增 | `Demo/scsp_music_manifest.json` |
| 新增 | `SOURCE_NOTES.md` |
| 新增 | `src/Audio.cs` |
| 新增 | `src/Library.cs` |
| 新增 | `tests/LibraryTest.csproj` |
| 新增 | `tools/extract_jackets.py` |
| 新增 | `tools/inspect_sqlite.py` |
| 修改 | `Build_and_Start.bat` |
| 修改 | `README_简体中文.md` |
| 修改 | `Run_SelfTest.bat` |
| 修改 | `Start.bat` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/ResourceScan.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 修改 | `tests/Program.cs` |
| 删除 | `Demo/backing.wav` |
| 删除 | `Demo/demo.json` |
| 删除 | `Demo/singer_a.wav` |
| 删除 | `Demo/singer_b.wav` |
| 删除 | `SOURCE_AUDIT.md` |
| 删除 | `src/AudioEngine.cs` |
| 删除 | `src/Models.cs` |
| 删除 | `tests/SelfTest.csproj` |

#### V0.2.0-dev → V0.2.1-dev

相同 16，修改 7，新增 0，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | 无 |
| 修改 | `README_简体中文.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/Library.cs` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/ResourceScan.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 修改 | `tests/Program.cs` |
| 删除 | 无 |

#### V0.2.1-dev → V0.2.2-dev

相同 16，修改 7，新增 9，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | `Install_Image_Dependencies.bat` |
| 新增 | `LICENSE` |
| 新增 | `data/README.txt` |
| 新增 | `engine/audio_companions.py` |
| 新增 | `engine/music_index.py` |
| 新增 | `engine/resource_taxonomy.py` |
| 新增 | `engine/scsp_download.py` |
| 新增 | `engine/test_music_index.py` |
| 新增 | `src/IndexEngine.cs` |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/Audio.cs` |
| 修改 | `src/Library.cs` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 删除 | 无 |

#### V0.2.2-dev → V0.2.3-dev

相同 23，修改 9，新增 2，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | `engine/check_cover_env.py` |
| 新增 | `requirements-cover.txt` |
| 修改 | `Install_Image_Dependencies.bat` |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `engine/music_index.py` |
| 修改 | `engine/test_music_index.py` |
| 修改 | `src/IndexEngine.cs` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 删除 | 无 |

#### V0.2.3-dev → V0.2.4-dev

相同 28，修改 6，新增 3，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | `Uninstall_Image_Dependencies.bat` |
| 新增 | `tools/cover_environment.py` |
| 新增 | `tools/test_cover_environment.py` |
| 修改 | `Install_Image_Dependencies.bat` |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 删除 | 无 |

#### V0.2.4-dev → V0.2.5-dev

相同 27，修改 10，新增 0，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | 无 |
| 修改 | `Install_Image_Dependencies.bat` |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `engine/check_cover_env.py` |
| 修改 | `requirements-cover.txt` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 修改 | `tools/cover_environment.py` |
| 修改 | `tools/test_cover_environment.py` |
| 删除 | 无 |

#### V0.2.5-dev → V0.3.0-dev

相同 21，修改 9，新增 2，删除 7。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | `NuGet.Config` |
| 新增 | `src/NativeCovers.cs` |
| 修改 | `Build_and_Start.bat` |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `engine/music_index.py` |
| 修改 | `engine/test_music_index.py` |
| 修改 | `src/IndexEngine.cs` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 删除 | `Install_Image_Dependencies.bat` |
| 删除 | `Uninstall_Image_Dependencies.bat` |
| 删除 | `engine/check_cover_env.py` |
| 删除 | `requirements-cover.txt` |
| 删除 | `tools/cover_environment.py` |
| 删除 | `tools/extract_jackets.py` |
| 删除 | `tools/test_cover_environment.py` |

#### V0.3.0-dev → V0.3.1-dev

相同 27，修改 5，新增 0，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | 无 |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 删除 | 无 |

#### V0.3.1-dev → V0.3.2-dev

相同 26，修改 6，新增 0，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | 无 |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/Audio.cs` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 删除 | 无 |

#### V0.3.2-dev → V0.3.3-dev

相同 26，修改 6，新增 0，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | 无 |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/Audio.cs` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 删除 | 无 |

#### V0.3.3-dev → V0.3.4-dev

相同 27，修改 5，新增 0，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | 无 |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 删除 | 无 |

#### V0.3.4-dev → V0.3.5-dev

相同 25，修改 7，新增 2，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | `src/SongGrid.cs` |
| 新增 | `src/SongGridLayout.cs` |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 修改 | `tests/LibraryTest.csproj` |
| 修改 | `tests/Program.cs` |
| 删除 | 无 |

#### V0.3.5-dev → V0.3.6-dev

相同 26，修改 8，新增 2，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | `src/SmoothScroll.cs` |
| 新增 | `tests/test_smooth_scroll_model.py` |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 修改 | `src/SongGrid.cs` |
| 修改 | `tests/LibraryTest.csproj` |
| 修改 | `tests/Program.cs` |
| 删除 | 无 |

#### V0.3.6-dev → V0.3.7-dev

相同 30，修改 6，新增 0，删除 0。

| 类别 | 相对文件路径 |
|---|---|
| 新增 | 无 |
| 修改 | `README_简体中文.md` |
| 修改 | `SOURCE_NOTES.md` |
| 修改 | `VALIDATION.md` |
| 修改 | `src/MainForm.cs` |
| 修改 | `src/SCSPMusicPlayer.csproj` |
| 修改 | `src/SongGrid.cs` |
| 删除 | 无 |

### A.6 核心模块的实际内容校验

以下是 V0.3.7 原包核心文件 SHA-256。未来只做 UI 功能调整时可用作回归对照。

| 路径 | SHA-256 |
|---|---|
| `src/Audio.cs` | `4f09beca857cd84197b1a98bf9d3fb118e61e71e58cbbbbc7a8c83ebb4d280d4` |
| `src/NativeCovers.cs` | `6c5511729993b297c631fcbcc19063132d9ad85f8dbac77c6735223cee25acc7` |
| `src/SongGrid.cs` | `d3289861280da2ed4be692329c939304db916950d99e074543c6601af3aa02ea` |
| `src/SmoothScroll.cs` | `456be6282bfdccddda59dcd873c284c694619c42fa4a59bb4113f4ff4879ca03` |
| `src/SongGridLayout.cs` | `8041443f30332997b596872cb2df92330dccb442b47f65d8d6b6286eba4140ed` |
| `src/IndexEngine.cs` | `a6ed6e30bc98ae4f441c2f9c2295a77a8960ed1ddec5c9a3e84c80291cd63993` |
| `src/Library.cs` | `300336a19a82bee6605a2b5355927ed72e1c1fbd2780e765297ebdbccfe6dfa4` |
| `src/ResourceScan.cs` | `5ece5e612138fa1e0376affd296fd2bb66eece5ba86137da97cf105f0819270f` |
| `src/MainForm.cs` | `da9b47a40346844ad4753418f93ae898801f278e02a5765644c25665952743af` |
| `engine/music_index.py` | `6e9452e633b0718ad615b4b63a6cdab6ce169a735b0881779539ccf634d3d0cd` |
| `engine/scsp_download.py` | `1c52dafcee3c53b1e1076adfe40f10147f370cca8b09c66ac7ba859677fe9c43` |
| `engine/resource_taxonomy.py` | `ed7aaef2c2a1789bc153c27cdcc651871c4a0fb19248094e70eef4828fa433a1` |
| `engine/audio_companions.py` | `ac84ea5ecc58fca0815ebeb4bf01aac97344a4f6210f189cdb21450eff27b046` |
| `Build_and_Start.bat` | `ecd4dd54dd93c4a3b80d9a60b60e293f969ad2d873ac5818985833bf3ac5e383` |
| `NuGet.Config` | `fd6836e883aa6bf334e587a02ff7239f68713f4baac6d749f743a2b489b1769c` |
| `src/SCSPMusicPlayer.csproj` | `c7f1176c455a49f5740aceecd99ec2eafb662e2ac978e8d48c2552747af81948` |

### A.7 上游引入源码核验

本次直接比较用户上传的 Downloader V0.1.6 ZIP 中 `source/` 的原始文件与现行 SCSP ZIP 中 `engine/` 文件：

| 文件 | 内容是否逐字节相同 |
|---|---|
| `scsp_download.py` | 是 |
| `resource_taxonomy.py` | 是 |
| `audio_companions.py` | 是 |

这项检查支持当前来源说明：三个上游核心 Python 文件保持原版本内容。`music_index.py` 是本项目适配器，不应将其所有新增逻辑归于上游作者。上游 `build_song_names.py` 等其他参考模块未作为现行运行模块随播放器引入。

---

## 附录 B：原始输入与证据索引

### B.1 原始资源及参考包

本次实际可以访问并读取下列历史文件。表中哈希仅用于本地档案对照，不建议将实际游戏数据库、私人报告或整套索引作为公开仓库附件。

| 文件 | 字节数 | SHA-256 |
|---|---:|---|
| `SCSP-Resource-Downloader-0.1.6.zip` | 580,280 | `95ce57998ee2f8684a3677ecfe5d1129ddd67c6532ff291d1b3e37d521e32bfa` |
| `MirishitaMusicPlayer-1.8.1.zip` | 12,960,563 | `f39c74c3cac47849c82369df6da0a6cc87ee50693f7f5db12b5ee5c13220d4b7` |
| `MirishitaMusicPlayer-v1.8.1-win-x64.zip` | 12,580,970 | `6e890c7566366cbc8a2f83d6ce1db2780ffef636b86b78ff41cfcbccf276dabf` |
| `UmamusumeExplorer-1.3.7-Hotfix.zip` | 1,173,518 | `7b3b92be2c95ca65c33cdd8acd8d00bcefbf1265fc27a4442b5585a65fa1d015` |
| `UmamusumeExplorer-v1.3.7-Hotfix-win-x64.zip` | 2,800,560 | `d7925f64a82358e6d16e95620b21d9ed3683dceb0c07f94a9c6df077b5178cd7` |
| `imasscprism.html` | 8,084,894 | `44a6e4d30241733993b25cefb01c5547f5b6afb2fc8cfc53deff7c5020ef5583` |
| `M.zip` | 65,503,817 | `da9efaa8c9c0fcbad8905e7210a1a4b219022803a411e5362f5414e321e1e229` |
| `SCSP_scan_v021.json` | 180,129 | `6d778ca426c6201ecd2a4126a13ec61408459218ecd37989410047086e0b8dd0` |
| `SCSP_index_report_v022(1).json` | 54,898 | `d4d2cec0b81456b9bc5f7b30286bc8ed6d5cf16820599d5816df36d5af0dc7c4` |
| `official-current-index.json` | 131,096,887 | `24b2be3c05898ccf5735298d1ce9ac086df943a2167bf4eaa8f7d4dea0c079fd` |

### B.2 历史截图证据（不含实际图片）

| 文件名 | 对应版本/问题 | 能支持的结论 |
|---|---|---|
| `image(20261127-194059).png` | V0.2.2 音乐播放 | 192 项、曲名、Going my way 播放进度、尚无封面 |
| `image(20261127-201358).png` | V0.2.4 卸载 | 项目内 .venv 与临时目录不存在，脚本提示无目标 |
| `image(20261127-201529).png` | V0.2.4 安装 | 项目内出现 .venv，tpk_ar 未找到符合条件的分发包 |
| `image(20261127-203913).png` | V0.3.0 原版封面 | 曲名、可见封面及 VOY@GER 播放状态 |
| `c6cc92ada7a54432f0d8d80e33f67889.png` | V0.3.1 播放区 | 停止按钮仍存在；连续滚动及音乐播放界面 |
| `image(20261128-003446).png` | V0.3.3 | 循环开关、候选文字、子音轨、Black Reverie 播放 |
| `image(20261128-003544).png` | V0.3.3 单首导出 | 原有子音轨导出确认提示 |
| `image(20261128-003550).png` | V0.3.3 批量导出 | 原有 192 项批量导出确认提示 |

截图只显示特定时刻和可见区域。显示“播放”与进度不能独立证明每条音轨的声音质量，单首和批量导出确认窗口也不能证明最终文件成功写出。需结合用户反馈与测试报告解释。

### B.3 录屏证据

以下视频元数据已用 ffprobe 从历史文件重新读取，时长四舍五入保留两位小数；120 FPS 是录制标称帧率，不是软件实测渲染帧率。

| 文件 | 时长 | 画面大小 | 研究用途 |
|---|---:|---|---|
| `11月28日.mp4` | 19.14 秒 | 2560×1440 | 进度条跳转停止播放问题 |
| `Desktop 2026.11.28 - 09.10.16.71.mp4` | 24.40 秒 | 2560×1440 | 连续滚动列表重绘异常 |
| `Desktop 2026.11.28 - 09.40.30.72.mp4` | 59.45 秒 | 2560×1440 | V0.3.5 默认/最大化窗口滚动性能问题 |
| `Desktop 2026.11.28 - 10.06.43.74.mp4` | 33.00 秒 | 2560×1440 | V0.3.6 优化后的用户反馈 |

本次重新读取视频元数据，未重新进行全部逐帧视觉或音频分析。现象描述来自历史实机反馈及当时的视频研究记录；没有用录屏帧率代替软件绘制基准测试。历史文件 `scroll_review.jpg` 为 V0.3.5 视频抽帧研究图，未作为公开文档附件。

### B.4 公开参考与技术资料

| 资料 | 链接 | 本档案使用范围 |
|---|---|---|
| SCSP Music Player | https://github.com/branch2026/SCSP_Music_Player | 公开版本、README、许可证 |
| Gakumas Music Player | https://github.com/branch2026/Gakumas_Music_Player | 姊妹项目、功能移植规划 |
| Gakumas 开发全记录 | https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/DEVELOPMENT_HISTORY_zh-CN.md | 档案结构与历史关联 |
| MirishitaMusicPlayer V1.8.1 | https://github.com/MarshmallowAndroid/MirishitaMusicPlayer/releases/tag/v1.8.1 | 播放器及封面 API 参考 |
| UmaMusumeExplorer | https://github.com/MarshmallowAndroid/UmaMusumeExplorer | 最早的参考项目 |
| SCSP-Resource-Downloader V0.1.6 | https://github.com/patchouliwxy/SCSP-Resource-Downloader/tree/v0.1.6 | 实际上游源码及许可 |
| AssetsTools.NET | https://github.com/nesrak1/AssetsTools.NET | Unity 资源解析 API |
| Texture2D 解码文档 | https://github.com/nesrak1/AssetsTools.NET/wiki/Decoding-Texture2Ds | 原生封面设计参考 |
| AssetsTools.NET 3.0.5 | https://www.nuget.org/packages/AssetsTools.NET/3.0.5 | 历史依赖版本 |
| AssetsTools.NET.Texture 3.0.2 | https://www.nuget.org/packages/AssetsTools.NET.Texture/3.0.2 | 历史依赖版本 |
| NAudio 2.2.1 | https://www.nuget.org/packages/NAudio/2.2.1 | 播放依赖 |
| vgmstream | https://github.com/vgmstream/vgmstream | 外部解码器 |
| tpk_ar 0.2.4 | https://pypi.org/project/tpk-ar/0.2.4/#files | 历史依赖安装失败背景 |

公开仓库主页和 Gakumas 开发档案在本次整理时已重新读取。其余技术链接也来自历史源码注释、依赖声明、README 或实际参考包；不表示本次重新核实了每个第三方库的最新版本。现行工程不应自动升级为本表之外的依赖版本而不做回归测试。

---

## 附录 C：测试记录与后续提交模板

### C.1 当前版本维护快照

```yaml
project: SCSP Music Player
current_public_version: V0.3.7-dev
archive_date: 2026-12-01
platform: DMM Windows
framework: net9.0-windows
ui: Windows Forms
index_engine: Python
cover_engine: AssetsTools.NET 3.0.5 / AssetsTools.NET.Texture 3.0.2
playback: NAudio 2.2.1
external_decoder: vgmstream
historical_game_version: 2.20.0
historical_catalog_entries: 194507
historical_main_song_candidates: 192
historical_unique_jacket_matches: 192
license: GPL-3.0
rollback_music: V0.2.2-dev
rollback_native_cover: V0.3.0-dev
rollback_smooth_scroll: V0.3.6-dev
next_stage: Gakumas shared features audit and migration planning
```

### C.2 后续每个版本的开发记录模板

以下是建议直接附加于本档案的模板。建议不要覆盖历史章节，而是继续增加新版本记录：

```markdown
## 新版本：Vx.x.x-dev · 版本名称

### 用户需求与变更范围
- 用户实际提出的功能、问题或操作体验：
- 本次明确不修改的模块：
- 直接基线版本与原始包 SHA-256：

### 实际源码变化
| 文件 | 新增 / 修改 / 删除 | 原因与行为 |
|---|---|---|

### 技术方案与边界
- 已确认的真实输入、格式和版本：
- 采用的实现及参考来源：
- 保留的原有行为：
- 明确未实现的功能：

### 验证记录
| 测试 | 输入与环境 | 结果 | 证据 |
|---|---|---|---|

### 用户实机反馈
- 使用版本与测试环境：
- 反馈原文或忠实摘要：
- 对应截图、报告、视频：
- 可以确认的事实：
- 尚不能确认的事项：

### 发布与回退
- 交付包文件名、大小、SHA-256：
- Git commit/tag（仅实际建立后记录）：
- 依赖与许可证变化：
- 回退版本及保留理由：
```

### C.3 用户 Bug 报告模板

```markdown
- 播放器版本：
- Windows 版本 / 显示缩放 / 分辨率：
- .NET SDK / Desktop Runtime / Python 版本：
- SCSP 索引 game_version / resource_version：
- 解码器版本：
- 问题类型：导入 / 封面 / 播放 / 循环 / 跳转 / 滚动 / 导出 / 其他
- 问题歌曲代码或名称：
- 复现步骤：
- 实际表现：
- 预期表现：
- 是否可在回退版本复现：
- 已进行的操作：
- 截图、录屏、已脱敏索引报告：
```

若与播放结束或进度跳转有关，需注明原来正在播放还是暂停、是否自然结束、是否手动拖至末尾及循环开关状态；若与滚动有关，注明默认/最大化窗口、滚轮/滑块操作、是否刚导入尚未完成缩略图加载。避免在公开 Issue 中提交游戏原文件、真实个人路径或凭据。

### C.4 发布前检查表

- [ ] 确认用户需求及直接回退基线，原始 ZIP 已保存。
- [ ] 对比关键模块与旧版 SHA-256，确认无意外改动。
- [ ] 在干净源码目录执行构建，记录 SDK、依赖与结果。
- [ ] 执行 Python 索引测试及滚动数学模型测试。
- [ ] 在可用 .NET SDK 环境执行 C# 自检，注明结果。
- [ ] 在 Windows 执行封面、播放、跳转、循环、切歌及导出回归。
- [ ] 在默认窗口和最大化窗口测试滚动与点击命中。
- [ ] 测试真实索引与缺失/错误数据，检查报告与取消。
- [ ] 确认不修改游戏源文件，导出保护及缓存清理范围正确。
- [ ] 如新增下载，核实访问权限、配对资源、容量、错误、取消及校验口径。
- [ ] 如新增配置，核实设置存储位置、默认值及损坏回退。
- [ ] 检查源码及第三方依赖许可证和通知。
- [ ] 从公开发布包排除个人报告、缓存及游戏素材。
- [ ] 更新 README、SOURCE_NOTES、VALIDATION 和开发全记录。
- [ ] 校验最终 ZIP，记录 SHA-256；如发布 Release，标明是否为源码开发版。

---

**档案维护说明：** 本文件为截至 2026-12-01 的开发历史快照，保留成功、失败、决策变化、实机证据及尚未完成的事项。它不是未来版本已完成的保证。后续 SCSP 和 Gakumas 的成熟功能可以相互适配，但每次移植都必须以真实源码、真实资源格式、可回退版本及独立验收为依据。


---

## 30. V0.3.8-dev：Gakumas 通用功能反向移植与设置记忆

> 追加日期：2026-12-01。历史章节与附录保持原始字节不变；此节为上一份正式档案的首次追加。V0.3.7-dev 仍是本次开发的公开基线，V0.3.8-dev 为本次交付的源码开发版，尚未发布至 GitHub 或取得 Windows 实机验收结果。

### 30.1 用户需求与版本决定

用户确认两款播放器各自的 `DEVELOPMENT_HISTORY_zh-CN.md` 作为永久正式开发档案，后续版本均追加记录；随后提出继续开发 SCSP Music Player 新版本。根据前文第28章、第29章的路线，优先移植 Gakumas 通用播放器功能，不急于重构 SCSP 专用引擎。版本定为 V0.3.8-dev · 通用功能移植版。

- 直接基线：V0.3.7-dev 原始 ZIP，SHA-256 `3c974a10da3bdcaef72f5ef0b4cd16f2080196179d0261c1bf8b7b5440bac85d`。
- 回退保护：V0.3.6-dev 的平滑滚动及封面预加载、V0.3.0-dev 的原版封面和音乐播放。
- 本次范围：设置记忆、自然结束及循环状态管理、顶部工具栏自动高度、移除正式演示功能、测试与档案维护。
- 暂不移植：定向下载、独立资源库、音乐分类及 BGM 公共封面；这些依赖各游戏的资源格式、合法资源来源和实际业务分类，不能直接套用 Gakumas 规则。

### 30.2 实际参考源码及差异

本次重新读取了 Gakumas V0.1.4.2-dev 公开源码与验证记录：

| 参考文件 | 观察到的功能 | SCSP 适配决定 |
|---|---|---|
| [PlayerSettings.cs](https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/src/PlayerSettings.cs) | JSON 保存、临时文件替换、音量及循环恢复；配置位于 LocalAppData | 配置放在 app/config，增加 SCSP 资源目录、名称表和提取封面开关，损坏时提示回退 |
| [MainForm.cs](https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/src/MainForm.cs) | 顶部自适应、设置恢复、结束状态、定向下载、分类 | 仅移植通用 UI/状态，保留 SCSP 默认目录、专用索引和选曲行为 |
| [Audio.cs](https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/src/Audio.cs) | 每个输出独立完成信号、自然结束/失败区分、停止后重新打开 | 适配 SCSP 的 WAV 准备路径；手动跳到末尾不自动循环 |
| [PlaybackEndPolicy.cs](https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/src/PlaybackEndPolicy.cs) | 纯逻辑判断自然结束、循环、失败 | 独立纯逻辑函数，手动跳转不设自然结束意图 |
| [VALIDATION.md](https://github.com/branch2026/Gakumas_Music_Player/blob/main/Gakumas_Music_Player_V0.1.4.2-dev/VALIDATION.md) | 演示入口已移除、测试夹具迁移；历史实机范围及未验证事项 | 保留人工测试资源，但不复制到正式 app；不将 Gakumas 测试结果当作本版 SCSP 实测 |

以上文件为本次针对通用模块的源码审计，不是两个项目全部源码的逐行审计。两项目保留 GPL-3.0 及上游来源说明，新增适配代码注明 Gakumas 参考来源。

### 30.3 设置记忆的实际实现

新增 `src/PlayerSettings.cs`，以程序的 `AppContext.BaseDirectory` 为根，生成 `config/settings.json`。标准构建的 EXE 位于 app，因此实际路径为 `app/config/settings.json`。若程序位于 G 盘，配置随 app 位于 G 盘；不会主动向 LocalAppData 保存该配置。

| 字段 | 含义 | 默认/恢复策略 |
|---|---|---|
| ResourceRoot | 本地游戏资源目录 | 首次保持旧版 DMM 默认路径；保存后恢复用户选择，允许空值字符串 |
| IndexPath | 最近成功导入的索引 | 下次打开文件对话框时预选有效文件；不自动导入 |
| NamesPath | 最近导入所用歌曲名称表 | 优先同目录名称表；只有同一个索引且同目录表缺失时回用历史路径；实际版本检查仍由 Python 引擎执行 |
| Decoder | 解码器路径 | 有效的既有选择优先；无有效路径时仍可使用索引同目录附带的 vgmstream |
| Volume | 音量 | 默认70，读取限制0–100 |
| Repeat | 单曲循环 | 默认关闭，之后恢复上次正常关闭时的状态 |
| ExtractCovers | 提取封面 | 默认开启，之后恢复上次设置 |

启动时读取 JSON；文件不存在时正常使用默认配置，JSON 无效时回退并在状态栏显示原因。正常关闭时先写入同目录唯一临时文件，再替换正式 JSON，最后清理临时文件。保存失败提示，不向系统目录备用写入。没有新增管理员权限、安装器、注册表写入或永久环境变量。配置保存不等于系统零写入，旧版 .NET 和播放临时文件行为未改。

设置含本机路径，不应上传 GitHub。新增 `.gitignore` 排除 app、构建、包缓存及本地配置等常见路径；手工网页上传仍需用户检查。不同版本目录独立，暂不自动迁移旧版设置；删除配置文件后恢复默认。非正常退出、断电、多实例竞争的设置保存不能保证完整。

### 30.4 自然结束与音频生命周期

旧 `Audio.TryRepeat` 依赖停止通知加精确读取位置。由于解码器或最后一帧的舍入差异，正常结束可能未被识别。Gakumas 已改为显式完成状态，SCSP 本次适配同样思路。保留原 SCSP ACB/AWB 准备、vgmstream 参数与 WAV 导出部分，不复制 Gakumas MP3 资源准备逻辑。

- `Open` 为每一个 WaveOutEvent 建立独立完成对象，后台 PlaybackStopped 事件只记录异常与结束结果；通过 Interlocked/Volatile 发布和读取信号。旧对象延迟事件不能改变新对象的完成结果。
- `Play` 判断已结束或已启动过但当前停止的输出，重新打开已准备好的音频以避免重用停止线程。首次播放与暂停恢复保留原状态语义。
- `PollEnd` 仅在 UI 线程、已启动且当前停止并有完成通知时判定结果。成功结束且循环开启时从头重播；关闭循环时显示结束；失败时报告异常、不重播。已消费的事件不会重复处理。
- `Seek` 保留原来的新建读取器/输出方式，丢弃旧缓冲。手动跳到末尾设置逻辑结束但不设置自动循环意图；暂停时仍保持暂停。这与 Gakumas 当前手动末尾行为有所不同，是为了保留 SCSP 已明确的操作约定。
- 进度条结束状态以 Duration 表示；UI 定时器更新状态与时间。`Pause` 会明确显示暂停提示。准备好的 WAV 可在循环和重播中复用，不重新解码源资源。
- 保留 V0.3.7 单击切歌约定：只在播放中单击其他歌曲时自动播放；自然结束或暂停后单击只选歌。同曲单击不重置。暂不引入 Gakumas 自然结束后的自动选曲播放行为。

状态表（预期，需实机验证）：

| 操作或结果 | 播放状态/进度 | 自动重播 |
|---|---|---|
| 自然结束，循环关闭 | 停在歌曲末尾 | 否 |
| 自然结束，循环开启 | 重新开始 | 是 |
| 播放失败 | 显示失败 | 否 |
| 暂停 | 保持进度 | 否 |
| 手动跳至末尾 | 停在末尾，原暂停则保留暂停 | 否 |
| 结束后主动播放 | 新输出从头开始 | 主动操作 |
| 播放中切歌 | 选择并播放新曲 | 不重播旧曲 |
| 关闭窗口/切换旧输出 | 解除旧完成意图 | 否 |

循环不是无缝循环实现，UI 定时器和音频输出初始化可能产生间隔。当前环境无声卡及 Windows GUI，不能声明循环问题已通过实机验证。

### 30.5 顶部工具栏与演示入口

将 MainForm 的顶部 FlowLayoutPanel 从固定高度116及 AutoScroll=true 改为 AutoSize=true、GrowAndShrink、WrapContents=true、AutoScroll=false。目标是窗口变宽时减少空白，窗口变窄时自动换行，而不是出现顶部独立滚动条。中央 SongGrid 的渲染、缓存与滚动不变。该布局仍需 Windows 实测。

移除主界面的演示按钮与 Demo() 方法、启动提示中的演示入口以及 csproj 的 Demo 复制规则。原7个人工生成的 WAV/PNG/清单测试夹具完整迁移至 `tests/fixtures/Demo`；更新 Run_SelfTest.bat 的测试路径。保留清单导入与测试工具，正常播放器不会自动加载测试音乐，正式 app 不再自动复制这些夹具。该决策参考 Gakumas V0.1.4.1-dev 中演示按钮替换正式列表的历史问题。

### 30.6 实际源码变更与回归保护

| 文件 | 动作 | 变更范围 |
|---|---|---|
| src/PlayerSettings.cs | 新增 | 项目内设置、读取容错、临时写入替换 |
| src/PlaybackEndPolicy.cs | 新增 | 纯结束状态判断 |
| src/Audio.cs | 修改 | 仅播放生命周期、停止事件、Seek、状态；Prepare/Export 原样 |
| src/MainForm.cs | 修改 | 设置、索引预选、解码器优先级、结束/暂停提示、顶部布局、演示入口、版本及报告名 |
| src/SCSPMusicPlayer.csproj | 修改 | 版本号0.3.8，移除 Demo 发布规则；三项 NuGet 版本不变 |
| tests/Program.cs、LibraryTest.csproj | 修改 | 添加11项 C# 自测，链接纯逻辑模块 |
| tests/test_v038_contract.py | 新增 | 5项 Python 静态集成检查 |
| Demo → tests/fixtures/Demo | 迁移 | 7个文件逐字节一致 |
| Run_SelfTest.bat | 修改 | 指向迁移后的夹具 |
| .gitignore | 新增 | 避免提交常见缓存、构建与配置 |
| README_简体中文.md、SOURCE_NOTES.md、VALIDATION.md | 修改 | 更新实际实现、来源、测试边界及操作说明 |
| DEVELOPMENT_HISTORY_zh-CN.md | 新增至工程 | 保留历史全文并追加本章 |

`NativeCovers.cs`、`SongGrid.cs`、`SongGridLayout.cs`、`SmoothScroll.cs`、`IndexEngine.cs`、`Library.cs`、`ResourceScan.cs`、全部 Python 引擎、Build_and_Start.bat、Start.bat、NuGet.Config 和 LICENSE 均与基线逐字节一致。Audio.Prepare/Export 与 MainForm 导出方法及之后的方法文本一致。未增加任何第三方依赖、Python 安装或联网下载功能。

### 30.7 重新执行的测试及证据

| 测试 | 结果 | 边界 |
|---|---|---|
| Python 资源索引 | 3/3 | 本地模拟 |
| Python 滚动数学模型 | 3/3 | 10,000组输入等，不是实际渲染 |
| Python 新增静态检查 | 5/5 | 源码字符串、配置及文件结构检查，不是运行时验证 |
| 真实 Catalog | 194,507 条，192项歌曲与192项封面定位 | 使用用户2.20.0索引及旧报告，384个按名称/大小创建的稀疏测试文件；不是原版音频或纹理 |
| 受保护源码与测试夹具对比 | 通过 | 见30.6节 |
| C# 新增设置及结束策略自测 | 11项已写入，未执行 | 环境无 .NET SDK |
| Windows 编译、声卡、WinForms 界面 | 待验证 | 不以既有版本的结果替代 |

实际执行 Python 测试共11/11。真实索引模拟匹配中，ID、曲名及音频文件名均与 V0.2.2-dev 旧报告一致；名称表由旧报告恢复，而非重新获取官方数据库。封面仅定位，未进行真实图像解码。本次未进行 GitHub 发布或 Git 提交。原始游戏资源、真实 Catalog、用户报告及本地设置不包含在交付 ZIP 中。

### 30.8 实机验收与问题记录

用户尚未实机测试本版本；无新反馈，不编造成功截图、播放结果或 bug 修复结论。建议先独立解压至新目录，以原有 SDK/Python/索引启动。重点验证：

1. 原索引导入、192项音乐、封面及搜索；正常播放和音量控制。
2. 默认/最大化/缩窄窗口，顶部工具栏自适应且中央滚动无退化。
3. 音量、循环、资源目录、索引、解码器及提取封面选项的关闭/重启恢复；有效索引预选；设置损坏时默认回退。
4. 关闭循环自然结束、开启循环自然结束、手动跳至末尾、结束后手动重播、暂停及跳转。
5. 播放中单击切歌、暂停时选曲、同曲不重置；正常单首/批量导出。
6. 正常退出后配置路径与内容；不上传私人路径，不删除共享缓存。

如失败，保存完整构建输出、V0.3.8 索引报告或简短录屏并提供版本信息；仍可回退至 V0.3.7-dev。已发现的风险主要为未执行 C# 编译、声卡结束事件及工具栏实际布局；没有发现可以确证的新运行时故障，因为本环境无法运行 Windows 程序。

### 30.9 发布、回退与下一步

- 交付：`SCSP_Music_Player_V0.3.8-dev.zip`，源码开发版，含本档案、原 LICENSE 和回归测试。ZIP 大小及 SHA-256 记录于同名 `.sha256.txt` 外部校验文件，避免把自身哈希写入包内导致递归变化。
- 直接回退 V0.3.7-dev，长期保留 V0.3.6-dev、V0.3.0-dev、V0.2.2-dev。新旧工程各自独立，不覆盖旧 ZIP。
- GitHub 发布应排除 app、.nuget、配置、报告及游戏资源；本次未推送 GitHub，当前公开基线仍为已知 V0.3.7-dev。
- 先进行 V0.3.8 实机验收；后续如需定向下载，按第28章/第29章路线审计 SCSP 索引、合法资源获取方式、文件验证口径及独立目录方案，不照搬 Gakumas 的 MD5/MP3 规则。定向下载和独立资源库是下一阶段目标而非本次已实现功能。
- 后续对本章的用户实机反馈及最终发布情况继续追加，不能覆盖历史。Gakumas 档案此次未修改，因为本次仅开发 SCSP；可在其后续版本中记录反向移植经验。

## 第31章：V0.4.0-dev — 定向资源下载版（2026-12-01）

### 31.1 需求与基线

用户反馈 V0.3.8-dev 没问题，明确要求制作定向资源下载版。保留 V0.3.8-dev ZIP 作为直接回退基线，V0.3.6-dev 作为滚动性能长期基线。本次目标为定向下载、容量预估、文件检查、跳过已有文件、单首测试五项；累计计划覆盖 9/15 项姊妹项目功能，尚待实机验收。Gakumas 的下载界面为设计参考；本次访问其仓库子目录失败，不能声称逐行复用了 Gakumas 下载源码。SCSP 下载协议和文件命名依据用户上传的 SCSP-Resource-Downloader 0.1.6 及工程中原有 GPL-3.0 模块。

### 31.2 实现范围与流程

新增 DownloadForm.cs 与 engine/target_download.py；IndexEngine.cs 增加独立脚本入口，MainForm.cs 增加模态下载窗口，PlayerSettings.cs 记忆下载索引与目录，csproj 更新版本。原有资源引擎、音频引擎、封面、歌曲网格与滚动代码逐字节保留。下载仅限用户有权访问和使用的资源，不绕过访问限制。固定上游 CDN 路径，拒绝重定向；遇到 403 等拒绝访问状态停止，不尝试绕过。

流程：选择本地 Catalog → 选择空的独立目录或本工具已标记的目录 → 默认勾选单首测试 → 离线规划 → 确认缺失文件数量及容量 → 下载至临时文件并检查 → 无覆盖发布 → 可选择使用下载目录，手动导入同一索引。指定歌曲代码可限制范围；取消单首测试并留空代码才会规划全部主歌曲。计划指纹绑定索引版本、目录、资源元数据及状态；执行前重新计算，变化时要求重新确认。下载目录按 D/哈希前两位/完整哈希组织，保留原始字节与前缀，兼容原索引引擎。禁止向游戏目录及其重叠目录写入，拒绝符号链接及重解析目录；已有冲突文件拒绝覆盖。下载失败停止后续资源；已完成文件保留，强制取消可能残留 .part，原有索引不读取它。默认目录 app/resources；不新增第三方依赖或 Python 包，不主动修改注册表。原有 .NET/系统临时文件行为不变。

### 31.3 真实索引离线规划

用户上传的 2.20.0 Catalog，共 194,507 条索引；空目录规划出 192 个主歌曲组、384 个文件，缺失 384，已有 0，冲突 0，未规划 0，总计 608,668,214 字节（约 580.47 MiB）。第一组 001_ambeve，2 个文件合计 2,430,361 字节。该索引无 SHA-256 字段（覆盖 0/384），因此实际检查是文件名映射、长度与预期资源头，不是密码学内容完整性证明。同长度同头损坏无法检测；若索引具有 SHA-256，额外校验原始字节。Catalog checksum 未经证实的语义不作内容校验。规划统计未联网，不能保证 CDN 当前可用或所有音轨完整。

### 31.4 测试与交付边界

本次实际运行 Python unittest：engine 15 项（原索引 3 + 新下载 12）；tests 10 项（滚动 3、旧集成 5、新集成 2），共 25 项通过。下载测试使用人工音频/封面签名及模拟网络响应，覆盖 ACB/AWB 配对、跳过已有资源、坏文件拒绝发布、冲突不覆盖、目录保护、索引变化、固定 URL、不重定向、临时故障重试及 403 停止，并用旧索引引擎重新读取模拟下载目录。不代表真实音频解码或真实联网测试。当前无 .NET SDK，未编译 Windows EXE 或执行 GUI、声卡及真实 CDN 测试。未推送 GitHub。用户需先测试单首，再考虑全量；如发生 403/404 不绕过，保存日志供分析。

### 31.5 后续计划与回退

本版提供独立下载目录及手动切换读取入口；尚未完成双目录合并、自动资源索引、无完整游戏环境的端到端验收、音乐分类及 BGM。下一阶段 V0.4.1-dev 重点合并游戏目录与下载目录并验证无游戏环境。保留所有历史档案，待用户实机反馈再追加。此版本未修改 Gakumas 项目。交付源码 ZIP、外部 SHA-256、更新后的 README、SOURCE_NOTES、VALIDATION 与永久开发档案；不包含用户真实 Catalog、游戏资源或本地设置。


## 第32章：V0.4.1-dev — 定向下载重制与独立资源库版（2026-12-01）

### 32.1 实机反馈与重制原因

V0.4.0-dev 已通过用户单首实机验证：上传截图中可看到 Ambitious Eve 原版封面、歌曲列表共1项以及 01:52 / 02:04 的播放进度；用户提供了定向下载计划窗口和 Gakumas V0.1.4.3-dev 的主界面对比。旧版 SCSP 下载窗口独立重新编写，布局、按钮名称/顺序及资源管理方式与 Gakumas 不一致。用户明确允许重做 V0.4.0-dev，新版本定名 V0.4.1-dev，并提供完整的 Gakumas V0.1.4.3-dev 源码 ZIP。本章记录真正的源码适配而非仅参考设计。保留 V0.4.0-dev 原 ZIP，作为已经验证下载及播放链路的直接回退点。V0.3.6-dev 和 V0.3.0-dev 仍是长期基线。

### 32.2 源码来源及基线核对

两个 ZIP 均 CRC 检查通过：SCSP 基线45个条目、Gakumas 上传包51个条目。SCSP V0.4.0-dev ZIP SHA-256：`b9970a3d0f920e915d8bb190b51bac5d73881d16c58e32a3e212b1dc24c0cc83`；Gakumas V0.1.4.3-dev 上传 ZIP SHA-256：`5aeabcc57e3f032abf7d90769a4c35dc531511d35e7b73dcca60c8efc5990585`。参考文件明确为 src/DownloadForm.cs、src/MainForm.cs、src/PortablePaths.cs、src/Program.cs、tools/PortableBuildEnv.bat。DownloadForm 是从 Gakumas 实际文件适配，不是重画；PortablePaths 与 PortableBuildEnv 完整逐字节复制；Program 适配项目名；MainForm 在 SCSP 基线中移植与资源管理相关的交互。保持 GPL-3.0、来源注明；两个游戏资源引擎不互相覆盖。

### 32.3 主窗口与下载窗口

主工具栏对齐 Gakumas 的顺序：资源目录、浏览、导入资源索引、取消索引/进度、提取封面、导入歌曲清单、解码器、索引报告、保存歌曲清单、定向下载…、独立资源目录…。默认资源目录为空，已有有效设置仍恢复。歌曲分类控件留待后续（不显示尚未支持的 BGM/伴奏类别）。下载窗口保留 Gakumas 的三行路径、CheckedListBox、日志、进度条与检查计划/开始下载/取消/关闭按钮，打开时三个路径全部留空。SCSP 只有主歌曲 ACB/AWB 和 AssetBundle 封面两种类别；两者默认选中，保留指定歌曲代码。单首测试默认开启，区别于 Gakumas 单文件且默认关闭的方案；单首按一首歌曲的所选缺项执行。点击开始下载重新规划并确认，指纹仍绑定准确版本、文件、状态、根目录和类别；计划发生改变时拒绝执行。日志及进度使用实际已校验的资源数量与字节（包括跳过文件），不伪造速率/预计时间。关闭下载窗口后按用户确认选择是否刷新，不再覆盖主资源目录。

### 32.4 双目录及下载适配

保留 D/哈希前两位/完整哈希形式和原始字节。新增 --extra-root，允许空游戏根目录，独立根目录须含 D。以同一 Catalog 的资源键为单位查找主 ACB、配套 AWB 及唯一封面，不把两个已经建好的列表机械拼接，因而即使所需文件分布于不同根目录也可关联并去重。游戏根优先，双根时若长度/已知资源头/可用 SHA-256 检查不符则尝试另一根；原单根路径行为不改。下载计划新增 --local 与 --categories，若本地有效文件已存在且独立目标缺失则跳过；目标冲突不覆盖。可单选音频或封面，单选范围不意味着一定具备可播放的完整组。路径保护、固定 CDN、拒绝重定向及403/404停止、临时文件无覆盖发布仍沿用原实现。不写游戏目录，不绕过访问控制。独立目录读取无需完整游戏；仍需要有效索引、名称表（可选）和解码器；新版无游戏环境实机验收尚未完成。

### 32.5 便携性同步

采用 Gakumas 1.4.3 的 PortablePaths 与 PortableBuildEnv：根目录 config/settings.json，旧 app/config/settings.json 仅在新设置不存在时尝试读取；会话临时目录 cache/temp/UUID，仅本进程和子进程环境变量；构建 .dotnet/.nuget/cache/build-temp，BAT setlocal；正常退出清理本会话目录。原封面缓存 app/cache/jackets、索引报告 app/data、下载日志 data/downloads。不能承诺 OS、SDK 或外部工具零系统盘写入；异常退出可能残留会话目录或 .part，不清理共享缓存，不向 Python 主环境安装库，无新依赖。配置及资源目录不应提交公开仓库。

### 32.6 回归保护与验收

14个受保护文件逐字节一致（Audio、NativeCovers、SongGrid、SongGridLayout、SmoothScroll、PlaybackEndPolicy、IndexEngine、Library、ResourceScan、三个上游Python模块、NuGet.Config、LICENSE）。音频准备、解码及导出逻辑未变。Python 实际运行 engine 20/20，tests 12/12，共32项。旧静态检查因版本/设置位置/下载UI变化初次出现4个旧契约失败，按新契约调整后通过；不是实机失败。真实 Catalog 194,507条，空目录规划192首/384文件/608,668,214字节；384个带模拟资源头的稀疏文件分别放入两个根目录后，定位192首及192张封面，下载计划显示384个已有（本地192、独立192）、缺失0。真实索引没有 SHA-256，不能证明内容完整。未联网、未解码真实资源；当前无 .NET SDK，Windows GUI/声卡及编译均待实机验证。用户下一步先单首下载与独立/合并目录测试，并核对滚动、循环、切歌和导出回归。详见 VALIDATION.md 和 SOURCE_NOTES.md。

### 32.7 版本交付与后续

交付源码 `SCSP_Music_Player_V0.4.1-dev.zip`、SHA-256 校验、README、源码说明、验证报告及本档案。原档案逐字节保留，追加本章；Gakumas 原工程未修改，未推送 GitHub。新包不包含用户真实索引、原始歌曲、封面、个人配置或编译缓存。后续根据实机反馈再追加，优先完成界面与下载合并验收，再研究 V0.4.2-dev 音乐分类/BGM/公共封面，不随意覆盖既有核心引擎。


## 第33章：V0.4.2-dev — 音乐分类与定向下载扩展验证版（2026-12-02）

### 33.1 开发背景及范围
用户提供 V0.4.1-dev 下载窗口截图，指出「指定歌曲代码」没有普通使用价值，且仅有两类下载选项。用户认可把界面精简直接合并至 V0.4.2-dev，先审计真实索引再扩展音乐类别。本版保留 V0.4.1-dev 作为直接回退；用户此前证明 V0.4.0-dev 可以下载并播放 Ambitious Eve。V0.4.1-dev 综合双目录实机验收仍未完整记录，不能替用户宣布全部通过。

### 33.2 实际资源分类审计
重新读取用户提供的 2.20.0 Catalog（194,507 条），ACB 10,342、AWB 35，共10,377。使用原 SCSP-Resource-Downloader taxonomy 识别严格名称族：192 个三位编号主歌曲包；64 个带歌曲代码的伴奏候选（62 个 `_bgm`、2 个 `_inst`，不是已证实纯伴奏）；71 个 `bgm_` ACB 和35 个配套 AWB，计106个文件。60 个 `inst_event_N` 活动音频由上游标为 audio_event，暂不混入伴奏。角色音频、剧情语音、MV、走秀、环境音、音效等仍不加入。最初快速统计口头估计为65，精确分类后修正为64。实际音轨数量与内容不能从文件名直接推断。

| 类别 | 音乐包组 | 资源文件 | 空目录容量 |
| --- | ---: | ---: | ---: |
| 原主歌曲 + 编号封面 | 192 | 384 | 608,668,214 B / 580.47 MiB |
| 新增伴奏候选（仅音频） | 64 | 64 | 133,376,448 B / 127.20 MiB |
| BGM | 71 | 106 | 354,878,812 B / 338.44 MiB |
| 四类全选，文件去重 | 327 | 554 | 1,096,923,474 B / 1,046.11 MiB |

编号封面 192 个，共供 256 个主歌曲与伴奏包使用。索引没有 SHA-256，基础检查仍无法验证同尺寸同头部的全部损坏。

### 33.3 代码实施
在 music_index 中引入 bank_category 和 parent_code，共用于读取和下载；不改变上游 taxonomy 源码。主歌曲仍先排序，新增伴奏、BGM；类别写入 Song.Category 可选字段，旧清单仍可导入。伴奏复用母歌曲编号、名称表和封面，标题明确后缀；BGM 采用原内部代码、同名 ACB/AWB 配对。NativeCovers 不变；另增 PublicBgmCover，以 C# 绘制 SCSP/BGM 通用 PNG，不冒充原版封面。音频准备、解码器、循环、切歌、滚动和 WAV 导出代码保留。每个音频包暂以默认子音轨1播放；尚未实现多音轨枚举。UI 采用 Gakumas V0.1.4.3-dev 的分类 ComboBox、分类/搜索组合筛选、忙碌期间禁用等代码设计和实际控件片段，适配 SCSP 分类。下载窗口移除指定歌曲代码整行（CLI 功能保留），增加四项；默认勾选原歌曲及封面，伴奏与 BGM 默认不勾选，避免意外扩大下载；单组测试保持默认开启。下载计划中显示各类别组数。原双目录、目录保护、指纹、固定下载协议、冲突不覆盖均保留。仅在有权访问和使用的条件下下载，不绕过访问限制。

### 33.4 测试与回归
旧20项 Python 引擎及新增4项分类测试全部通过；滚动/静态测试共15项通过（合计39）。旧静态版本号断言首次失败后按新版本号更新。真实 Catalog 空目录四类规划554文件、327组、无未规划问题；与 V0.4.1-dev 原代码对比默认384个文件的顺序、哈希键和状态一致。将554个带模拟文件头的稀疏文件分散至双根，定位327个音乐包、256次封面资源，重新规划554个全部跳过。19个受保护源码/配置文件逐字节一致，含 Audio.cs、NativeCovers.cs、SongGrid、上游下载和 taxonomy、便携构建及许可证；详见 VALIDATION.md。未实际联网下载或验证新增音频的声音，当前无 .NET SDK，未进行 Windows C# 编译及 GUI、公共封面、播放、导出实机验证。C# 分类测试已编写待运行。

### 33.5 使用及验收
首次先单选 BGM，勾选仅测试1组，下载后刷新列表，确认分类、公共封面、播放、导出；伴奏也先单选该类别试音。确认后再全量勾选四类。若仅勾选封面则计划所有主歌曲封面；与伴奏同时选时封面是独立类别，全量覆盖主歌曲封面，单组测试按上述优先级。不要将文件数、包数误称为全部歌曲或全部 BGM 音轨。后续研究 vgmstream 实际多音轨信息，并验证活动音频是否属于音乐；无游戏环境全面验收、下载全量与 GitHub 发布仍待执行。保留原档案并追加本章，不改 Gakumas 工程，不包含用户索引及游戏文件。


## 第34章：V0.4.2.1-dev — 界面布局与下载精简版（2026-12-02）

### 34.1 需求及证据
用户截图显示 V0.4.2-dev 底部播放控制栏出现多余垂直滚动条，随后要求删除「仅测试下载1组」选项；全量确认窗口还显示字面 `\n`。用户另询问为何 Gakumas 有 MP3/PNG 下载类别而 SCSP 无相同项。本版基于 V0.4.2-dev，限定为 UI 精简与布局修正，保留四类资源及伴奏候选命名，不扩展未经确认的音频类别。

### 34.2 真实资源格式复查
直接读取历史 2.20.0 Catalog 194,507 条：独立名称扩展名 MP3/WAV/OGG 均0，ACB 10,342，AWB 35，PNG 54,398（resource_type=1）。PNG 原名不证明原始下载文件是可直接打开的 PNG；歌曲封面由既有 NativeCovers 解析保存为 PNG。用户提供的 Gakumas V0.1.4.3-dev ZIP 内 DownloadForm.cs 包含偶像演唱/伴奏/BGM MP3、PNG 封面、ACB+AWB 音频、AssetBundle 封面六项。两游戏资源不同，故 SCSP 不加入没有索引依据的 MP3/PNG 原始下载入口；若未来支持 MP3 导出，属转码任务。

### 34.3 源码修改
DownloadForm.cs 删除 testOne 及按钮、输入集合、命令参数与单组提示，GUI 默认按所选类别完整规划；保留底层 CLI --one 及 --code 供维护测试。确认窗口换行从字面反斜线 n 改为实际换行。原选项、计划指纹、确认、已有文件跳过、保护、取消和重试不改。MainForm.cs 底栏禁用 AutoScroll，以 GetPreferredSize 及实际可用宽度动态测量包裹布局高度，SizeChanged/Layout/Shown/DpiChanged 触发测量，避免重复调整及重入，曲名限制最大宽度。中间歌曲网格与平滑滚动保持不变。csproj 仅更新版本号，静态契约同步更新。没有引入新依赖或修改底层资源引擎。

### 34.4 测试、限制与回退
实际执行 Python 引擎24/24及滚动模型/静态契约18/18，共42/42。空目录真实索引默认规划384文件、608,668,214字节；四类全选554文件、1,096,923,474字节，327组，无冲突。没有 Windows .NET SDK，未执行编译或实机 DPI/底栏显示测试；未重新联网下载或解码实际游戏音频。请验证最小窗口、默认窗口、最大化及显示缩放时控件完整性，确认窗口换行、所选类别的完整规划及原有功能。保留 V0.4.2-dev 为直接回退，旧版单组测试仍可使用。原开发档案内容完整保留，仅追加本章。


## 第35章：V0.4.2.2-dev — 下载性能与使用体验优化版（2026-12-02）

### 35.1 用户反馈及版本基线
用户在 V0.4.2-dev 全量下载时反馈速度比 Gakumas 慢数倍；截图显示 326/554 个文件、513.89/1096.92 MB，界面仍称校验进度，未显示速度和预计剩余时间，日志充满 missing。用户明确确认「伴奏候选」是伴奏，要求制作新版。以 V0.4.2.1-dev 为直接回退，不撤销上版移除单组测试及底栏自适应。该反馈不等于逐一验证全部64个伴奏包及每条音轨。

### 35.2 源码审计和技术决策
直接检查 V0.4.2.1-dev ZIP 与用户上传的 Gakumas_Music_Player_V0.1.4.3-dev(1).zip 内实际 engine/gakumas_download.py、DownloadForm.cs。两者原本均串行；SCSP fetch 先完整读取，再 valid_content，publish 再次 valid_content，逐文件写入并 fsync。Gakumas 使用128 KiB读取、边写边计算 MD5、分块进度及同目录临时文件，无每文件 fsync。本版适配这一成熟模式，保留 SCSP 的索引、哈希路径、文件头与可选 SHA-256；不将文件名哈希当成内容校验。移除逐文件 fsync（存在断电持久性取舍），正常 close 刷新缓冲。既有文件无 SHA-256 时只读16字节及检查大小，有 SHA-256 时流式计算；不降低原校验标准。继续使用固定 CDN、NoRedirect、保护目录、确认指纹和原子无覆盖发布。复用 opener 对象而非承诺真实连接池。考虑服务器限制和测速证据不足，暂不引入并发、第三方网络包或修改网络代理。实际网络差距可能来自 CDN、代理、延迟、磁盘及资源大小等，不将所有差距归因于代码。

### 35.3 实际实施与限制
- target_download.py 新增 stream_publish、DownloadStats、FileCancellation、valid_header；生产下载用128 KiB分块，实时写 .part，累积可用 SHA-256，校验通过后才发布。异常及正常取消删除本次临时文件；原 fetch/publish 保留供注入式历史测试。拒绝401/403等访问限制，暂时性错误有限重试，长 Retry-After 不缩短为更短等待。无单文件断点续传。
- DownloadForm.cs 解析结构化 DOWNLOAD JSON，增加下载百分比、完成文件/待下载数、新增跳过、字节量、实时速度、平均速度、已用时间、剩余时间。实际接收速率计入重试的网络字节；进度仅计当前有效尝试与已完成量，重试允许回退；已有文件不计入实际网络量。最近约3秒样本估速，单次 ETA 为估计，阻塞时更新可能停滞。预览中文日志，开始下载不再重复显示整批 missing 行。
- IndexEngine.cs 在原便携 TEMP 下传递取消标志文件，下载优先协作停止，25秒后强杀兜底；若阻塞或异常结束，仍可能留下 .part，不能承诺强杀也清理。已有完成文件保留，重新规划跳过。MainForm.cs 和 music_index.py 仅更新伴奏文字及版本标题。保留分类规则、四项下载、原生封面、音频引擎、平滑滚动及所有依赖。

### 35.4 实际测试与验收范围
34项Python引擎测试、20项滚动模型与静态检查，合计54/54通过。新增10项流式测试覆盖正常分块、大小/头/哈希错误、正常取消、已有文件保护、重试、403、429长等待、进度计数及取消标志。真实2.20.0索引空目录默认192组/384文件/608,668,214字节，全选327组/554文件/1,096,923,474字节，未规划问题0。旧版11个关键模块/配置逐字节一致。未实际联网测速、未执行Windows C#编译或界面实测（无.NET SDK）。请使用相同索引、相同类别、相同网络和独立空目录对比两版任务总时间与平均速率；不要求清除已有资源。若仍慢，再分析请求耗时、代理及连接池，并评估遵守服务端限制的小规模并发。保留V0.4.2.1-dev作为直接回退、V0.4.0-dev作为已验证的定向下载回退基线。

### 35.5 交付与档案
保留原历史档案逐字节不变并追加本章，README、SOURCE_NOTES、VALIDATION 加入本版优先说明。交付完整源码ZIP及SHA-256，不含游戏资源、私人索引、用户配置或编译缓存。Gakumas 工程未修改，未推送 GitHub。


## 第36章：V0.4.2.3-dev — 并发下载与性能优化版（2026-12-02）

### 36.1 用户反馈与开发基线
用户 V0.4.2.2-dev 实机截图显示下载进度0.9%（9.82/1046.11 MiB）及18.3%（191.22 MiB、103/554文件、已用3分10秒、平均1.00 MiB/s），说明流式进度/速度可用，网络效率仍需优化。任务记录区统计挤在一行；确认弹窗换行已正常。用户上传 Gakumas 下载录屏（44.87秒、下载阶段100倍速），此前分析显示812文件/1366.81 MB、最终479音乐项，不能用剪辑时间估算真实网络速度。用户要求主界面分类「伴奏 / Instrumental」，下载窗口仍使用「伴奏音乐（Instrumental）」。确认制作新版本。以 V0.4.2.2-dev ZIP 为直接基线，保留上版流式、分类、取消、便携性及文件保护。

### 36.2 实际源码与技术选择
重新读取 SCSP target_download.py、DownloadForm.cs、IndexEngine.cs 及上传的 Gakumas V0.1.4.3-dev ZIP 中 DownloadForm.cs；Gakumas 界面使用分类汇总而非逐项成功输出，SCSP 上版虽复用 opener 但没有连接池且仍串行。新并发模块为独立实现，不声称 Gakumas 原本已有并发。标准库 ThreadPoolExecutor 有界1/2/4任务，GUI 默认4，CLI 默认1；独立连接每 worker 一条。直接路径使用 http.client.HTTPSConnection（默认 TLS 校验），同源固定路径、拒绝重定向；配置代理时保守回退原 urllib 路径，可能无法长连接复用，不改代理、不绕过服务端访问限制。连接关闭或未完整消费时不复用，正常结束关闭连接。选择不额外引入 requests 或其他网络包，不采用无限并发。

### 36.3 实际修改
- `engine/download_transport.py` 新增连接管理；`engine/target_download.py` 使用共享 TaskControl、DownloadStats 和线程分派，保留原128 KiB流式校验、同目录 `.part`、确认指纹、游戏目录保护、无覆盖发布。worker 之间独立资源键、状态同步加锁；429及带 Retry-After 的暂时性错误共享冷却门；超过30秒或非数字日期 Retry-After 停止任务，不提前重试，403拒绝访问不重试。不可恢复错误停止新任务，正常取消/停止清理未完成临时文件，已发布文件保留。阻塞请求可能先返回或需25秒兜底强杀，强杀可能遗留临时文件。重试/失败/取消时回退对应文件的部分进度；总速度按收到的网络字节（含重试），跳过已有文件不计流量；ETA 估算。心跳刷新空闲期，最大并发不超过选定数。CLI --workers 绑定计划指纹；计划按类别统计文件及待下载容量，AWB 随主音频归类，封面去重。原分类规则、路径映射及校验要求不变。
- `src/DownloadForm.cs` 新增并发下拉，默认4，执行期间禁用；借鉴 Gakumas 分类汇总，Windows CRLF 正规化，预览只显示摘要和冲突/未规划，下载中正常成功及跳过事件不刷屏；FILE 结构化记录及最终结果保存便携目录 data/downloads 下 JSON，同时保存 TXT。取消/强制退出时报告可能部分缺失。IndexEngine 排除 FILE 行进入错误文本。MainForm 仅更新版本及「伴奏 / Instrumental」名称；csproj 仅改版本号。旧资源解析、封面、播放、滚动、WAV 导出及系统隔离不变。

### 36.4 本次验证
Python 46/46（新增12），滚动模型及静态23/23（新增3），合计69/69。实际环回 HTTP/1.1 服务器测试注入 HTTPConnection，串行8文件用一个 TCP 连接，2/4任务分别使用2/4连接且达到对应并发上限；通过429长等待停止、403停止、302不跟随、错误主机拒绝、协作取消、多文件重试进度回退、代理模式选择及非法并发数测试。旧测试调整传输注入、结构化日志和 UI 断言。真实2.20.0索引离线复查，默认384文件/608,668,214字节，全选554文件/1,096,923,474字节，327组，逐项资源明细及状态与旧版完全一致；四类文件数192/64/106/192。14个核心及配置文件逐字节相同。未真实联网下载或进行 CDN 提速对比，未执行 Windows C# 编译（无SDK）、GUI、实际TLS/代理网络及音频测试，不能保证提速倍数。

### 36.5 实机验收及后续
默认4任务先试，网络限制时遵守等待时间，必要时降为1/2，不规避限制。建议同一索引、相同资源类别与网络环境、不同空目录比较1/2/4任务平均速度和耗时；检查汇总换行、进度、取消与重新规划跳过、完整音乐库刷新、播放和封面。旧已下载目录可继续用，无需删除。保留 V0.4.2.2-dev 流式下载回退基线，V0.4.0-dev 已验证定向下载基线。若效果良好，可考虑经适配后移植至 Gakumas；本次未修改其工程。原档案逐字节保留并追加本章，更新 README、SOURCE_NOTES、VALIDATION，交付源码 ZIP 与 SHA-256，不包含游戏资源或用户索引，不推送 GitHub。


## 第37章：V0.4.2.4-dev — BGM 解码修复与内置解码器版（2026-12-02）

### 37.1 实机验收与开发背景
V0.4.2.3-dev 用户实机完成四并发全量下载：554/554 文件，失败0、未处理0、跳过0，1,096,923,474字节（1,046.11 MiB），平均4.48 MiB/s，3分53秒；旧版单线程截图平均1.00 MiB/s，约4.48倍但非严格受控测速。SHA-256 覆盖0/554，使用大小及资源头检查。确定 V0.4.2.3-dev 为已实机全量下载验证的稳定回退基线。用户72.48秒录屏显示327个音乐包和原版封面，部分歌曲/伴奏正常，BGM bgm_adv_2025、bgm_adv_s44_01120100、bgm_stream 解码失败（bank has no subsongs）；这三个包存在配套 AWB。用户要求播放失败提示暂不优化；内置解码器必须随软件发放且自动调用，并指定官方 r2168 和 MD 明确出处；统一名称「偶像演唱歌曲」。

### 37.2 根因与实际资料
实际 SCSP Resource Indexer `scsp-index.json` 194,545条、game_version 2.20.0、resource_version `20006550@aJT1TA1sM/Fo2jV52cTYMHM=`；用户从 SCSP-Resource-Downloader 获得 `song-names.json`，192个本地化曲名、resource_version `20006500@J4DbvtN7JR5o2Fo2/VknA0Y=`。旧版整表严格版本检查拒绝旧名称，且只在同索引条件复用记忆路径。实际同游戏版本、歌曲代码与数字 ID 全部匹配；旧名称不是新版本主数据直接验证结果。保留文件不改版本号。现有 Audio.Prepare 固定先 ACB，不做 AWB 回退；上游 Downloader v0.1.6 scsp_audio_export.py 支持 `-m -I` JSON 及 streamInfo.total，先AWB并逐音轨导出。不能直接保证 AWB 等同 ACB cue；本版保留原ACB优先顺序。

### 37.3 实现、技术决策与限制
- 新增 `tools/vgmstream/`，13个官方文件完全保留；csproj 自动复制，默认运行目录相对路径，移除索引旁 r2117 查找。仍允许手动替换解码器，本版默认重启恢复内置。未改 SDK/Python 构建机制，无新增 pip/NuGet 包，不主动写系统 PATH/注册表。新增二进制再分发需核查各组件许可。
- `music_index.py`：同游戏版本跨资源版本兼容，完整歌曲代码与严格整数ID逐项匹配，有效 title 才采用；游戏版本不同拒绝。报告增加版本及匹配/缺失统计。MainForm 新增独立「歌曲名称表…」，优先已记忆路径，可显式替换后刷新；初次查找同目录或询问。保留搜索、分类、封面关联规则。名称表不随源码分发。用户指定主界面「偶像演唱歌曲 / Music」「伴奏 / Instrumental」，下载「偶像演唱歌曲（ACB / AWB）」。
- `decode_bank.py`/`Audio.cs`/`IndexEngine.cs`：播放或导出 CRI bank 时按需 `-m -I -s N` 检测 JSON 元数据，再尝试旧ACB路径；失败或无效WAV时仅默认子音轨1可尝试配套 AWB。显式其他子音轨不自动换包，避免编号误映射。独占缓存内临时 WAV 验证可用 PCM 后发布；失败清理临时文件，诊断保存软件根目录 data/audio-diagnostics/*.json。探测失败仍尝试解码，单次 CLI 超时300秒；进程树强制终止可能造成报告缺失。只诊断所选音轨及数量，不展开全部 BGM 音轨或宣称全部歌曲可播。原播放失败提示 UI 不修改。原播放、Seek、单曲循环与 WAV 导出机制保留。
- `target_download.py`、`download_transport.py`、封面及滚动等17项关键文件逐字节不变。Gakumas 项目未改。

### 37.4 内置解码器的准确来源
本版固定内置 **vgmstream 官方 r2168 Windows x64 发行版**（用户提供的原版 `vgmstream-win64.zip`，发布于 2026-10-25）。

- 官方项目：https://github.com/vgmstream/vgmstream
- **指定官方发行版：https://github.com/vgmstream/vgmstream/releases/tag/r2168**
- 官方 ZIP：https://github.com/vgmstream/vgmstream/releases/download/r2168/vgmstream-win64.zip
- 原始 ZIP 大小：4,574,355 字节；SHA-256：`692d45070852a35c1fa42726aa3c9de528e44eec925d37d99b1074256b99a229`
- 13 个原包文件逐字节保留于 `tools/vgmstream/`：vgmstream-cli.exe、9个 DLL、COPYING、README.md、USAGE.md。官方 EXE PE Machine=0x8664（x64）。编译/发布自动复制到 `app/tools/vgmstream/`，启动默认优先使用该路径；手动解码器入口仅供可选替换，本次会话可指定，重启默认恢复内置版本。不会搜索其它工具的索引旁解码器，不自动下载、不修改系统 PATH 或注册表、不要求管理员权限。
- vgmstream 自身许可见原包 COPYING；配套 DLL 仍受各自许可证约束。上游 r2168 源码：https://github.com/vgmstream/vgmstream/tree/r2168 ，构建说明：https://github.com/vgmstream/vgmstream/blob/r2168/doc/BUILD.md 。本次保留完整上游发行包文档，尚未核实全部第三方 DLL 的对应源码和再分发义务；公开发布含二进制的发行包前需补齐适用许可、对应源码或书面提供方式等要求。SCSP Music Player 自有代码 GPL-3.0 不改变这些第三方组件的许可证。
- 感谢 vgmstream 项目及其开发者。本版未运行 Windows EXE，文件完整性验证并不等于安全审计或真实解码兼容性测试。

### 37.5 测试与交付
58项 Python 测试、25项静态及滚动检查，合计83/83。模拟 CLI 覆盖 ACB 正常不回退、AWB 成功回退、两者失败、无 sidecar、坏 WAV、元数据失败、显式其他音轨不换包等。实际两份 JSON 回归用原名及大小构造模拟资源：327/327音乐包，192/192歌曲、64/64伴奏曲名，256/256封面定位，554/554已有资源跳过；全量规划554个文件、1,096,923,474字节，无规划问题。13个上游文件逐字节相同，原ZIP SHA-256核对通过。无Windows/.NET SDK，未运行官方EXE或真机BGM、音轨数及GUI，待用户测试。旧版历史逐字节保留；README、SOURCE_NOTES、VALIDATION 明确当前行为及指定 r2168 出处。源码ZIP不含游戏资源、用户索引、名称表、配置或缓存，未推送GitHub。保留 V0.4.2.3-dev 回退，不重下已下载资源；重点测试三项已知 BGM、演唱及伴奏、名称表重启记忆和导出。


## 第38章：V0.4.2.4.1-dev — 编译修正版（2026-12-02）

以 V0.4.2.4-dev 完整源码为基础，修复用户 Windows 实机编译报告中的 CS7036（`src/IndexEngine.cs(6,91)`）：`RunAudio` 调用 `RunScript` 时漏传必需的第四个参数 `Action<string>? progress`。可空不等于可省略；本版显式传入 `progress:null`，不改变音频解码执行行为。其他两个调用原本已传入 progress。7项 CS1690 是 `SongGrid.layout` 相关编译警告，与本次阻塞编译的错误不同；本版不修改已实机验证的滚动模块，也不声称这些警告已消除。

本版仅修复上述调用、调整窗口标题和 InformationalVersion（程序集数字版本仍为 0.4.2.4）、添加两项针对性静态回归检查并更新文档。所有 Python 引擎、音频逻辑、并发下载、封面与滚动代码、构建脚本和官方 r2168 原始13文件保持不变。仍内置用户提供的 vgmstream 官方 r2168 Windows x64 发行版：https://github.com/vgmstream/vgmstream/releases/tag/r2168 。完整来源、SHA-256 及许可证说明见下方原版记录。

本次重新运行 Python 引擎 58/58、静态及滚动检查 27/27（含新增2项），合计85/85。当前环境无 .NET SDK、C# 编译器及 Windows，未进行实际 C# 编译，不能保证全部编译错误均已排除。用户需解压至新目录，运行 `Build_and_Start.bat` 实机复验。无需更换 SDK、解码器或重下游戏资源。V0.4.2.3-dev 仍为实机稳定下载回退基线。V0.4.2.4-dev 原版保留，但实机编译失败，不作为稳定版。



## 第39章：V0.4.2.5-dev — BGM 原版资源研究版（2026-12-02）

### 39.1 上版实机验收
用户确认 V0.4.2.4.1-dev 编译启动成功且音频均能正常播放；截图 BGM 分类71项，bgm_s42_01890300 播放至01:00/02:32。随后全部音乐327项截图显示原版歌曲封面及正式曲名（神様は死んだ、って 等），名称兼容修复已获实机验证。公共 BGM 封面仍非原版，用户选定 A（继续寻找游戏原版 BGM 封面）。V0.4.2.4.1-dev 作为音频解码与名称恢复稳定回退基线，保留 V0.4.2.3-dev 下载基线。

### 39.2 研究发现与开发
实际扫描用户索引194545条、71 BGM包/71 ACB/35 AWB、28个候选（24 PNG、1 spriteatlas、1 prefab、2 bytes），直接同名图像0；BGM设置界面31依赖，其中19按名称唯一定位、12未唯一定位。列出音乐类型图标、走秀封面、音乐选择图集及主数据候选；不能认定这些资源就是 BGM 封面。新增独立 `BGM_Research.bat` 和 tkinter 研究窗口、CLI、JSON/MD 报告。本地候选资源可导出供检查；不自动下载，类型66只定位不解码。按需使用内置 r2168 分开探测 ACB/AWB 数量及逐轨元数据，不合并编号、不自动生成 WAV 或新增曲目。原版 BGM 封面、官方名称和全部子音轨关系待实机研究。音乐库自动保存与恢复暂不实施；清单按钮和播放失败提示保持原样。

### 39.3 保护基线及测试
除 MainForm 窗口标题、csproj 版本与两个静态版本断言外，既有程序和构建代码逐字节不变。Python 64/64、静态及滚动27/27，总计91/91；Linux Tk 启动布局烟雾测试通过。无 .NET SDK、Windows 或实际候选图片、真实 BGM 音频文件，未做 C# 编译、Windows 解码或视觉确认。保持 r2168 官方发行版 https://github.com/vgmstream/vgmstream/releases/tag/r2168 ，13原版文件逐字节核验；保留上游许可文档及前版再分发限制。无新增 pip/NuGet 依赖。研究文件写软件 data/bgm-research，临时 bank 在该报告目录清理，不修改游戏资源、系统 PATH 或注册表。原档案逐字节保留，本章追加。


## 第40章：V0.4.2.5.1-dev — BGM 原版资源研究增强版（2026-12-02）

### 40.1 上版实机报告与姊妹项目源码审查
用户上传 V0.4.2.5-dev 的 BGM_research.json/MD，71 个包均至少有一项元数据，237 条记录（ACB 77、AWB 160；31 个 ACB 探测失败但对应 AWB 有结果），不是去重后的曲目数量；28 项候选全部缺失，未确认原版 BGM 封面。实际重审用户上传 Gakumas Music Player V0.1.4.3-dev 源码：engine/gakumas_index.py 的 cover_name/cover_candidates 明确返回 img_general_music_jacket_bgm-01.png，build 校验唯一名称、大小、MD5、PNG 头并复用缓存；engine/gakumas_download.py 的 select 收录封面。其开发档案记录原 PNG 651032 字节和用户实机公共封面验证。SCSP 不能直接复制 Gakumas 图片或 Octo 路径规则，复用明确名称/唯一关联/校验/缓存思想。再次检查真实 SCSP 索引的 jacket、noimage 等名称，未找到明确命名 BGM 公共封面；musicselection.spriteatlas 内的 img_noimage_inframe、img_noimage_base、base_cdjacket 是重点候选，未证明关联。

### 40.2 新增独立研究窗口
新增 BGM_Research_Enhanced.bat（旧 BGM_Research.bat 保留）。检查28项候选，原索引合计8669335字节（约8.27 MiB），用户确认后使用既有四任务并发/HTTP连接/限流退避/取消/无覆盖机制获取缺失候选，下载默认写入软件 data/bgm-candidates 专用目录。计划包含版本及逐项元数据，执行前重新核对。仅研究路径允许类型1的 PNG/Prefab/SpriteAtlas 及类型66 bytes；后者只获取原始文件并验证大小和可用 SHA-256，不声称已解密或验证内容。正常音乐下载的默认校验、任务逻辑及分类不变。类型1去除前缀并导出，PNG 直接复制；普通同名 Texture2D 候选通过已编译播放器的 --research-image 入口复用 NativeCovers 的 AssetsTools.NET 原生解码，支持研究窗口 PNG 预览。不自动从图集中裁切 Sprite、不自动分配封面，Prefab/图集导出供 AssetStudio 检查，主数据原始导出供下一步研究；暂未解析主数据或正式 BGM 名称。

### 40.3 音轨研究
支持直接导入用户既有完整 BGM_research.json，核对索引版本和每个音频条目，按音频包+ACB/AWB+子音轨编号区分237条记录，保留变体和未命名记录，CSV 清单及选中音轨独立 WAV 解码/Windows winsound 试听。明确音轨使用原来源，不允许 ACB 第1轨失败后改为 AWB 第1轨；原播放器默认回退逻辑保持不变。试听不是主播放器完整音轨列表，尚未将237条并入主界面，不宣称已试听所有音轨或去重。

### 40.4 保护、验收及限制
Python 73/73（新增9项含本地 HTTP 四并发候选获取、计划变更、类型/哈希、原始文件导出、音轨身份及禁止错误回退），原静态与滚动检查27/27，共100/100。真实索引及报告回归：28候选8669335字节、237音轨匹配。Linux Tk 窗口启动通过。当前无 Windows/.NET SDK、候选真实文件或音频本体；未执行 Windows 编译、真实 CDN 下载、原版纹理预览或实际试听，需实机确认。C# 数字版本保留四段0.4.2.5，InformationalVersion 为0.4.2.5.1-dev。原版 vgmstream r2168 13文件保持不变，官方发行页 https://github.com/vgmstream/vgmstream/releases/tag/r2168 及原许可证说明保留；无新增 pip/NuGet 依赖。保留 V0.4.2.4.1-dev 为稳定播放回退基线，V0.4.2.5-dev 为研究回退。未修改歌曲清单按钮、主播放器 BGM 封面关联、滚动、播放失败提示。旧档案逐字节保留，本章追加。


---
## 第41章：2026-12-03 永久开发档案完整性审计及补充导航

> 本章及以下章节是 V0.4.2.5.1-dev 发布后的独立档案补记，不是新的软件版本。用户上传的 `SCSP_Music_Player_V0.4.2.5.1-dev(1).zip` 是本次审计基线。原 2,451 行、199,514 字节完整保留，不修改任何历史段落、程序源码、版本号、安装包或公开仓库。首页的旧公开版本及目录作为历史原文保留；阅读当前状态以本章补充导航为准。

### 41.1 审计证据与边界

- 基线 ZIP SHA-256：`4f1e78d8ce96bff7ae7e5dc7b9d2a8a5cdc66b735e3dbe1f90bf6d12712ceb1d`。
- 原永久档案 SHA-256：`3f9149d1b0c6fdc62a6f97bbfb162ec92fa3fa79e707f2d4a7ade19647a2b732`。
- 基线 ZIP 81 个条目（含目录条目时按 ZIP 原成员统计），CRC 检查通过；与工作区同名无 `(1)` 后缀的 V0.4.2.5.1-dev ZIP 内全部文件路径与 SHA-256 一致。
- 本次打开 12 个历史源码 ZIP（V0.3.7 至 V0.4.2.5.1），比较实际文件内容，不依赖历史交付描述。V0.3.7 原始 ZIP 未包含永久档案；V0.3.8 及其后 11 个 ZIP 的档案均为本次基线档案的完整字节前缀。
- 已检查 `README_简体中文.md`（285 行）、`SOURCE_NOTES.md`（181 行）、`VALIDATION.md`（262 行）中现有历史条目。三份文档顶部为 V0.4.2.4.1-dev，末尾已经追加 V0.4.2.5 与 V0.4.2.5.1。
- 原档案顶部的公开版本、范围、目录与第2章时间线以 V0.3.7 为主要历史基准，没有同步列出全部后续章节。不能把此处旧公开版本直接视为当前最新开发版。没有重新查询公开仓库。
- 本次仅作 ZIP、文档、源码差异及已有实机报告核对；没有重新编译、运行播放器、联网下载、试听或执行第三方 EXE。历史测试数据按原记录引用，非本次复测。

### 41.2 后续版本补充导航

| 开发版本 | 主要历史章节 | 本次审计确认的原档案总行数 | 原档案字节数 | SHA-256 |
|---|---|---:|---:|---|

| V0.3.7-dev | 19（后建档案） | 原 ZIP 无永久档案 | — | — |

| V0.3.8-dev | 30 | 2,249 | 159,416 | `d0a21a355b05fa768ee7aecabe315ba3842c54ee4560794619f3f2a8332b836b` |

| V0.4.0-dev | 31 | 2,273 | 163,619 | `9710e0172623234a3daa96200f716df111eaa6ea686a2280fffb922b0b59f47b` |

| V0.4.1-dev | 32 | 2,304 | 169,616 | `9c5a34c375be39afd7228a360dd516c5933a0c75a40f5151e1f2fccb618a7730` |

| V0.4.2-dev | 33 | 2,331 | 174,158 | `6834e68bf61a3d0ace095b3fe8b80e5fead59e9c3c78a1ca7126b080ee474d12` |

| V0.4.2.1-dev | 34 | 2,346 | 176,633 | `f967262e84ecb22118c29c3c94413e432c749a149c0baee37fbf0d6656393276` |

| V0.4.2.2-dev | 35 | 2,366 | 180,892 | `64dcdca4517ec1877476aaa1dbdb357c1bc8fa4fcd6a59d9e771f76e3c808fb1` |

| V0.4.2.3-dev | 36 | 2,385 | 185,875 | `0291e7b90aa4db78cb4ac09202f9d9732d6ea6ed6a589e841d80c68ebbd01f17` |

| V0.4.2.4-dev | 37 | 2,414 | 192,046 | `7c262a0f6081892daa72d0fa51c4527c00505000ddba1c58f3d4a330b756d66c` |

| V0.4.2.4.1-dev | 38 | 2,424 | 193,650 | `bf6c3e071547fe2d06d47b86367bfa4ee5a6ec16526475b10fef67c94cb29e40` |

| V0.4.2.5-dev | 39 | 2,436 | 195,831 | `bad23f4289771b5a38c54537db7b8f339c615be84519a92711cc56b425ae762b` |

| V0.4.2.5.1-dev | 40 | 2,451 | 199,514 | `3f9149d1b0c6fdc62a6f97bbfb162ec92fa3fa79e707f2d4a7ade19647a2b732` |

第41章为本次审计；第42章补记 BGM 实机资源调查；第43章补记主数据、RUNWAY 与独立提取器决策；第44章补记网络故障调查；第45章为当前技术状态及后续档案维护规则。后续发布新版本应在完整保留本次补记的基础上追加。

### 41.3 历史工程文件差异重新审计

以下对各相邻版本的所有非目录 ZIP 成员按去掉最外层版本文件夹的相对路径比较 SHA-256；包含文档、测试、构建脚本及二进制，不是仅统计程序代码。修改表示同路径文件字节不同，不推断更改的每一行的语义；移动或改名可能计作删除及新增。各版本设计、实现原理、验证限制仍以原第19、30—40章及配套文档为准。


#### V0.3.7-dev → V0.3.8-dev


文件总数 36 → 41；新增12、删除7、修改9；未变 20。


- 新增：`.gitignore`、`DEVELOPMENT_HISTORY_zh-CN.md`、`src/PlaybackEndPolicy.cs`、`src/PlayerSettings.cs`、`tests/fixtures/Demo/jacket_demo_01.png`、`tests/fixtures/Demo/jacket_demo_02.png`、`tests/fixtures/Demo/jacket_demo_03.png`、`tests/fixtures/Demo/music_demo_01.wav`、`tests/fixtures/Demo/music_demo_02.wav`、`tests/fixtures/Demo/music_demo_03.wav`、`tests/fixtures/Demo/scsp_music_manifest.json`、`tests/test_v038_contract.py`。

- 删除：`Demo/jacket_demo_01.png`、`Demo/jacket_demo_02.png`、`Demo/jacket_demo_03.png`、`Demo/music_demo_01.wav`、`Demo/music_demo_02.wav`、`Demo/music_demo_03.wav`、`Demo/scsp_music_manifest.json`。

- 修改：`README_简体中文.md`、`Run_SelfTest.bat`、`SOURCE_NOTES.md`、`VALIDATION.md`、`src/Audio.cs`、`src/MainForm.cs`、`src/SCSPMusicPlayer.csproj`、`tests/LibraryTest.csproj`、`tests/Program.cs`。


#### V0.3.8-dev → V0.4.0-dev


文件总数 41 → 45；新增4、删除0、修改9；未变 32。


- 新增：`engine/target_download.py`、`engine/test_target_download.py`、`src/DownloadForm.cs`、`tests/test_v040_contract.py`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`src/IndexEngine.cs`、`src/MainForm.cs`、`src/PlayerSettings.cs`、`src/SCSPMusicPlayer.csproj`、`tests/test_v038_contract.py`。


#### V0.4.0-dev → V0.4.1-dev


文件总数 45 → 47；新增2、删除0、修改18；未变 27。


- 新增：`src/PortablePaths.cs`、`tools/PortableBuildEnv.bat`。

- 删除：无。

- 修改：`.gitignore`、`Build_and_Start.bat`、`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`Run_SelfTest.bat`、`SOURCE_NOTES.md`、`VALIDATION.md`、`engine/music_index.py`、`engine/target_download.py`、`engine/test_target_download.py`、`src/DownloadForm.cs`、`src/MainForm.cs`、`src/PlayerSettings.cs`、`src/Program.cs`、`src/SCSPMusicPlayer.csproj`、`tests/LibraryTest.csproj`、`tests/test_v038_contract.py`、`tests/test_v040_contract.py`。


#### V0.4.1-dev → V0.4.2-dev


文件总数 47 → 50；新增3、删除0、修改12；未变 35。


- 新增：`engine/test_music_categories.py`、`src/PublicBgmCover.cs`、`tests/test_v042_contract.py`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`engine/music_index.py`、`engine/target_download.py`、`src/DownloadForm.cs`、`src/Library.cs`、`src/MainForm.cs`、`src/SCSPMusicPlayer.csproj`、`tests/Program.cs`、`tests/test_v038_contract.py`。


#### V0.4.2-dev → V0.4.2.1-dev


文件总数 50 → 51；新增1、删除0、修改10；未变 40。


- 新增：`tests/test_v0421_contract.py`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`src/DownloadForm.cs`、`src/MainForm.cs`、`src/SCSPMusicPlayer.csproj`、`tests/test_v038_contract.py`、`tests/test_v040_contract.py`、`tests/test_v042_contract.py`。


#### V0.4.2.1-dev → V0.4.2.2-dev


文件总数 51 → 53；新增2、删除0、修改12；未变 39。


- 新增：`engine/test_stream_download.py`、`tests/test_v0422_contract.py`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`engine/music_index.py`、`engine/target_download.py`、`src/DownloadForm.cs`、`src/IndexEngine.cs`、`src/MainForm.cs`、`src/SCSPMusicPlayer.csproj`、`tests/test_v038_contract.py`、`tests/test_v042_contract.py`。


#### V0.4.2.2-dev → V0.4.2.3-dev


文件总数 53 → 56；新增3、删除0、修改13；未变 40。


- 新增：`engine/download_transport.py`、`engine/test_concurrent_download.py`、`tests/test_v0423_contract.py`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`engine/target_download.py`、`engine/test_stream_download.py`、`src/DownloadForm.cs`、`src/IndexEngine.cs`、`src/MainForm.cs`、`src/SCSPMusicPlayer.csproj`、`tests/test_v038_contract.py`、`tests/test_v0421_contract.py`、`tests/test_v042_contract.py`。


#### V0.4.2.3-dev → V0.4.2.4-dev


文件总数 56 → 72；新增16、删除0、修改11；未变 45。


- 新增：`engine/decode_bank.py`、`engine/test_decode_bank.py`、`tests/test_v0424_contract.py`、`tools/vgmstream/COPYING`、`tools/vgmstream/README.md`、`tools/vgmstream/USAGE.md`、`tools/vgmstream/avcodec-vgmstream-63.dll`、`tools/vgmstream/avformat-vgmstream-63.dll`、`tools/vgmstream/avutil-vgmstream-61.dll`、`tools/vgmstream/libcelt-0061.dll`、`tools/vgmstream/libcelt-0110.dll`、`tools/vgmstream/libmpg123-0.dll`、`tools/vgmstream/libspeex-1.dll`、`tools/vgmstream/libvorbis.dll`、`tools/vgmstream/swresample-vgmstream-7.dll`、`tools/vgmstream/vgmstream-cli.exe`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`engine/music_index.py`、`src/Audio.cs`、`src/DownloadForm.cs`、`src/IndexEngine.cs`、`src/MainForm.cs`、`src/SCSPMusicPlayer.csproj`、`tests/test_v038_contract.py`。


#### V0.4.2.4-dev → V0.4.2.4.1-dev


文件总数 72 → 73；新增1、删除0、修改7；未变 65。


- 新增：`tests/test_v04241_contract.py`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`src/IndexEngine.cs`、`src/MainForm.cs`、`src/SCSPMusicPlayer.csproj`。


#### V0.4.2.4.1-dev → V0.4.2.5-dev


文件总数 73 → 77；新增4、删除0、修改8；未变 65。


- 新增：`BGM_Research.bat`、`engine/bgm_research.py`、`engine/bgm_research_gui.py`、`engine/test_bgm_research.py`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`src/MainForm.cs`、`src/SCSPMusicPlayer.csproj`、`tests/test_v038_contract.py`、`tests/test_v04241_contract.py`。


#### V0.4.2.5-dev → V0.4.2.5.1-dev


文件总数 77 → 81；新增4、删除0、修改12；未变 65。


- 新增：`BGM_Research_Enhanced.bat`、`engine/bgm_candidates.py`、`engine/bgm_enhanced_gui.py`、`engine/test_bgm_candidates.py`。

- 删除：无。

- 修改：`DEVELOPMENT_HISTORY_zh-CN.md`、`README_简体中文.md`、`SOURCE_NOTES.md`、`VALIDATION.md`、`engine/bgm_research_gui.py`、`engine/decode_bank.py`、`engine/target_download.py`、`src/MainForm.cs`、`src/NativeCovers.cs`、`src/Program.cs`、`src/SCSPMusicPlayer.csproj`、`tests/test_v04241_contract.py`。

### 41.4 记录详细程度的评价与维护决定

原第30章包含详细需求、参考源码、配置、播放状态和回归说明；第31—40章仍有核心信息，并非漏写，但多数仅增加十几至几十行。后期文档把部分技术细节拆分至 SOURCE_NOTES 与 VALIDATION，且未统一更新导航，容易给读者造成档案停止更新的印象。后续应同时保留详细版本章节、独立研究专题、真实测试反馈与错误修复记录；不得仅靠堆积行数，也不得把推测、模拟测试或待完成的功能写成实机验收。

## 第42章：V0.4.2.5.1-dev 发布后 BGM 原版封面与多音轨实机研究补记

### 42.1 研究背景与证据

用户在 V0.4.2.4.1-dev 实机反馈音频可播放，但 BGM 没有游戏原版封面。用户明确选择继续研究原版图像，而非直接绘制新封面。V0.4.2.5 与 V0.4.2.5.1 的原始实施见第39、40章。以下补记依据本次重新打开的 `BGM_research.json`、`BGM_research.md`、`candidate_report.json`、`SCSP_BGM_Atlas_Inspection/研究结果.md`；后者是此前研究报告，不是本次重新解包所得。

游戏版本 2.20.0，资源版本 `20006550@aJT1TA1sM/Fo2jV52cTYMHM=`，索引条目 194,545。研究窗口与播放器主音乐库相互独立，没有将候选图像自动分配给 BGM，没有改动主播放器的音轨数量与解码策略。

### 42.2 音频元数据的重新统计

| 指标 | 结果 |
|---|---:|
| BGM 包组 | 71 |
| ACB | 71 |
| AWB | 35 |
| 观察到的子音轨记录 | 237 |
| ACB 来源记录 | 77 |
| AWB 来源记录 | 160 |
| 有名称的记录 | 234 |
| 未命名记录 | 3 |
| 报告内时长累计（含可能重复、变体及短片段） | 22065.13 秒 |
| 同名图像直接匹配 | 0 |

31 个 ACB 探测失败但对应 AWB 具有结果，不能将 ACB 失败直接认定为整个音频包损坏。音轨身份必须区分源音频包、ACB/AWB 文件类型和各自独立的 subsong 编号；同名、同长度或同一编号均不能单独证明音轨相同。显式选择 AWB/ACB 子音轨时不应擅自切换到另一容器相同编号。主播放器当前仍按默认音轨处理，研究窗口的试听/导出不代表完整主库已支持多音轨。

各 BGM 包实际元数据条数如下。表中为观察记录数，不是已去重歌曲数，也不是全部逐轨试听结果。

| 包组 | ACB 元数据记录 | AWB 元数据记录 | 合计 |
|---|---:|---:|---:|

| `bgm_adv` | 1 | 29 | 30 |

| `bgm_adv_2024` | 0 | 15 | 15 |

| `bgm_adv_2025` | 0 | 9 | 9 |

| `bgm_adv_202509` | 0 | 1 | 1 |

| `bgm_adv_202510` | 0 | 2 | 2 |

| `bgm_adv_202512` | 0 | 1 | 1 |

| `bgm_adv_202601` | 0 | 3 | 3 |

| `bgm_adv_202601_2` | 0 | 1 | 1 |

| `bgm_adv_202603` | 0 | 1 | 1 |

| `bgm_adv_s01_01020000_06` | 1 | 1 | 2 |

| `bgm_adv_s01_05020000` | 2 | 0 | 2 |

| `bgm_adv_s01_07010000` | 0 | 4 | 4 |

| `bgm_adv_s01_08030000` | 2 | 0 | 2 |

| `bgm_adv_s02_02280000` | 1 | 0 | 1 |

| `bgm_adv_s10_30900400` | 1 | 0 | 1 |

| `bgm_adv_s20_31100600` | 0 | 1 | 1 |

| `bgm_adv_s20_32000500` | 1 | 0 | 1 |

| `bgm_adv_s41_14000000_01` | 0 | 1 | 1 |

| `bgm_adv_s42_01010200` | 1 | 0 | 1 |

| `bgm_adv_s42_01020300` | 1 | 0 | 1 |

| `bgm_adv_s42_01040200` | 3 | 0 | 3 |

| `bgm_adv_s42_01050100` | 1 | 0 | 1 |

| `bgm_adv_s42_01050200` | 2 | 0 | 2 |

| `bgm_adv_s42_01060300` | 2 | 0 | 2 |

| `bgm_adv_s42_01070300` | 1 | 0 | 1 |

| `bgm_adv_s42_01080100` | 4 | 0 | 4 |

| `bgm_adv_s42_01080200` | 1 | 0 | 1 |

| `bgm_adv_s42_01890100` | 1 | 0 | 1 |

| `bgm_adv_s43_02010000` | 3 | 0 | 3 |

| `bgm_adv_s43_02020000` | 1 | 0 | 1 |

| `bgm_adv_s43_03010000` | 2 | 0 | 2 |

| `bgm_adv_s43_03020000` | 1 | 0 | 1 |

| `bgm_adv_s43_04010000` | 2 | 0 | 2 |

| `bgm_adv_s44_01120100` | 0 | 1 | 1 |

| `bgm_adv_unit_theme` | 0 | 8 | 8 |

| `bgm_april_2026` | 0 | 1 | 1 |

| `bgm_birthday` | 0 | 1 | 1 |

| `bgm_enza` | 6 | 0 | 6 |

| `bgm_enza_2` | 0 | 1 | 1 |

| `bgm_enza_3` | 0 | 1 | 1 |

| `bgm_enza_4` | 0 | 1 | 1 |

| `bgm_enza_5` | 0 | 1 | 1 |

| `bgm_enza_6` | 0 | 2 | 2 |

| `bgm_enza_8` | 0 | 1 | 1 |

| `bgm_enza_9` | 0 | 20 | 20 |

| `bgm_gasha` | 0 | 4 | 4 |

| `bgm_gasha2` | 6 | 1 | 7 |

| `bgm_home` | 1 | 18 | 19 |

| `bgm_live` | 0 | 2 | 2 |

| `bgm_live_technical` | 0 | 1 | 1 |

| `bgm_photo` | 0 | 1 | 1 |

| `bgm_produce` | 0 | 20 | 20 |

| `bgm_s10_30100900_1` | 2 | 0 | 2 |

| `bgm_s10_31101000` | 1 | 0 | 1 |

| `bgm_s10_32701000` | 1 | 0 | 1 |

| `bgm_s42_01040300` | 1 | 0 | 1 |

| `bgm_s42_01080300` | 2 | 0 | 2 |

| `bgm_s42_01210100` | 1 | 0 | 1 |

| `bgm_s42_01220100` | 2 | 0 | 2 |

| `bgm_s42_01230100` | 0 | 3 | 3 |

| `bgm_s42_01250100` | 1 | 0 | 1 |

| `bgm_s42_01260102` | 3 | 0 | 3 |

| `bgm_s42_01270100` | 3 | 0 | 3 |

| `bgm_s42_01890300` | 2 | 0 | 2 |

| `bgm_s43_02030000` | 4 | 0 | 4 |

| `bgm_s43_overlh` | 3 | 0 | 3 |

| `bgm_s44_01140199` | 2 | 0 | 2 |

| `bgm_shinycompetition` | 0 | 1 | 1 |

| `bgm_shinyrunway2025` | 1 | 0 | 1 |

| `bgm_stream` | 0 | 1 | 1 |

| `bgm_valentine_whiteday` | 0 | 1 | 1 |

### 42.3 候选资源下载与实际导出

增强研究窗口按原索引规划28个候选资源。用户实际提供候选报告、图像预览以及导出的 UnityFS Bundle。以下根据报告逐项列出原资源名称、索引大小、文件标识与结果，不把图像资源名称视为正式封面映射。

| 原资源名称 | 索引字节数 | 文件标识 | 报告状态 |
|---|---:|---|---|

| `cl7ng5i/music_type_icon_71.png` | 9,688 | `BW52R3HLTMNXQ546SAP34IT7SE` | `exported_for_inspection` |

| `cl7ng5i/music_type_icon_gray_2.png` | 8,853 | `6AJMK7N4DRQM4TOJEJN42G526Y` | `exported_for_inspection` |

| `cl7ng5i/music_type_icon_gray_3.png` | 9,300 | `T7KWPU3CXMBDMZDJE2OUZ7PGYE` | `exported_for_inspection` |

| `cl7ng5i/music_type_icon_gray_4.png` | 7,051 | `XQ2W4LO3AMG2VQRSWQ2HW2EU3I` | `exported_for_inspection` |

| `cl7ng5i/music_type_icon_gray_5.png` | 8,954 | `5OTWZ5YCUQ7F6EGFXMRPJ7MV5A` | `exported_for_inspection` |

| `cl7ng5i/music_type_icon_gray_6.png` | 8,038 | `RCTD7SPAVSD3UGA7XHWBCFDUQQ` | `exported_for_inspection` |

| `cl7ng5i/music_type_icon_gray_7.png` | 9,128 | `62SLFW4NT5LRUZWDSWSHDP3RIA` | `exported_for_inspection` |

| `cl7ng5i/music_type_icon_gray_8.png` | 9,498 | `HDG42OFY6AG7LBXBSF2OIZW36A` | `exported_for_inspection` |

| `cl7ng5i/music_type_icon_gray_9.png` | 8,837 | `JWXBSJNF6IWHBW6FF5VNQ7AAWI` | `exported_for_inspection` |

| `music_jacket_shinyrunway.png` | 206,514 | `XCVBYXF6TPLBP22N23BBYA7IYM` | `exported_for_inspection` |

| `music_type_icon_1.png` | 10,170 | `YVXUWVESCTIZJGWZ424MX2QTXY` | `exported_for_inspection` |

| `music_type_icon_100.png` | 10,345 | `KGTOSCLRF5OOHCWDQ5WMHCPKI4` | `exported_for_inspection` |

| `music_type_icon_2.png` | 10,434 | `FKLEAFOHU3EYGKWSSSIATCF72Q` | `exported_for_inspection` |

| `music_type_icon_3.png` | 10,320 | `KGMHO7CDEYQUOM52FD4APOICPM` | `exported_for_inspection` |

| `music_type_icon_30.png` | 10,341 | `VTNN2N755QIRVB3HVK3UWU6WWE` | `exported_for_inspection` |

| `music_type_icon_4.png` | 8,252 | `BBO7WPA4R6L5YLFYIOXJRKQS5Q` | `exported_for_inspection` |

| `music_type_icon_5.png` | 9,926 | `FZHOZL7KB2AB4NWHWDQ6UQ3AHE` | `exported_for_inspection` |

| `music_type_icon_50.png` | 10,713 | `HH7JZ73R3YKHRPPAAFLHX4GXZQ` | `exported_for_inspection` |

| `music_type_icon_6.png` | 8,996 | `FTIOU4WVNSFPNHCOHE57Z5BE5U` | `exported_for_inspection` |

| `music_type_icon_7.png` | 10,278 | `27ISFRRXBZYHEHUOD6EQOA3N6I` | `exported_for_inspection` |

| `music_type_icon_8.png` | 10,752 | `GSPRYIOX42NYKPHNLD22Q45A5Q` | `exported_for_inspection` |

| `music_type_icon_9.png` | 9,635 | `KZKCUZ4KV3VSPZG3ZN7VHSJJF4` | `exported_for_inspection` |

| `music_type_icon_shinyrunway.png` | 7,695 | `PHAJTGIEHRVTEA5JT6OHETHWUQ` | `exported_for_inspection` |

| `musicselection.spriteatlas` | 5,275,885 | `6W3ZADFMMMGJAHUWXJV723KTV4` | `exported_for_inspection` |

| `runwaybgmsettingpopupview.prefab` | 18,311 | `Q6PN7QTEIIOKPXNHBC7IUMUX6M` | `exported_for_inspection` |

| `wmoezea/ico_bgmsetting.png` | 6,946 | `7YPMDOYHGLQXQCAJB2ZXUYHCJI` | `exported_for_inspection` |

| `localizetext.bytes` | 1,906,492 | `3LYZ63EHARENRZTEWKXHGPZDNQ` | `located_raw_not_decoded` |

| `masterdata.bytes` | 1,047,983 | `GLU2VKXDMLCHYRGHLCFLUPSU4E` | `located_raw_not_decoded` |

候选总大小 8,669,335 字节。报告状态 complete；26 项导出供检查，2 项为原始主数据定位/导出，不代表已经解码。此前图集研究报告记录：24 张 PNG（22 张 100×100 音乐类型图标、1 张 80×80 BGM 设置图标、1 张 720×720 SHINY RUNWAY 原版封面）、26 个 UnityFS Bundle。导出的 Bundle 比索引资源少4字节，具体前缀语义未在该报告证实。不得用这一观察替代所有资源的通用解包规则。

### 42.4 MusicSelection 图集和界面 Prefab 的真实线索

`musicselection.spriteatlas` 对应文件标识 `6W3ZADFMMMGJAHUWXJV723KTV4`；既有研究报告记录 Unity 6000.1.16f1、UnityFS v8、145 个序列化对象（71 Texture2D、72 Sprite、1 SpriteAtlas、1 AssetBundle），图集包含86个打包名称和86条渲染映射。四个同名纹理实际提取结果：

| 纹理 | 尺寸 | 结果 |
|---|---|---|
| `img_noImage_inFrame` | 16×16 | 界面图元，非封面 |
| `img_noImage_base` | 16×480 | 窄条底图，非封面 |
| `base_cdJacket` | 168×168 | 界面底图，非完整封面 |
| `deco_cdJacketUnderline` | 640×33 | 封面下方装饰 |

`runwaybgmsettingpopupview.prefab` 对应文件标识 `Q6PN7QTEIIOKPXNHBC7IUMUX6M`；既有报告解析254个对象，发现 RunwayBgmCell 的 `jacketIcon` 是 RawImage，`m_Texture` 的 FileID 和 PathID 均为0，未在 Prefab 绑定具体纹理。这支持运行时填充研究方向，不足以证明游戏有通用 BGM 封面。

### 42.5 当前结论及回退

Gakumas 原版 BGM 公共封面机制不能直接应用到 SCSP。SCSP 当前没有发现适用于全部 BGM 的确定原版公共封面，SHINY RUNWAY 图像不能无依据地赋给所有 BGM。保留原播放器 PublicBgmCover 的占位行为和 V0.4.2.4.1-dev 稳定播放回退。研究窗口是独立验证工具，下一阶段需要通过主数据与资源关联继续探索；不声称完成所有 BGM 原名、音轨去重及正式封面关联。

## 第43章：Master Data / Localize Text / RUNWAY 研究与独立工具决策

### 43.1 原始数据来源和研究链路

V0.4.2.5.1-dev 的增强研究工具将候选中的两份类型66数据导出供进一步研究。文件来源是资源索引指向的原始数据，而非预先生成的歌曲名称表。`master-raw.zip`、`candidate_report.json`、`scsp-index.json` 和旧 `song-names.json` 为此前研究的输入。以下数据来自本次重新阅读的 `SCSP_Master_Data_Research_20006550/研究报告.md` 及 CSV；未重新执行主数据解码，也未完整反序列化全部 Master Data。

| 文件 | 索引原始大小 | 此前解码后大小 | 文件标识 |
|---|---:|---:|---|
| masterdata.bytes | 1,047,983 | 4,016,657 | `GLU2VKXDMLCHYRGHLCFLUPSU4E` |
| localizetext.bytes | 1,906,492 | 9,027,694 | `3LYZ63EHARENRZTEWKXHGPZDNQ` |

参考 SCSP-Resource-Downloader V0.1.6 的 `scsp_download.py`、`build_song_names.py`，保留原始来源与许可证说明：https://github.com/patchouliwxy/SCSP-Resource-Downloader 。研究报告记录 ZIP CRC、原始大小及文件标识复算通过，但没有权威内容哈希校验。

### 43.2 已有研究成果及限制

- Localize Text：5,759 张表，145,671 条记录。
- MstSong 有限身份提取：193 个歌曲代码，192 个有本地化名称，未匹配 `175_hnotri`。
- 生成的192项名称、作者/演唱者相关映射及读音与旧名称表一致，具体字段含义以实际 JSON 结构和研究报告为准。
- `mlRunway_BgmName` 共93条，仅 ID1 有非空文本 Shiny Runway；不能把其余92个空文本当成丢失歌曲。
- Master Data 偏移 2,797,340—2,801,342（不含终点）识别93个连续六字段记录，ID1—93对应文本表；字段语义尚未由官方类型定义验证。
- 93条音频代码全部匹配 ACB；其中 `bgm_shinyrunway2025.acb` 已计入 BGM，另外92个 `_runway.acb` 合计177,007,296字节（168.81 MiB），不在当前主播放器分类范围。
- `900_dresso.acb`（1,923,264字节）不在上述93条关联中，另行研究，不自动计入。
- 封面关联仍是候选，未实机验证游戏运行时的纹理加载；未试听所有新增音轨，不能先认定全部是伴奏或演唱。

### 43.3 RUNWAY 对照记录

以下重读 `runway_mapping.csv` 中的记录，为今后开发保留可查的音频、歌曲ID及封面候选关系。所有关联均保持原 CSV 的 `candidate_not_runtime_verified` 边界；不把映射候选写成已集成播放器或已验证官方运行时规则。

| 记录ID | 歌曲ID | 音频代码 | 名称 | 封面候选 |
|---:|---:|---|---|---|

| 1 | 0 | `bgm_ShinyRunway2025` | Shiny Runway | `music_jacket_shinyrunway.png` |

| 2 | 111 | `111_CmonJU_runway` | C’mon! Join Us | `music_jacket_111.png` |

| 3 | 113 | `113_AiView_runway` | 愛なView | `music_jacket_113.png` |

| 4 | 129 | `129_Kagaya_runway` | 輝きにかわる | `music_jacket_129.png` |

| 5 | 167 | `167_NightP_runway` | Summer Night Paradise | `music_jacket_167.png` |

| 6 | 174 | `174_CountD_runway` | カウントダウンラブ | `music_jacket_174.png` |

| 7 | 178 | `178_Border_runway` | Borderline | `music_jacket_178.png` |

| 8 | 180 | `180_KarmaD_runway` | Karma | `music_jacket_180.png` |

| 9 | 181 | `181_BlesNs_runway` | ボーダーレス・ノンストレス | `music_jacket_181.png` |

| 10 | 182 | `182_SuperD_runway` | SUPER DUPER DREAMER | `music_jacket_182.png` |

| 11 | 184 | `184_RingRR_runway` | Ring Ring Ringの魔法 | `music_jacket_184.png` |

| 12 | 185 | `185_SankaF_runway` | 散花-sanka- | `music_jacket_185.png` |

| 13 | 3 | `003_Hikari_runway` | ヒカリのdestination | `music_jacket_3.png` |

| 14 | 144 | `144_KoiKyn_runway` | KoiKyun！ | `music_jacket_144.png` |

| 15 | 105 | `105_Makura_runway` | 枕木の歌 | `music_jacket_105.png` |

| 16 | 4 | `004_BabelC_runway` | バベルシティ・グレイス | `music_jacket_4.png` |

| 17 | 82 | `082_Jyunpk_runway` | 純白トロイメライ | `music_jacket_82.png` |

| 18 | 126 | `126_LastPR_runway` | THE LAST PRIDE | `music_jacket_126.png` |

| 19 | 2 | `002_YumeAS_runway` | 夢咲きAfter school | `music_jacket_2.png` |

| 20 | 123 | `123_KaitoV_runway` | 快盗Vを見逃すな | `music_jacket_123.png` |

| 21 | 168 | `168_Kpdexe_runway` | キラピコ.exe | `music_jacket_168.png` |

| 22 | 8 | `008_Alstro_runway` | アルストロメリア | `music_jacket_8.png` |

| 23 | 95 | `095_Giveme_runway` | Give me some more... | `music_jacket_95.png` |

| 24 | 110 | `110_Mellow_runway` | mellow mellow | `music_jacket_110.png` |

| 25 | 9 | `009_Wanddc_runway` | Wandering Dream Chaser | `music_jacket_9.png` |

| 26 | 85 | `085_TimeSS_runway` | Timeless Shooting Star | `music_jacket_85.png` |

| 27 | 109 | `109_Linkss_runway` | LINKs | `music_jacket_109.png` |

| 28 | 7 | `007_ItuBok_runway` | いつだって僕らは | `music_jacket_7.png` |

| 29 | 100 | `100_NoctAZ_runway` | 青空 | `music_jacket_100.png` |

| 30 | 119 | `119_Reflec_runway` | Reflection | `music_jacket_119.png` |

| 31 | 10 | `010_Omygod_runway` | OH MY GOD | `music_jacket_10.png` |

| 32 | 98 | `098_Fnable_runway` | Fashionable | `music_jacket_98.png` |

| 33 | 104 | `104_Happie_runway` | Happier | `music_jacket_104.png` |

| 34 | 40 | `040_Aprior_runway` | 無自覚アプリオリ | `music_jacket_40.png` |

| 35 | 101 | `101_HanaMK_runway` | ハナムケのハナタバ | `music_jacket_101.png` |

| 36 | 173 | `173_Aiknow_runway` | アイノウ | `music_jacket_173.png` |

| 37 | 146 | `146_Voyger_runway` | VOY@GER | `music_jacket_146.png` |

| 38 | 189 | `189_TokyoG_runway` | Tokyo自由系*ガール | `music_jacket_189.png` |

| 39 | 26 | `026_TwinkW_runway` | Twinkle way | `music_jacket_26.png` |

| 40 | 122 | `122_Shower_runway` | Shower of light | `music_jacket_122.png` |

| 41 | 147 | `147_QueenP_runway` | QUEEN OF THE PIRATES | `music_jacket_147.png` |

| 42 | 12 | `012_NeoTeF_runway` | NEO THEORY FANTASY | `music_jacket_12.png` |

| 43 | 55 | `055_AbyssC_runway` | abyss of conflict | `music_jacket_55.png` |

| 44 | 71 | `071_TaiyoK_runway` | 太陽キッス | `music_jacket_71.png` |

| 45 | 14 | `014_BeachB_runway` | ビーチブレイバー | `music_jacket_14.png` |

| 46 | 96 | `096_Hadasi_runway` | 裸足じゃイラレナイ | `music_jacket_96.png` |

| 47 | 172 | `172_SleepN_runway` | Sleepless Nights | `music_jacket_172.png` |

| 48 | 15 | `015_Bloomy_runway` | Bloomy! | `music_jacket_15.png` |

| 49 | 57 | `057_Pastel_runway` | パステルカラー パスカラカラー | `music_jacket_57.png` |

| 50 | 143 | `143_Future_runway` | Future Transit | `music_jacket_143.png` |

| 51 | 58 | `058_TracDF_runway` | Tracing Defender | `music_jacket_58.png` |

| 52 | 13 | `013_HideAt_runway` | Hide & Attack | `music_jacket_13.png` |

| 53 | 145 | `145_Itoshi_runway` | 愛しき日々 | `music_jacket_145.png` |

| 54 | 86 | `086_Asphal_runway` | アスファルトを鳴らして | `music_jacket_86.png` |

| 55 | 53 | `053_CatchB_runway` | Catch the Breeze | `music_jacket_53.png` |

| 56 | 142 | `142_Fading_runway` | Fading Stars | `music_jacket_142.png` |

| 57 | 121 | `121_ForbiP_runway` | Forbidden Paradise | `music_jacket_121.png` |

| 58 | 75 | `075_FlyFly_runway` | Fly and Fly | `music_jacket_75.png` |

| 59 | 149 | `149_CleanC_runway` | Clean.Clean up | `music_jacket_149.png` |

| 60 | 132 | `132_MeiMei_runway` | 泥濘鳴鳴 | `music_jacket_132.png` |

| 61 | 116 | `116_HeadsT_runway` | Heads or Tails？ | `music_jacket_116.png` |

| 62 | 118 | `118_Summer_runway` | サマーサマーオーシャンパーリィバケーション | `music_jacket_118.png` |

| 63 | 210 | `210_Utakat_runway` | 泡沫に染まる | `music_jacket_210.png` |

| 64 | 170 | `170_IneedY_runway` | アイ NEED YOU（FOR WONDERFUL STORY） | `music_jacket_170.png` |

| 65 | 24 | `024_Aritta_runway` | ありったけの輝きで | `music_jacket_24.png` |

| 66 | 34 | `034_SlowMo_runway` | スローモーション | `music_jacket_34.png` |

| 67 | 52 | `052_HareBR_runway` | HAREBARE!! | `music_jacket_52.png` |

| 68 | 46 | `046_AppoSG_runway` | アポイント・シグナル | `music_jacket_46.png` |

| 69 | 50 | `050_Dareso_runway` | 誰ソ彼アイデンティティー | `music_jacket_50.png` |

| 70 | 28 | `028_SenAri_runway` | 千夜アリア | `music_jacket_28.png` |

| 71 | 33 | `033_PlasUm_runway` | プラスチック・アンブレラ | `music_jacket_33.png` |

| 72 | 39 | `039_YukiTK_runway` | 雪・月・風・花 | `music_jacket_39.png` |

| 73 | 45 | `045_HanaBD_runway` | ハナマルバッジ | `music_jacket_45.png` |

| 74 | 35 | `035_ChocoD_runway` | チョコデート・サンデー | `music_jacket_35.png` |

| 75 | 32 | `032_KjunBL_runway` | 過純性ブリーチ | `music_jacket_32.png` |

| 76 | 21 | `021_TokosN_runway` | 常咲の庭 | `music_jacket_21.png` |

| 77 | 43 | `043_DamasC_runway` | Damascus Cocktail | `music_jacket_43.png` |

| 78 | 44 | `044_SweetM_runway` | Sweet Memories | `music_jacket_44.png` |

| 79 | 30 | `030_MataAS_runway` | また明日 | `music_jacket_30.png` |

| 80 | 22 | `022_Darlin_runway` | Darling you! | `music_jacket_22.png` |

| 81 | 38 | `038_HoshiM_runway` | 星をめざして | `music_jacket_38.png` |

| 82 | 19 | `019_FuySOS_runway` | SOS | `music_jacket_19.png` |

| 83 | 51 | `051_GoingM_runway` | Going my way | `music_jacket_51.png` |

| 84 | 47 | `047_Static_runway` | statice | `music_jacket_47.png` |

| 85 | 29 | `029_Yumemi_runway` | 夢見鳥 | `music_jacket_29.png` |

| 86 | 23 | `023_Watasi_runway` | わたしの主人公はわたしだから！ | `music_jacket_23.png` |

| 87 | 49 | `049_Aozora_runway` | あおぞらサイダー | `music_jacket_49.png` |

| 88 | 102 | `102_FairyG_runway` | フェアリー・ガール | `music_jacket_102.png` |

| 89 | 103 | `103_Lookup_runway` | Look up to the sky | `music_jacket_103.png` |

| 90 | 48 | `048_Kamism_runway` | 神様は死んだ、って | `music_jacket_48.png` |

| 91 | 124 | `124_MukuHN_runway` | 無垢 | `music_jacket_124.png` |

| 92 | 139 | `139_YumeCV_runway` | 夢模様キャンバス | `music_jacket_139.png` |

| 93 | 11 | `011_Wcango_runway` | We can go now! | `music_jacket_11.png` |

### 43.4 姊妹项目职责决定与用户实机反馈

用户明确决定不把主数据解码、歌曲名称表生成等功能集成进 SCSP Resource Indexer，而独立开发 SCSP Master Data Extractor。三项目职责：

| 项目 | 职责 |
|---|---|
| SCSP Resource Indexer | 获取 Resource Index、资源名称、文件标识、版本及资源定位元数据 |
| SCSP Master Data Extractor | 获取、解码、解析 Master Data 与 Localize Text，生成歌曲名称、RUNWAY等数据产物 |
| SCSP Music Player | 消费索引及 JSON，负责音乐定位、播放、封面、分类、导出和定向下载 |

2026-12-02 用户确认 SCSP Music Player 已能使用独立 Extractor 生成的 `song-names.json`，获取名称表不再必须运行 SCSP-Resource-Downloader。此为跨项目兼容性用户实机反馈，未指定逐首复验范围、未确认全部歌曲名称或 RUNWAY 已经集成。后续继续通过 JSON 交换数据，不为播放器重写主数据引擎，也不把 Extractor 功能并回索引器。

### 43.5 下一阶段候选路线（非已发布功能）

将 BGM 的237条观察记录与原192歌曲、64伴奏及92个尚未纳入的 RUNWAY 资源结合，得到585条候选展示记录（非去重后的实际歌曲总数，也不含未关联的900_dresso）。是否全部纳入、分类文字、原版封面、音轨身份及下载范围仍需实现与实机复核。V0.4.2.6-dev 是建议的新功能版本号，尚未制作。当前版本仍是 V0.4.2.5.1-dev。

## 第44章：2026-12-03 定向下载故障专项研究与最终归因

### 44.1 时间线与用户反馈

2026-12-02 凌晨约05:00，用户报告原下载环境正常。2026-12-03 凌晨两个 Music Player 突然出现下载故障。SCSP Music Player V0.4.2.5.1-dev 日志：游戏2.20.0、资源20006550、4并发、192个待下载文件，首个失败 `003_hikari.acb` 文件大小不符，成功0、失败1、未处理191。未处理的文件不能计作下载失败。

| 排查方法 | 用户反馈 |
|---|---|
| V0.4.2.5.1-dev 四并发 | 失败 |
| 同版单并发 | 失败 |
| V0.4.2.3-dev 已验证稳定版本、相同索引 | 失败 |
| 重新获取官方资源索引 | 失败 |
| 日本节点、系统代理+TUN | 失败 |

因此不应首先回退新版本、降低并发或取消校验。旧版、单线程、新索引均未解决；不能完全排除共享传输实现的兼容性问题。

### 44.2 独立诊断工具的制作与实机结果

制作 Music Player Download Diagnostic Tool V0.1.0-dev；独立 GUI、单文件、urllib/http.client/curl 对照、HTTP 响应头、大小、文件签名、哈希及保留失败样本；不修改两个播放器。不自动绕过服务器拒绝或关闭 TLS 证书验证。2026-12-03 03:22:50 +08:00 用户在日本节点+TUN 环境实机运行并上传 `diagnostic_report.json`。Windows 10 build19045、Python3.14.10。显式代理 `127.0.0.1:7897`，http.client 因显式代理存在被跳过，非测试失败。两个文件均 HTTP200，Content-Length 与索引一致，文件头是真实 ACB/MP3 而不是 HTML 页面。

| 游戏 / 客户端 | 预期字节 | 实收字节 | 差值 | 秒 | 结果 |
|---|---:|---:|---:|---:|---|

| SCSP / urllib | 2,037,760 | 1,998,848 | -38,912 | 0.946 | 接收未完整（查看异常、限额或超时） |

| SCSP / http.client | 2,037,760 | — | — | — | 跳过（存在显式HTTPS代理） |

| SCSP / curl | 2,037,760 | 2,037,760 | 0 | 0.822 | 通过（无索引哈希时仅大小和文件头） |

| Gakumas / urllib | 2,462,829 | 2,336,752 | -126,077 | 0.897 | 接收未完整（查看异常、限额或超时） |

| Gakumas / http.client | 2,462,829 | — | — | — | 跳过（存在显式HTTPS代理） |

| Gakumas / curl | 2,462,829 | 2,462,829 | 0 | 0.763 | 通过（大小、文件头及哈希） |

SCSP 文件 `003_hikari.acb`，预期2,037,760字节；urllib 缺38,912字节，curl完整，文件头 `40 55 54 46`（@UTF），curl MD5 与响应 ETag 文本一致，但索引没有提供权威内容哈希，所以只能说本次工具规定的大小与文件头校验通过。

Gakumas 文件 `sud_music_general_all-001-amao_game.mp3`，预期2,462,829字节；urllib 缺126,077字节，curl完整，`49 44 33`（ID3）头，curl MD5 `f839d6b8292f76ec2486709c1d949b4b` 与索引完全一致。不能从两个请求推断全量下载速度或全部文件都通过。两次 urllib 失败均不足1秒，不像普通20秒连接超时；具体提前结束的底层原因没有证实。

### 44.3 当前播放器源码核查（本次静态读取）

`engine/download_transport.py` 的 `create_transport(base)` 读取 `urllib.request.getproxies()`；只要 `http/https/all` 存在代理设置就返回 ProxyTransport，否则 DirectTransport（http.client.HTTPSConnection）。ProxyTransport 复用 opener 对象、NoRedirect，DirectTransport 固定 HTTPS 同源/路径、拒绝非200响应、每 worker 复用连接。此处选择依据是有效显式代理配置，不是 TUN 开关本身。

`engine/target_download.py` 的 `stream_publish`（本次源码第197行起）读取 `read1` 优先，否则 `read`，每次最多128 KiB，写独立 `.part` 文件。若返回空数据则退出循环，若累计字节与索引 size 不符抛出 `ValueError('文件大小不符')`，之后才校验资源头与可用 SHA-256；通过后发布文件，finally 清理临时文件。大小错误不属于此函数网络异常重试分支。该保护阻止把短文件交给播放器，不应为了恢复下载而关闭。若未来有证据需改传输方式，应保持原校验、取消、目录保护、限流与无覆盖机制。

此前 SCSP Master Data Extractor V0.2.1-dev 静态审查记录未发现修改系统代理、PATH、注册表、DNS 或全局 Python 配置的代码；独立 `.venv`、BAT `setlocal`，下载传输模块源自 Music Player，独立运行。不能从共享代码推断共享进程或系统污染。该检查不是本次重新执行安装脚本。

### 44.4 最终跨机场与代理模式实机对照

| 日期 / 网络环境 | SCSP Music Player | Gakumas Resource Indexer |
|---|---|---|
| 12-02 机场A台湾、日本 / 系统代理 | 正常 | 正常 |
| 12-03 机场A台湾、日本 / 系统代理 | 失败 | 失败 |
| 12-03 机场A台湾、日本 / 系统代理+TUN | 失败 | 失败 |
| 12-03 机场A台湾、日本 / 仅TUN | 正常 | 失败 |
| 12-03 机场B美国 / 系统代理 | 正常 | 正常 |

注意：此表第二列工具为 SCSP Music Player，第三列为用户实际指名的 Gakumas **Resource Indexer**；与前面诊断报告的 Gakumas **Music Player** 不同，不可混写。2026-12-03 04:02 用户进一步确认完全关闭代理工具后下载均正常；未单独报告全部具体文件、工具版本及数量，不能扩大为全量下载验收。

### 44.5 结论及处理决定

机场A节点、线路或代理与特定HTTP客户端的传输兼容性为高度怀疑对象。关闭代理后恢复、机场B正常、同环境curl能获取完整资源，均不支持游戏CDN整体失效或软件新版本回归是主要原因的解释。机场A具体故障根因（服务端、内核、线路、连接关闭等）未证实，不把 urllib 库本身写成已经确定的缺陷。不认定 SCSP Master Data Extractor 制造此次故障。

结束专项排查，继续原开发计划。保留现有下载引擎、四并发及全部文件完整性校验，不发布仅针对本事件的修复版本；保留独立诊断工具，curl 作为未来可选增强。仅TUN是否切换到 DirectTransport 取决于是否仍存在显式代理；未通过新的诊断日志确认，作为源码支持的解释而非已测事实。

## 第45章：当前技术基线、证据索引及后续档案维护规则

### 45.1 当前版本与回退基线

| 范围 | 基线 / 状态 |
|---|---|
| 最新源码开发版 | V0.4.2.5.1-dev（BGM 原版资源研究增强版） |
| 窗口与程序集 | csproj TargetFramework=net9.0-windows，Version=0.4.2.5，InformationalVersion=0.4.2.5.1-dev |
| C# 依赖（实际 csproj） | NAudio 2.2.1；AssetsTools.NET 3.0.5；AssetsTools.NET.Texture 3.0.2 |
| 原生封面回退 | V0.3.0-dev |
| 平滑滚动回退 | V0.3.6-dev |
| 定向下载实机基线 | V0.4.2.3-dev，554文件全量已验 |
| 稳定播放基线 | V0.4.2.4.1-dev |
| BGM研究回退 | V0.4.2.5-dev |
| 内置解码器 | 官方 vgmstream r2168 Windows x64；继续保留来源与许可 |
| 歌曲名称表 | 用户确认可消费独立 Extractor 生成的 JSON |
| BGM正式封面 / 全量音轨 / RUNWAY | 仍属研究与后续开发，未宣称完成 |
| 本次变更 | 仅追加永久档案，无代码或软件版本变化 |

### 45.2 本次补记依据的现有文件

以下 SHA-256 为本次直接读取工作区现有文件计算值，不是官方发布哈希；报告与源码 ZIP 可用于后续核对，原始游戏资源、用户本地路径与代理凭据不纳入新档案。

- `BGM_research.json`：201,827 字节，SHA-256 `df9843d398c069a027ababff48abfb4d3688b51768b4937b0fe5a710ca701073`。

- `BGM_research.md`：12,847 字节，SHA-256 `a904a1369bfeab424d34d0786630ee4050b287226a9b7a03709b24e9f474f8b8`。

- `candidate_report.json`：112,770 字节，SHA-256 `a05459de6559db617d1499ee087538feda849619c2903e26415b7f6c63b42ff2`。

- `SCSP_BGM_Atlas_Inspection/研究结果.md`：2,495 字节，SHA-256 `6babc13752b71882c3cb0a25ec661fc7567a1192dcc958a3204c4f18ebd44930`。

- `SCSP_Master_Data_Research_20006550/研究报告.md`：1,881 字节，SHA-256 `d409e5763238a4077ccd8ae91f6035ea325fd5922e07098ff0f356c0f80504a6`。

- `SCSP_Master_Data_Research_20006550/runway_mapping.csv`：18,175 字节，SHA-256 `92ec143d3e6bd650bc78ccfec2b98a91bba07f0c903e46dc9c1d92e4a5e6bd0f`。

- `SCSP_Master_Data_Research_20006550/song-names.json`：34,466 字节，SHA-256 `6e3d4c97731d0aa6a017f9997ffd96bee18f8a172ca641e05062e8c44cbdf15e`。

- `diagnostic_report.json`：10,661 字节，SHA-256 `7d1454ab380483c4c423925d0ae6642c7b4e18c380e435db4807c8b7b610ad08`。

### 45.3 后续版本永久开发档案验收规则

1. 继承上一版完整 `DEVELOPMENT_HISTORY_zh-CN.md`；比较旧文档字节前缀，不删改、覆盖或重写原历史。
2. 每版至少独立记录：开发背景、用户明确需求、版本基线与回退、参考项目与具体源码及许可、方案比较与技术决策、实际新增/修改/删除文件、核心算法和数据格式、异常行为、兼容性与资源保护、完整验证范围、用户实机反馈、已知限制、后续待办。
3. 重大研究（即使未发布播放器新版本）另设专题：原始输入、游戏/资源版本、证据文件及可用哈希、真实研究成果、失败尝试、未确认假设、最终决策、跨项目接口；不能只把成功结果写进短更新日志。
4. 明确区分静态检查、自动化模拟、真实索引离线规划、实际联网、Windows 编译、实机 GUI、实际声音/纹理解码和用户确认。没有执行的测试明确标注未验证；修订旧结论用追加的订正说明。
5. 为避免首页/目录再次停留在旧版本，新版在档案追加当前导航；需要整理历史正文时，另提供独立索引或阅读版，不擅自改变原永久档案字节。README 首页应明确当前开发版，SOURCE_NOTES 与 VALIDATION 的最新部分优先显示，并保留历史。
6. 打包前核查四份文档、版本信息、原档案字节前缀、新增章节、许可证、真实 ZIP 文件清单和 SHA-256；不将私有索引、游戏音频、个人配置或开发缓存混入公开源码。
7. 下次实际制作新版时以本补记后的档案为继承基线。若补记文件与用户手中后续版本发生分歧，先核对两者再合并，避免覆盖用户新增记录。

本次档案审计及补记完毕；不发布新软件版本。原文的旧目录、时间线、章节标题与历史判断均保留，补充内容以明确日期和证据边界为准。

---

## 第46章：2026-12-06 同版本 20006600 跨项目数据兼容性专项核查

### 46.1 开发动机与用户决策
- 用户要求恢复 SCSP Music Player 新版本开发，并明确先核对 Master Data Extractor 最新成果和资源版本。研究阶段确认继续使用独立 Resource Indexer 获取索引、独立 Extractor 解析主数据、播放器消费 JSON 的分工，不能将 Extractor 本体或主数据解密器合并到播放器。
- 本轮接受用户提供的 V0.4.2.5.1-dev(3).zip、scsp-index(2).json、20261206_013219.zip；历史开发档案由当前工作区找回，不要求用户重新上传。
- 前期 20006550 的 BGM / RUNWAY 研究是技术继承依据，但新版资源标识不能凭名称或数字版本直接复用。完整资源版本串、索引原始字节哈希及各资源文件标识应分别验证。

### 46.2 实际输入与证据指纹
| 输入 | SHA-256 |
|---|---|
| V0.4.2.5.1-dev(3).zip | `4f1e78d8ce96bff7ae7e5dc7b9d2a8a5cdc66b735e3dbe1f90bf6d12712ceb1d` |
| scsp-index(2).json | `788b75236734765c5b029eb926a9fc7a81477df908016558eb98104028d0cded` |
| 20261206_013219.zip | `eb664db54d7e4d3237c13d9f3fa6c104a3ce53c022a15f0f042c85a04e6ed1ed` |
| BGM_research.json | `df9843d398c069a027ababff48abfb4d3688b51768b4937b0fe5a710ca701073` |
| 第41—45章补记版永久档案 | `08ca2cd0bac0633569381e505da497df774023eae4cc62debb615ccc5d418ea1` |

- 游戏 2.20.0，完整资源版本 `20006600@cvylmmLAvxVozqD8Vb6jQWo=`，195513 个索引条目。
- Extractor 导出 manifest 的 parserVersion 为 V0.3.3-dev，index_sha256 与本次输入实际 SHA-256 相同。extraction-report.json 记录 Windows-10-10.0.19045-SP0 / Python 3.14.10、PASS_STRUCTURAL_SAMPLE、183 表 / 106708 记录、5776 本地化表 / 146071 文本、194 歌曲身份 / 193 已本地化歌曲、93 RUNWAY 记录 / 92 原曲关联；不推断全部运行时语义已证实。
- 不使用早期 20006500 的 Downloader 歌曲名称表充当新版数据。播放器已有 song-names.json 字段协议无需重写；新版 188_zinrai 和 192_zinr2d 的标题差异以前次核查为依据，本轮真实索引回归另验证 193 个歌曲与 64 个伴奏的名称匹配。
- RUNWAY 特殊主题 bgm_shinyrunway2025 不重复加入 RUNWAY 原曲分类；900_dresso.acb 没有同版映射证据，不强行收录。封面是候选关联，而不是已证实游戏实际 UI 使用方式。

### 46.3 数据兼容性策略
- 普通名称表维持原先同游戏版本下按代码与 ID 匹配、资源版本不同提示的策略。RUNWAY 映射涉及实际文件标识，必须完整 game_version/resource_version 一致。
- RUNWAY 每条映射逐项校验 record_id、song_id、audio_code、audio_resource、audio_file、audio_bytes、cover_candidate、cover_file。名称精确关联、索引唯一性、类型、大小及重新计算的资源文件标识必须一致。任一行错误时拒绝整份 RUNWAY 映射，不覆盖或改写来源数据。
- BGM 元数据使用每个包全部 ACB/AWB 的 id/name/type/file/size/checksum/seed/resource_type/label_crc 指纹核对；不因数字版本相同而视为数据相同。该指纹不是实际文件内容 SHA-256。只有匹配的包复用历史观测音轨；没有匹配的包保留旧按包播放候选。
- 实机提取结果 ZIP 及完整 127 MiB 级资源索引保留为用户独立研究输入，不嵌入软件包，也不要求用户再次运行 Extractor；直接导入此次已生成的 song-names.json / runway_mapping.json。

## 第47章：V0.4.2.6-dev — BGM 多音轨与 SHINY RUNWAY 音乐扩展版（2026-12-06）

### 47.1 目标、基线与范围
- 基于实际 V0.4.2.5.1-dev(3).zip 完整源码，而非新建播放器或覆盖旧版目录。版本数字 0.4.2.6，显示 V0.4.2.6-dev。
- 继承 3,252 行、45 章档案的全部 242894 字节；旧源码包中原始 2451 行亦为完整前缀。第46、47章追加，不修改旧档案首页及目录的历史字节。README、SOURCE_NOTES、VALIDATION 新增当前版本首页，保留旧文档原文。新增 CURRENT_VERSION_zh-CN.md 作为当前入口和导航。
- 保留单页虚拟化网格、平滑滚动、点击封面切换播放、循环、导入/保存歌曲清单、独立资源目录、默认 4 并发、原有 BGM 研究窗口。
- 不改网络传输机制，不以 2026-12-03 代理截断问题为理由更换 urllib、增加隐式代理或绕过 TLS 校验。该次调查已完整位于第44章。保留文件大小、签名和可用 SHA-256 校验以及已有文件拒绝覆盖规则。

### 47.2 BGM 独立音轨数据与身份设计
- `engine/bgm_observations.json` 从用户真实历史 BGM_research.json 生成紧凑观测数据，保留原资源版本、来源说明、71 包的资源指纹、每条 source/subsong/name/sample_rate/samples/total。无用户本地路径、音频、封面图像或完整索引。
- 历史观察共 237 条，其中 ACB 77 条、AWB 160 条；两种来源不能按同名或相同长度直接去重。31 个 ACB 元数据探测失败但 AWB 可探测的历史结果不凭空补造音轨。
- 每个独立播放条目的 ID 为 `<bank_code>__<acb|awb>_<四位子音轨编号>`，编号从 1 起。例如 bgm_adv__acb_0001、bgm_adv__awb_0001、bgm_adv__awb_0002。曲目标题显示原观测名称及 `[ACB #1]` / `[AWB #1]` 等明确来源标记；无名记录保留包名及编号。
- `music_extensions.py` 新增指纹与版本校验；`music_index.py` 扩展主清单，`ExactBank=True` 标记精确音轨。对 ACB 保留正确的同名 AWB 附属资源；AWB 作为主音频时 Companion/CompanionAudio 为空，prepare 直接生成 .awb。实际音频读取仍遵守原路径与资源校验。
- `Library.cs` 为 Song 记录新增默认 false 的 ExactBank，旧清单保持可读；`Audio.cs` 将精确音轨转成 `--exact-bank` 参数，`decode_bank.py` CLI 严格检查元数据、子音轨边界，不再为指定 ACB #1 自动切到 AWB #1。未指定精确音轨的旧歌曲仍保留原 ACB 优先及默认音轨 AWB 回退策略。
- 独立研究工具原调用的 allow_fallback=False 仍维持原行为；仅新版主播放器精确音轨 CLI 使用 require_metadata=True。元数据失败或编号超界在实际解码前拒绝，诊断记录保留。没有对全部真实音轨逐一重新解码，不能声称 237 条音轨全部实机通过。
- 保留原普通 BGM 公共占位图，未找到游戏原版通用 BGM 封面。若有同版 RUNWAY 映射，主题 BGM 可关联索引中的 music_jacket_shinyrunway.png 候选并交给原 C# 原生提取器。其余 BGM 不伪造官方封面。实际封面仍待视觉验收。

### 47.3 SHINY RUNWAY 接入与版本策略
- `music_extensions.validated_runway` 统一由索引引擎及下载计划调用。要求同版映射并逐项校验资源关系，不允许把 20006550 的真实文件标识直接套到 20006600。
- `music_index.build` 新增可选 runway 参数。未提供映射时保持旧分类与播放能力，索引报告提示；不一致或无效映射不展示 RUNWAY，保留普通歌曲、伴奏、BGM 的构建结果。正常映射下新增 category=runway，保留原曲官方标题和候选封面。
- `MainForm.cs` 新增“RUNWAY 映射…”按钮和 SHINY RUNWAY 筛选类别；自动查找资源索引同目录、歌曲名称表同目录的 runway_mapping.json，已显式记忆路径优先。若更换版本，请同时重新选择对应映射和名称表。设置类新增 RunwayPath，旧设置仍可加载。
- `NativeCovers.cs` 仅扩展原封面名称白名单以允许 music_jacket_shinyrunway.png，仍按现有资源类型/大小/路径/纹理匹配机制提取；其余封面解码不改。
- 索引完成显示 BGM、RUNWAY 条目数量；索引报告包含关联错误、BGM 观察匹配包数、展开音轨数等。批量导出错误报告加入歌曲 ID，便于定位具体子音轨。实际输出 WAV 及单曲循环仍走旧播放器逻辑。

### 47.4 下载计划与资源去重
- `target_download.py` 新增 runway 类别和 --runway 参数，勾选 RUNWAY 才要求同版映射。若仅选择 RUNWAY，只下载映射关联音频及同名 AWB；同时选择歌曲封面时合并对应候选封面。若同时选择 BGM、RUNWAY、封面，包含主题封面，但主题音频仍为 BGM。
- 下载窗口新增 RUNWAY 映射路径栏及 SHINY RUNWAY 类别，原索引、游戏目录、独立目录三栏仍默认空白。RUNWAY 映射可手动选择，也可用索引同目录文件或已记忆的映射。原默认歌曲与封面勾选不变，BGM、伴奏、RUNWAY 仍需主动勾选。
- 下载计划仍按实际 file 标识去重；237 音轨绝不等于 237 个下载文件。原执行线程、重试、流式写入、取消、并发、速度统计、计划指纹确认和文件保护均保持原实现；download_transport.py 逐字节不变。
- 20006600 普通四类旧范围：328 组 / 556 文件 / 1099032675 字节；加入 RUNWAY 后：420 组 / 649 文件 / 1276246485 字节，增加 92 音频组、93 文件、177213810 字节（含主题封面）。同一歌曲的封面文件只下载一次。

### 47.5 实际修改文件及继承范围
| 文件 | 修改 |
|---|---|
| engine/music_extensions.py | 新增共享 RUNWAY 校验及 BGM 历史指纹匹配 |
| engine/bgm_observations.json | 新增历史真实元数据的紧凑形式 |
| engine/music_index.py | 新增 RUNWAY 与精确子音轨清单构建 |
| engine/target_download.py | 新增类别、映射参数及计划分组；执行核心不改 |
| engine/decode_bank.py | 新增 CLI 精确音轨开关、可选元数据要求 |
| src/Library.cs、src/Audio.cs | 扩展清单模型、分类及精确音轨调用 |
| src/MainForm.cs、src/PlayerSettings.cs | 主窗口选择、类别、设置、报告提示 |
| src/NativeCovers.cs | 放宽至经映射核验的主题封面名称 |
| src/DownloadForm.cs | 新增下载类别和映射路径、完整版本提示 |
| src/SCSPMusicPlayer.csproj | 版本及观测 JSON 发布复制 |
| engine/bgm_research_gui.py、engine/bgm_enhanced_gui.py | 标题版本更新，不改研究逻辑 |
| engine/test_music_extensions.py | 新增 10 项扩展功能测试 |
| tests/test_v038_contract.py、test_v042_contract.py、test_v04241_contract.py | 更新实际版本号、类别及布局契约 |
| validation/ | 新增真实索引回归脚本、结果及测试日志 |

- 保持 vgmstream 官方 r2168 Windows x64 的13个文件全部逐字节一致，不重新下载或改造二进制。官方来源 https://github.com/vgmstream/vgmstream/releases/tag/r2168，历史官方 ZIP SHA-256 `692d45070852a35c1fa42726aa3c9de528e44eec925d37d99b1074256b99a229`，COPYING/README/USAGE 均保留。没有新增 pip 或 NuGet 依赖。
- 保持原 `Build_and_Start.bat`、`Start.bat`、`Run_SelfTest.bat`、`PortableBuildEnv.bat`、`IndexEngine.cs`、`download_transport.py`、`SongGrid.cs`、`SongGridLayout.cs`、`SmoothScroll.cs`、`PlaybackEndPolicy.cs`、`PublicBgmCover.cs`。保留原 C# 运行时及 Python 基础环境要求。

### 47.6 失败记录、修正及验证
1. 首次原 73 项 Python 测试全部通过；静态检查发现旧 `test_v038_contract.py` 固定数字版本 0.4.2.5，与新版不符。将版本契约更新至 0.4.2.6，未放松其他依赖检查。
2. 增加专项测试时出现两个问题：测试错误地假设 report.details 第一项即主题 BGM，而报告还记录未下载的普通歌曲；另一个是将元数据严格要求直接与 allow_fallback=False 绑定，改变了原独立研究工具的探测失败行为。保留首轮失败日志 `validation/first-test-attempt.log`，修正测试按 code 定位，并将 require_metadata 与 allow_fallback 分开；主播放器 CLI 精确模式明确开启两项保护，原研究工具接口不变。
3. 最终重新运行 Python 单元测试 83/83、静态/滚动契约 27/27，共 110/110；专项 19/19 是上述测试的子集，不重复计入总数。原始日志见 validation/python-tests.log 和 validation/static-tests.log。
4. 使用真实用户索引与 Extractor 实机输出 ZIP 执行 validation/check_real_index.py：完整版本串及索引哈希一致；93/93 RUNWAY 映射通过，71/71 BGM 包指纹匹配、237 观测音轨；在临时目录构造仅有尺寸/签名的稀疏占位文件，实际运行新版 build 与 plan。得到 193 + 64 + 237 + 92 = 586 个唯一 ID，349 个曲名关联（193 歌曲、64 伴奏、92 RUNWAY），350 个封面候选关联（含主题封面）。报告 details 共586条，无关联警告。420组/649文件下载计划无异常；同一占位目录再次规划显示649文件已存在。此测试仅验证索引、文件尺寸/签名、去重、清单及规划，不验证真实文件内容或解码能力。
5. 新增测试覆盖完整版本不匹配、错误资源标识、重复映射、缺少映射、主题 BGM 不重复、900_dresso 不加入、独立 AWB 请求、同名不同来源保留、指纹变化回退旧模式、精确音轨无错误回退和元数据边界。
6. 真实索引的 SHA-256 字段覆盖仍为 0/649；重新计算文件标识与索引字段不等于内容哈希。未进行 CDN 联网下载，未进行真实 vgmstream 音频解码、真实封面提取或 Windows/.NET SDK 编译。当前环境没有 Windows 及 dotnet，静态契约通过不能替代编译和运行验收。

### 47.7 真实使用与验收顺序
- 解压至新目录，不覆盖 V0.4.2.5.1-dev。使用已有 Windows 10 22H2、Python 和 .NET 9 SDK，运行 Build_and_Start.bat。官方解码器已经随源码包保留。
- 将 20261206_013219.zip 中的 song-names.json 与 runway_mapping.json 解压到独立目录，可放在 scsp-index(2).json 同目录；无需重新解析 masterdata.bytes。打开资源目录或已有独立下载目录，选择两个 JSON，然后导入 Resource Indexer 的 20006600 索引。
- 在定向下载窗口选择正确索引、现有独立目录、RUNWAY 映射及所需类别，先检查计划。全量计划中的已有文件将按原策略跳过；只补缺失资源，不写游戏目录。按用户需要勾选伴奏、BGM、RUNWAY、封面。
- 刷新列表后优先检查 193 歌曲、64 伴奏、237 BGM、92 RUNWAY 的候选数量；少量未下载或损坏文件可能使实际列表少于 586。试听 bgm_adv 的 ACB #1、AWB #1、AWB #2；检查多轨切换、导出、不自动错误回退；试听 RUNWAY 示例 111_CmonJU_runway，检查候选封面与主歌曲复用，并检查主题 BGM 不重复。
- 之后测试批量导出、循环、进度条、旧清单导入及重启设置；保留实际截图、索引报告、音频诊断及下载报告。未通过前不将本版标记为稳定版。V0.4.2.5.1-dev 为本轮源码回退基线，V0.4.2.4.1-dev 为历史实机播放回退基线，V0.4.2.3-dev 为历史实机下载性能基线。

### 47.8 后续尚未解决的事项
- 237 条是历史 ACB/AWB 可观察记录，不等同 237 首独立作品，含短片段及可能重复/变体；本轮选择完整保留，未自动删除或合并。未对变化的未来 BGM 包自动扫描全部新音轨，旧按包模式保留，必要时使用 BGM_Research 专项工具。
- RUNWAY 原曲封面仅为主数据与索引关联候选，并非游戏运行时逻辑确认；特殊主题封面实际提取待验证。普通 BGM 原版公共封面仍未知。
- 继续保持各项目独立，未来新增资源版本时使用同版本索引和 Extractor 输出，不硬编码当前歌曲数量。未制作新的 Gakumas Music Player，也未修改其代码。
- 本轮结束时状态为“源码实现 + 离线数据及单元验证通过，待 Windows 实机验收”。所有旧档案内容及失败记录保留，不重新编写历史。


## 第48章 · 2026-12-06 V0.4.2.6.1-dev BGM 封面显示优化与原版封面继续研究

### 48.1 用户反馈与范围
- 用户于本轮提供 V0.4.2.6-dev 四张定向下载截图及 MP4，并反馈目前主要问题是 BGM 没有封面。本轮直接读取截图：全部5类勾选，4并发，649文件/1,276,246,485字节（1217.12 MiB），成功649、失败0、未处理0、原有文件跳过0；SHA-256覆盖0/649，因此校验并非索引哈希全覆盖。最终平均721.9 KiB/s、28分46秒。截图证明 Windows GUI 已启动及全量下载成功，不证明每条音轨播放与导出均已验证；MP4本轮未逐帧分析。保留该网络速度原始记录，不据此判定程序性能退化；网络条件未知。
- 用户同意 V0.4.2.6.1-dev BGM 封面显示优化版，同时明确选择方案A继续寻找游戏原版 BGM 封面。不将自制图当官方封面，不更换播放或网络引擎，不新增外部依赖。保留 V0.4.2.6-dev 原始 ZIP，原永久档案3353行、47章按字节继承。
- SHINY RUNWAY 是游戏时装走秀活动，可配置模特、服装、走秀动作、姿势、灯光、镜头与BGM。公开参考：https://idolmaster-official.jp/news/01_18347 及 https://wikiwiki.jp/songforprism/イベント/Shiny%20Runway 。本地音频资源关联与实际游戏运行时编曲、封面绑定需分别验证。

### 48.2 实施细节
- `src/PublicBgmCover.cs`：仅对 Category BGM 且 Cover=null 的条目生成按 bank ID 分类的256×256 PNG，使用新缓存名 scsp_bgm_placeholder_v2_<family>.png，不复用旧公共占位图。分类是资源名称推断，不是官方音乐类别：ADV（含 sNN 叙事类命名）、HOME、PRODUCE、GASHA、ENZA、LIVE、TECHNICAL、STREAM、PHOTO、RUNWAY、COMPETITION、SEASONAL，以及 OTHER 回退。先判定 TECHNICAL 再判 LIVE；从 Id 去除 __acb_/__awb_ 子轨部分，不因显示名称变化而改变类别。同类别使用同一缓存图，不改变音轨身份、音频、子轨编号或 Evidence。已有资源封面不覆盖。图片明确标注 PLACEHOLDER / 非原版封面。此为可用性改善，不是找到官方封面的结论。
- `src/MainForm.cs` 保留先 NativeCovers.Apply 再 PublicBgmCover.Apply；传入报告路径。原版封面优先级保持不变；若提取封面复选框关闭，不执行两阶段封面处理。报告增加 bgm_generated_placeholders / bgm_resource_covers / bgm_placeholder_families 计数及逐条 cover_display_source / cover_display_family；不覆写原生提取失败或候选状态。普通 BGM 在 Python 预处理阶段的报告描述改为分类占位，数据层不生成假图。
- 窗口及两研究GUI版本更新为 V0.4.2.6.1-dev，.NET程序集四段数字版本仍为0.4.2.6，InformationalVersion为完整五段开发版本。`download_transport.py`、`target_download.py`、`decode_bank.py`、`Audio.cs`、`NativeCovers.cs`、`DownloadForm.cs`、`Library.cs`、`SongGrid.cs`、`SmoothScroll.cs`、`bgm_observations.json` 与上一版逐字节一致。13个内置vgmstream原始文件逐字节一致。

### 48.3 方案A：真实最新数据研究
- 新独立脚本 `engine/bgm_cover_audit.py` 读取 Resource Indexer 索引与用户实机 Extractor 输出ZIP（master-tables、localize-tables、runway_mapping、export-manifest）；严格比较完整版本与索引SHA-256，拒绝跨版本输入。沿用既有 BGM inspect、historical_tracks、validated_runway，不下载、不修改资源、不将图片线索自动应用给播放器。使用用户上传 scsp-index(2).json（195513项，2.20.0 / 20006600@cvylmmLAvxVozqD8Vb6jQWo=，SHA-256 788b75236734765c5b029eb926a9fc7a81477df908016558eb98104028d0cded）及 20261206_013219.zip（V0.3.3-dev）。历史71个BGM组、237条记录仍全部匹配索引。既有28项候选数量未变；额外匹配历史音轨名、包名、索引图片名及图集中内容名/地址，并搜索全部结构化主数据行的直接字符串匹配。
- 初次扩展扫描发现12个纯数字音轨名与 music_jacket_数字.png 碰撞，例如100、101。没有证据表明数字音轨名就是官方Song ID。修正筛选后全部12项标为 rejected_numeric_collisions，排除自动匹配；保留初次JSON报告。最终普通 BGM 名称级图像线索0。此规则不能排除其他间接命名、运行时或未解包资源中的封面。单独的 UI 图像名称扫描排除普通数字歌曲封面，只留下 music_jacket_shinyrunway.png；不等于穷尽所有游戏图片。
- Master Data 直接匹配仅在 RunwayBgms.CueSheet 出现1条 BGM 命名关联。93条 RunwayBgms 源表 Id/MstSongId/CueSheet 与同版本 runway_mapping 全部匹配；主题行 Id=1, MstRunwayStageId=899, MstSongId=0, CueSheet=bgm_ShinyRunway2025, Order=1, IsDefault=1（使用Extractor字段名，不冒称官方运行时绑定验证）。TitleBackgrounds 有2条，BgmCueSheetName、BgmCueName均为空，无直接BGM关联。Localize匹配表 mlLiveSetting_SoundBGM=1、mlRunway_BgmName=93、mlRunway_BgmSettingPopup=1。
- 重新从用户历史 preview.zip 读取并视觉查看 XCVBYXF6TPLBP22N23BBYA7IYM.png：720×720，紫黑背景、白字SHINY RUNWAY。最新版索引候选文件名 music_jacket_shinyrunway.png，file ID与历史一致，size=206514。旧 MusicSelection 图集与RunwayBgmCell研究已在第42章，RawImage未预绑定纹理，仍待运行时填充逻辑。主题图仅为特定主题候选，保留V0.4.2.6已实现的同版映射接入机制，不推广给普通BGM。未取得新的真实音频或图片bundle，未再次执行Unity解包或游戏运行时观察。
- 后续继续查剧情资源中的CueSheet/CueName及其场景上下文、UI运行时填充规则、可能的公共封面。场景背景不等于音乐封面，若无法证明关联则不自动使用。保留已有BGM_Research_Enhanced.bat以本地候选下载、提取和预览。

### 48.4 本轮验证与限制
- Python引擎83/83；静态检查第一次27项中1项失败，因旧测试锁定单行判断表达式，现分成两个嵌套判断。更新断言为原有语义检查并新增3项分类、缓存、来源、提取优先级与报告字段静态检查，30/30通过。保留首次失败日志；不是编译器或GUI测试。合计113项通过。
- 用真实新版JSON及临时稀疏文件（仅签名/长度占位，绝非真实音频/图片）复跑 validation/check_real_index.py，586个唯一播放ID（193/64/237/92），420组、649文件、1,276,246,485字节，已有文件跳过649，下载计划与V0.4.2.6一致。真实新版本未下载。报告 `validation/real-index-result-v04261.json`。研究报告 `validation/bgm-cover-audit-20006600.json`，初次 `validation/bgm-cover-audit-initial.json`。
- 环境没有 .NET SDK/Windows，未验证新C#实际编译或GDI+图片渲染、播放、导出、真实CDN。V0.4.2.6-dev 为本轮回退基线；用户本机请新目录解压、运行 Build_and_Start.bat、复用上一版下载资源根目录（包含 D 子目录）、选择同版名称/映射/索引、启用提取封面并刷新。核对新占位分类、主题原版候选、旧歌封面与音轨播放不变。普通BGM官方封面仍未找到，不能宣称问题已根治。


## 第49章 · 2026-12-06 V0.4.2.7-dev BGM 原版资源关联专项研究版

### 49.1 上一版实机验收及明确开发决策
- 用户提交 V0.4.2.6.1-dev 截图 `image(20261205-193052).webp`（SHA-256 92bc12fe7e9bbe6dc39c7eecb675991e1fb1c716837665b78dd94d4ac4136c29）。主窗口标题显示该版本，分类「背景音乐 / BGM」，计数237；显示 ADV、COMPETITION、STREAM、SEASONAL 分类文字占位及 PLACEHOLDER / 非原版封面标注；`bgm_ShinyRunway2025...` 显示紫黑白字 SHINY RUNWAY 主题原版候选图；下方另有歌曲「神様は死んだ、って」播放进度01:30/02:00。该截图支持启动、上述分类与主题图显示通过，不证明全部音轨、导出或所有封面类别已验收。
- 用户明确同意继续执行方案A、制作 V0.4.2.7-dev BGM 原版资源关联专项研究版；停止美化现有占位封面，以 V0.4.2.6.1-dev 作为封面显示回退基线。本版保持所有播放器功能代码，MainForm 只换标题，项目数字版本0.4.2.7，InformationalVersion 0.4.2.7-dev；已有研究GUI标题更新。原始ZIP（SHA-256 bf82ee7e8d69cbec446a04a8aeb8f976c9a62d23b757bba54fe9d7197f300ce4）及原永久档案3378行、48章完整保留。

### 49.2 同版输入、研究边界与证据链
- 直接读取用户 `scsp-index(2).json`（2.20.0 / 20006600@cvylmmLAvxVozqD8Vb6jQWo=，195513条，SHA-256 788b75236734765c5b029eb926a9fc7a81477df908016558eb98104028d0cded）、`20261206_013219.zip` 内 export-manifest、song-names、master-tables、localize-tables、runway_mapping；校验完整资源版本及索引哈希一致。沿用历史观察记录 `engine/bgm_observations.json` 71组/237条；仅接受完整银行指纹匹配。未把不同资源版本合并使用，未假称历史观察为当次真实解码。输入 ZIP 与观察文件实际 SHA-256 写入研究报告。
- 复查旧 `bgm_cover_audit.py`：前版已完成同名封面/数字碰撞/RunwayBgms/TitleBackgrounds 调查，无需重复开发。新增独立 `engine/bgm_relation_research.py`，不用改写 `PublicBgmCover.cs`；新增 `bgm_relation_gui.py`、`BGM_Relation_Research.bat` 及可选 `Setup_BGM_Relation_Research.bat`，不在主播放器中引入研究数据消费路径。
- 从同版 Master Data 的 Songs.Id/MvScene 与 song-names.json 完整代码、整数ID交叉核对，按非纯数字且有分隔边界的代码片段匹配 BGM cue 别名；显式数字前缀必须与候选歌曲ID一致。保留歧义，不使用模糊子串，不使用数字音轨名称对应数字封面。原曲音频及封面均须唯一资源名称、类型和文件标识重新计算通过。保留候选来源 bank + file + subsong + aliases；从不按同名或时长合并。
- 真实结果：68条音轨具有唯一歌曲代码候选，0条多候选，涉及39个歌曲代码，68条均有原曲封面候选。例 bgm_Utakat / bgm_Utakat_inst -> 210_utakat（泡沫に染まる）；bgm_MeiMei_inst -> 132_meimei（泥濘鳴鳴）；bgm_OverLH / inst / earphone -> 219_overlh（OVERLAY OF HOPES）；bgm_Noichi_piano -> 176_noichi（1/3）。这些是命名证据而非实际音频内容相等，更非运行时封面。任何原曲候选均 auto_apply=false、ordinary_official_cover_confirmed=false；特殊 RUNWAY 主题沿用原映射，不新增普通BGM确认封面。不同变体、短音轨及未知音轨原样保留。

### 49.3 剧情关联机制和下一阶段样本计划
- 从 bank 名识别 bgm_(adv_)?sNN_八位数字[_附加数字]，附加数字语义未知，保留，不强行视为章号。39个包命中模式，38组与 AdvInfos.Id 的完整剧情前缀及真实 root/raw 候选匹配；`bgm_s42_01260102` 未命中同编号章节及候选，保留未解决状态。`bgm_s43_overlh` 非数字剧情命名，未强配。通过 `mlADVInfo_Title_<剧情编号>` 得到章节标题（仅同编号上下文）；8组有 EpisodeZeroStories.MstAdvInfoId / ExtraStories.ScenarioId 的明确剧情引用，非音轨实际播放证据。
- 真实索引含同编号的 type65 原始 chapter bytes 192项、type66 chapter JSON 192项、type65 deps 111项、type65 storylog 111项，共606项672041字节。目录反向扫描全部 dependencies/contents/content_addresses 字段中完整音频包文件名或非纯数字音轨别名未命中（0项）；该结果不排除运行时构造、序列化字段、压缩数据或 Unity 内部对象引用。未从活动 ID 数字推断 EventSongs 的关联，也未把剧情图或场景背景当官方音乐封面。
- 首批样本选择 s42_01890300（Utakat）、s01_08030000（MeiMei/Aprior）、s01_01020000（Wcango，ACB/AWB身份必须分开）每组前两章的 chapter/deps 类型，共10文件8785字节。Utakat 编号组目前只有前两章的 deps 候选，其它两组各有4个 chapter 候选；非完整剧情、非运行时解析。首批计划为研究策略而不是官方资源映射。完整606项清单仅导出，不一键全量下载。
- GUI默认只读研究；选填含D子目录的本地资源根，使用现有 music_index.local_path/payload 和 scsp_download.decode_asset 对索引真实类型65/66文件检查与解码。先核对文件大小/标识及有则哈希，分别扫描 ASCII/UTF-16LE 有边界字节标记，输出字节位置、解码SHA256及错误；同 bank 范围扫描，任何命中都只标 literal_bytes_only，不冒称结构化命令或运行时关联。历史源为已保留 GPL-3.0 的 SCSP-Resource-Downloader v0.1.6 相关机制。
- 用户明确确认后，独立目录小样本获取复用 target_download.execute 和原 transport，单并发，限制24项、总2MiB、每项1MiB，当前10项8785字节。重查索引/Extractor SHA256与样本指纹；不接受任意URL、不写游戏目录、不覆盖冲突文件、不重叠已有资源根。类型65检查标准LZ4帧头，类型66无明文签名只校验大小及可用哈希，实际解码后记录证据。新增可选本地 .venv-research（lz4 4.4.5 / cryptography 46.0.4，版本沿用独立 Extractor 的依赖选择），不影响播放器；不自动安装或写全局环境。取消请求可中止网络任务，本地扫描不强制取消。当前没有真实剧情样本内容，未进行实际CDN下载或实际游戏剧情反序列化。

### 49.4 文件变化与验证
- `validation/bgm-relation-20006600/` 包含同版真实研究 JSON、歌曲候选 CSV、剧情样本计划 CSV、研究摘要；独立复跑四份输出逐字节一致。研究工具不生成可被播放器自动使用的 bgm_mapping.json。完整报告可重生成，不将实际游戏图片或音频打包。
- 原始83个Python测试加9个研究专项测试=92/92；原30个静态/滚动契约30/30。首次92项有1个UTF-16边界测试失败：测试样本将UTF-16 token紧接ASCII字符串的单NUL终止符，前两字节恰被视作UTF-16字母，保守边界筛除；修正合成样本为明确双NUL边界，算法不放宽，保留首次失败日志。测试覆盖完整token、数字前缀不符、歧义保留、剧情命名、字节边界、资源版本哈希拒绝、显式下载确认、合成LZ4数据只读解码及冲突状态、头部验证。合成数据不能替代真实剧情样本。Linux Xvfb 新窗口启动/关闭 smoke test 通过，无真实GUI下载测试。Python3.13.5环境，目标Windows10/Python3.14.10与.NET9待新版实机验收。
- 真实20006600索引 + 临时签名/大小稀疏占位文件复跑旧播放器，引擎仍输出193+64+237+92=586个唯一候选ID、420组649文件1276246485字节，全部占位已存在时跳过649，索引SHA-256覆盖0/649。无新音频解码或真实封面提取。既有关键播放器文件和官方vgmstream r2168全部13文件逐字节一致，见 validation/v0427-byte-comparison.json；原下载、播放、封面逻辑不变。无Windows/.NET实际编译，不预先称稳定。

### 49.5 下一阶段验收与研究方向
- 先运行独立研究工具，选择同版索引和 Extractor ZIP；有游戏原始资源根可只读扫描。若缺少首批样本，可显式获取10项再扫描，保留完整 JSON 与原始小样本。检查实际结构中的 cue sheet/cue 名称及剧情命令，再决定是否能建立可靠资源关联。匹配到原曲亦不证明该曲在游戏内显示封面；若运行时没有普通BGM封面，需要保留未知，而非将其他图片当原版。普通 BGM 官方封面证据仍为0，现有占位不变。V0.4.2.6.1-dev 为本版回退，不需要重新下载音乐。


## 第50章 · 2026-12-06 V0.4.2.7.1-dev BGM 剧情调用解析研究版

### 50.1 实机证据与开发决策
- 用户上传 report.zip（4个报告文件）及 samples.zip（10个真实资源文件、8785字节，另有独立目录标记），前版实机下载/解码10/10；本次直接重新读取原始样本、索引和 Extractor ZIP，未复制历史解析结果。输入完整 SHA-256 见 validation/v04271-input-sha256.json；历史研究报告中10份解码哈希与本次逐项完全一致。索引仍为2.20.0 / 20006600@cvylmmLAvxVozqD8Vb6jQWo=，195513条，继续严格校验完整版本和索引 SHA-256；沿用71组237条历史音轨观察。用户同意制作本研究版，保持方案A及V0.4.2.6.1-dev封面显示回退基线，不改现有分类占位图。
- 原始研究版 V0.4.2.7-dev 永久保留，49章原始档案逐字节追加。播放器 MainForm 只更新标题，csproj InformationalVersion 更新为0.4.2.7.1-dev，四段数字 Version 仍为0.4.2.7，避免将五段版本号交给.NET程序集版本机制。保留旧研究工具，新增独立 BGM_Scenario_Research.bat、engine/bgm_scenario_gui.py、engine/bgm_scenario_research.py；继续复用原研究依赖安装脚本，原下载、解码、封面、布局等模块未改。

### 50.2 真实样本结构、字段与证据边界
- 4份 chapter bytes 的头部为5个LE uint32 加28字节零填充章节身份（48字节），已观察头部第一字段1、第五字段0。中间两组字符串槽各128字节，按第二/第三字段计数，末尾第四字段数量的5×LE uint32记录，每条20字节。内部章节身份、精确长度、字符串填充和重新编码逐字节检查；未知版本/结构/身份不符报告unsupported_layout。保留原5个字、偏移、原字符串及未知字段，不推断官方类型。s01_01020000_00：0/0/143/2908字节；_01：1/0/141/2996；s01_08030000_00：1/4/220/5088；_01：0/1/126/2696。合计2个第一组字符串、5个音频路径、630条候选命令，4/4重编码一致。
- s01_08030000_00 的音频槽位1，偏移304，完整路径 Bgm/bgm_adv_s01_08030000/bgm_Aprior_billboard；对照旧报告 bank 偏移308、cue 偏移329。路径表槽0–3对应疑似引用ID10000–10003；保守提取编号45的第三个32位字、编号32/43的第二个字，命中该槽位的指令偏移1348 [45,0,10001,0,0]、1368 [32,10001,0,0,0]、1488 [43,10001,0,0,10]。编号与字段只是样本中观察到的引用规律，未确认正式函数/调用语义、播放顺序或运行时行为。另一个章节存在SE路径但非普通BGM。对所有237条历史音轨按精确 bank + cue 别名（不限制同编号包）交叉核对，唯一候选是 bgm_adv_s01_08030000.acb、YVX7DP6YDB6U63WJVPRIL4ZX7Q、ACB subsong 2；候选原曲040_aprior及其封面不是游戏运行时BGM封面证据。
- 依赖表首字节03、LE数值记录数；记录首字节04、4个LE uint32，第4个字决定后续附加32位字数量（样本仅0或1）；之后LE字符串计数，每项有带符号负长度标记-(字节长度+1)、LE长度、UTF8字节；末尾LE 0且最后字符串为章节ID。第一次把数值记录错误视为固定长度，_01报告unsupported_layout；保留 validation/bgm-scenario-first-attempt/ 及首次日志。依据真实偏移5、22、43、60修订为变长数值记录，两个真实依赖表均完整重编码一致。_00含bgm_adv_2024、ambi、se_adv、se_adv_s20_31700200；_01含bgm_adv、ambi、se_adv、se_enza。两项实际BGM包依赖证据不提供具体cue，也证明同编号不能自动推断使用的音轨。原始字段名仍未知。
- 4份剧情JSON带末尾多余逗号，仅内存中移除一个末尾数组逗号并重新用标准JSON解析，检查key的章节前缀及text字段，合计117条；未改写原始文件，报告不分发剧情台词内容。storylog 或其他未知结构仅记录解码及哈希，不强行按chapter/deps解析。

### 50.3 扩展研究工具与输出
- 606个已验证索引身份的同编号候选（672041字节），首批10项8785字节；新工具可选择全部候选/首批样本，独立本地结构解析或显式确认获取并解析。不再局限于旧版24项样本限制；上限1000项/8MiB、每项1MiB。仍仅root/raw type65/66、bytes/json、索引真实文件标识；复用原传输引擎四并发，不接受任意URL、不写游戏目录、拒绝与现有资源根重叠、独立新研究目录。有效本地文件先解码校验再复制，避免重下；缺失才获取。仅在用户确认后执行联网操作。失败或取消如已有部分样本，可生成部分报告，缺失/不支持明确记录。真实606项全量CDN获取仍待用户测试，不能将计划称为已取得数据。
- 输出 scenario_analysis.json（原/解码哈希、未知字段、精确偏移、结构结果、缺失/错误、路径和包依赖证据）、bgm_paths.csv、bgm_mapping.json（237条，research_only=true、auto_apply=false、原曲候选及逐轨剧情路径证据，按bank+source+file+subsong区分，不以名字或时长去重）、研究摘要.md。无自动消费路径，不新增普通BGM原版封面。报告保留596个缺失候选；已解码10个，4chapter、4text、2deps；1条BGM路径唯一匹配历史音轨、2条包依赖证据。普通BGM官方封面新确认0。
- 新GUI「打开研究根目录」直接打开含report和samples的上一级目录，新增「打包报告及样本」将新独立研究目录完整压缩，避免前版只上传report。纯本地扫描不复制用户整个游戏资源根，打包只含报告（提示需另行提供相关样本）；获取模式包含新研究目录内实际样本。原始用户游戏音频、图片及10份原始剧情样本不随源码包分发。已有649个音乐文件无需重下。

### 50.4 验证及限制
- 105项Python测试（原92+新增13，含章节截断/身份/版本/填充、指令引用、变长依赖记录、文本末尾逗号、范围选择、明确确认、研究映射不自动应用）。真实样本重跑见 validation/check_real_scenario.py：10份解码哈希一致、4+2结构重编码、117文本、1条历史音轨路径，全部10份已有本地样本复制到新目录、网络被mock为禁止，下载0/跳过10，4份报告独立运行逐字节一致。初次静态测试1项失败是旧InformationalVersion断言，更新为新标识后30/30；保留首次日志。Linux Tk窗口启动/关闭通过（不等于完整Windows交互/下载测试）。合计135项单元/静态测试通过，另有真实样本及索引回归。
- 真实索引回归586个唯一ID（193/64/237/92）、649文件、420组、1276246485字节；使用稀疏长度/签名占位，不是实际音频和图片。原播放器机制、13个官方vgmstream文件逐字节保留，源码差异表见 validation/v04271-byte-comparison.json。未提供Windows/.NET SDK实机环境，未编译验证、未再次真实播放/导出、未重新下载全部606项、未确认任何普通BGM官方封面。解析器只覆盖已观察的有限样本结构，不能声称全部剧情指令或游戏运行时封面已解析。下一步请使用全部候选获取并解析，上传新工具生成的研究ZIP，继续扩大真实证据覆盖范围，不修改已通过截图验收的封面显示。


## 51. V0.4.2.7.2-dev · BGM 原版公共封面专项研究（2026-12-06）

### 51.1 用户实机反馈及方向调整
- 用户上传20261206-042504-6cf7da7a-upload.zip。原报告606计划、539已解码、67缺失（s43_03010000_00.json 2390字节大小不符后停止，1失败、66未完成）。不将原因归咎于代理或CDN，未修改下载引擎。原171章节/22依赖/167文本成功，99日志不支持、80结构不支持，28484候选指令、203路径、5435文本、40 BGM路径出现、36唯一匹配、31独立音轨、24同时有原曲候选；无直接图片引用命中。用户质疑Gakumas仅索引即可找到公共封面，确认暂停扩大剧情研究，优先调查UI公共封面；不废弃剧情研究，V0.4.2.6.1-dev仍为封面显示回退基线。
- 对照 Gakumas V0.1.4.3-dev engine/gakumas_index.py：cover_name 对 bgm_ 返回 JACKET+'bgm-01.png'。这只能说明该播放器选用游戏资源公共图片，不证明SCSP存在同类图。完整SCSP 20006600索引195513条、54767 PNG、194数字jacket+1走秀主题，普通BGM明确命名公共封面尚未找到。区别播放调用与封面加载机制。

### 51.2 修正已验证的剧情结构（不扩大下载）
- 依赖表章节身份不必在最后，改为精确唯一出现，仍校验全部布局和逐字节重编码。剧情文本允许观察到的跨章节引用及方括号Key，保持原Key，记录异常，不修改原始数据；非本章节全部Key仍拒绝。3个失败文件 s42_01060300_07（4外部引用）、s42_01890100_07、s42_01890100_99（各方括号Key）共118文本。实际539原始样本复跑：171章节、99依赖表、170文本成功；99日志未解析；67缺失。5553文本、173依赖命中、40 BGM路径、36唯一匹配，未新增普通BGM封面。见 validation/v04272-scenario-summary.json。无需补齐67项才研究UI。

### 51.3 原版UI资源研究
- 重新读取早期 SCSP_BGM_Atlas_Inspection.zip 与 candidate-assets.zip。历史报告指出MusicSelection图集有71 Texture2D、72 Sprite、1 SpriteAtlas、1 AssetBundle；86个打包名称及渲染映射。base_cdJacket 168x168、img_noImage_base 16x480、img_noImage_inFrame 16x16为界面图元，不是完整BGM封面。RunwayBgmCell.jacketIcon 对应RawImage m_Texture空指针，这是早期报告中的结构证据，未重新进行完整对象树解析。新工具实际解包26历史UnityFS并扫描节点字节；MusicSelection中再现 base_cdJacket/img_noImage 等名称，Runway prefab 再现 jacketIcon、RunwayBgmCell。旧20006550和新20006600中26项 name/file/type/resource_type/size/checksum/seed/label_crc相同；旧解包ZIP每项少4字节为去除type1前缀，未提供当前raw SHA，不冒充当前实机验证。普通BGM公共封面仍未找到。
- 新增 engine/bgm_public_cover_research.py 和 GUI/BAT。仅资源索引即可运行；可选本地D根和历史已解包ZIP，按明确音乐UI命名规则选18根（15 prefab、3 atlas）及筛选后的直接依赖和视觉候选，共52项（31 png/15 prefab/6 atlas）、9035283字节、37条依赖边、0未解决。不是全图集覆盖（21项索引清单保留）。26旧包可解包，缺26项（14 prefab/7 png/5 atlas）3320423字节，优先补充 live music selection、music info、grid、soundview、base/ui atlas等；不扩大67剧情文件。扫描UnityFS目录/块，限制128MiB解压，严格尺寸、节点边界及格式，输出节点哈希、有限ASCII字符串及偏移；不是SerializedFile类型树/对象PPtr/运行时规则，不自动渲染新图片。可用AssetStudio检查导出的Bundle。GUI显式确认才联网，独立目录、原下载引擎不变，可选历史包仅键/大小/结构证据，标注非当前raw验证。报告及样本一键打包。原分类占位图、RUNWAY、播放、原封面提取、滚动保持。没有嵌入用户原始游戏图片、音频、Bundle或剧情原始样本。

### 51.4 测试与限制
- 114项Python+30项静态测试通过（新增9项测试，含UnityFS边界/字符串、过滤、依赖身份、跨章Key）；真实26包解包、539剧情样本修正复验；真实索引586唯一条目/649下载文件稀疏占位回归通过。报告、候选CSV、输入哈希、测试日志见validation/v04272-*。未验证Windows编译、真实新UI候选下载、游戏运行时封面加载或新图片提取。下一步优先让用户用新工具补26项，结合游戏界面实际观察，找不到时保留未确认结论，不以占位图冒充官方。


## 第52章：V0.4.2.7.2.1-dev — BGM 原版公共封面研究增强版（试行自主开发流程）

### 52.1 实机反馈、流程试行与约束
- 用户上传 `20261206-055047-07cebc75-upload.zip`：52项计划，3项下载成功，1项失败，48项未完成。失败 `music_type_ico_attribute_1.png`，预期11952字节，文件大小不符；不确定具体网络原因。3项 UnityFS 检查因缺少 lz4 失败，旧 candidate-assets.zip 未复用。实际输入3份原始资源均保留。旧26份为历史解包Bundle，仅以索引键、大小及历史8字段一致记录作为证据，不冒充当前原始文件SHA验证。
- 用户明确希望减少反复下载、测试和上传研究报告；确认试行“集中专项研究→助手在当前执行任务内自主修改及多轮测试→实质性成果→完整可执行回归→正式交付→用户仅最终实机验收”。随后强调试行而非永久规定，可能恢复逐版本实机测试。禁止承诺聊天结束后后台继续；必要时才集中请求无法替代的本地协助。本轮不要求用户额外获取研究包，暂停扩大剧情样本，保留分类占位图和走秀原版主题图。V0.4.2.6.1-dev为封面显示回退基线，V0.4.2.7.2-dev为本轮源码基线。
- 当前环境Python 3.13，LZ4与Pillow可用，无.NET SDK/Windows，UnityPy安装尝试无可用发行包（环境pip限制；不据此断定UnityPy官方不支持）。CDN域名 `asset.imassc.song4.prism.bn765.com` getent无解析结果，未实际取得剩余23包。公开资料复查：2024年开发者访谈 https://gamemakers.jp/article/2024_03_21_59940/ 与 https://automaton-media.com/articles/interviewsjp/20240312-286136/ 描述办公室分层BGM与剧情背景音乐；https://wikiwiki.jp/songforprism/ 的 Shiny Runway 页面描述走秀歌曲选择。这些仅为背景，不能证明不存在普通BGM鉴赏界面或封面。

### 52.2 自主对象解析及实际图像渲染
- 新增 `engine/unity_object_research.py`：根据实际Unity 6000.1.16f1、SerializedFile v22 little endian带类型树样本，读取大端扩展头、类型树、对象表及外部文件表，严格检查长度、对象边界与重叠、字段数/递归/数组上限、PPtr字段签名及精确对象大小。支持观察到的字段和格式，不支持者报告错误；PathID用字符串避免JSON整数精度损失。未实现全部Unity版本、全部类型树与运行时IL2CPP语义，不声称完整Unity解析器。初步试验26包所有字段精确消费，最终29包复验480/480对象；Texture2D 98、Sprite 99、MonoBehaviour 104、GameObject 56、RectTransform 56、CanvasRenderer 37、AssetBundle 29、SpriteAtlas 1。
- 记录2374条PPtr（1690本地命中、394空、290外部文件）。跨Bundle用确切CAB节点名+PathID匹配：56命中、234外部Bundle尚缺；不以索引名称推断对象绑定。RunwayBgmCell对象 PathID -1464436835698418588 的 jacketIcon 指向 -847799167139586972（JacketIcon RawImage），其 m_Texture=(FileID 0,PathID 0)，字段偏移88。该结果独立复现旧报告，不证明运行时如何赋图；56条外部对象关联主要可见音乐类型图标及预加载关系，并非普通BGM封面。
- 新增 `engine/unity_texture_research.py`：读取严格匹配resS路径、offset、size 的单mip Texture2D，支持RGBA32与BC7（Pillow DDS DX10 BC7_UNORM），校验尺寸、像素上限及字节数，垂直翻转Unity纹理。98/98实际纹理渲染，29 RGBA32、69 BC7。对照此前用户资料中6张PNG：base_cdJacket、deco_cdJacketUnderline、img_noImage_base、img_noImage_inFrame、两张MusicSelection atlas纹理均RGBA逐像素一致。实际查看98张缩略图：原走秀720×720主题图、普通音乐属性/类型图标、等级图标、界面底图等；未发现新普通BGM公共封面。现有52候选已检查29（26历史解包+3当前raw），23缺失3285616字节。保留0新确认结论，不扩展成全索引不存在封面的结论。
- `report/objects`逐对象记录、`previews`支持格式PNG、`cross_bundle_references.json`、`public_cover_report.json`与Bundle输出；没有自动应用任何候选。真实索引和样本两次重复运行报告、29对象JSON、98 PNG及跨包报告逐字节一致。源码包仅含研究元数据、测试日志及代码，不嵌入用户实际游戏Bundle、PNG或音频。复现命令与输入哈希见validation/check_real_public_cover.py、v042721-object-summary.json。

### 52.3 研究工具健壮性
- BAT和Python启动/扫描/联网前检查LZ4、Pillow及BC7自检；明确提示使用既有本地Setup，不静默安装系统依赖。新增Pillow==12.3.0（当前环境实测版本，Windows安装未验证），仍使用工程内.venv-research。优先Prefab→SpriteAtlas→PNG；不修改52项候选集合。自动发现同一工程data/bgm-public-cover下至多100个历史samples根，并保留手工本地目录、历史解包ZIP选择；不写游戏目录，不覆写冲突资源，不跨新工程假定资源存在。
- 仅独立研究队列改为逐资源复用既有td.execute（串行，重要性优先），限定单文件大小/头/哈希校验失败后继续其他项；HTTP/其他网络错误及取消仍停止，尊重服务器Retry-After，不绕过下载保护；不修改共享target_download.py、download_transport.py。真实3份raw内容+内存模拟传输故障注入：首份少1字节，2成功1失败0剩余、无残留part、未发布坏文件；恢复完整传输后1下载2跳过，最终3文件逐字节一致。此为真实内容的离线故障测试，不冒充实际CDN下载。

### 52.4 回归、交付与未验证项
- Python 123项、静态30项通过；真实29包、480对象、98纹理、6图像像素对照、跨包匹配、确定性复跑、下载故障注入通过；Linux Tk GUI启动关闭通过。真实20006600索引+Extractor生成数据的稀疏占位回归：586独立音乐条目（193/64/237/92）、649下载文件、无计划问题；仅元数据和签名/尺寸占位，非真实音频试听。539份真实剧情样本回归：171章节、99依赖表、170文本、99未解析日志、67缺失，28484候选指令、5553文本、173依赖命中。保持原音频、封面显示、RUNWAY、滚动、下载和解码模块。C#只改显示版本及InformationalVersion，程序集四段Version保留。
- 本版实质性成果为离线Unity对象与真实纹理解析及研究工具修复；普通BGM原版封面仍未解决。没有Windows实际编译、播放和真实CDN全候选下载证据。用户可保留当前正常使用版本，不必为此研究版再次运行工具并上传报告；若需继续，先取得无法在本环境获取的23个原版UI资源，集中一次，不反复发中间版本。旧开发档案完整字节保留。


## 第53章：V0.4.2.8-dev — RUNWAY 自动关联与 BGM 原版公共封面研究

### 53.1 实机反馈与开发决策
- 用户提供 V0.4.2.7.2.1-dev 截图：播放器已启动并显示586项，BGM 237、RUNWAY 92；普通BGM分类占位图未变，RUNWAY原曲封面正常显示。仅导入索引和song-names.json，未手动点击RUNWAY映射。截图不能证明全部音频实际播放。旧MainForm.FindRunway会检查记忆路径、索引目录、名称表目录，因此不能仅凭截图断定旧版不读取映射。用户同意合并继续寻找原版BGM公共封面及简化RUNWAY关联两项任务。试行自主研究流程仍可随时调整。本次选用V0.4.2.8-dev版本号，实际用户可见成果为取消映射输入；BGM原版封面仍未解决，不声称两项目标均完成。

### 53.2 无映射文件的自动关联
- 最新索引20006600@cvylmmLAvxVozqD8Vb6jQWo=，195513项，SHA256 788b75236734765c5b029eb926a9fc7a81477df908016558eb98104028d0cded。Extractor V0.3.3-dev输出ZIP的manifest与索引哈希一致。索引存在92个符合精确数字歌曲代码加_runway.acb的音频资源，均具有唯一原曲ACB。新函数automatic_runway在索引中按完整名称验证原曲ACB、走秀ACB及唯一music_jacket_<ID>.png，检查文件键格式、重计算标识、类型和大小；歧义、缺失或无效关联记录报告并跳过。名称使用已验证游戏版本的song-names.json并匹配原代码/ID，缺少正确名称时保留内部代码。特殊主题bgm_shinyrunway2025.acb和music_jacket_shinyrunway.png单独关联，仍归BGM，不增加重复RUNWAY；900_dresso不纳入。当前规则是命名关联而非官方运行时关系证明，未来变更命名须检查报告。
- music_index.build及target_download.plan共用automatic_runway；正常GUI不传--runway、不搜索旧映射。MainForm删除RUNWAY映射按钮、FindRunway和ChooseRunway；DownloadForm删除映射行及路径要求，表格从12行调为11行；保留所有5种下载类别和SHINY RUNWAY筛选。PlayerSettings删除旧RunwayPath字段；旧JSON额外字段由标准反序列化忽略（未在Windows运行验证）。CLI保留显式--runway及严格同版验证供历史复现，不影响GUI。Master Data Extractor无需修改，其导出映射仍有研究价值。目标下载只需索引；选中BGM+封面可直接规划走秀主题封面，不要求同时勾选RUNWAY。下载传输、音频准备与解码、NativeCovers、PublicBgmCover、虚拟网格及滚动原样保留。
- 实际回归以旧mapping作对照oracle而非新输入：自动93条(92+主题1)音频/封面entry完全一致，92条原曲名称完全一致。全类别下载计划字典与显式映射计划相等，420组、649文件、1276246485字节、0问题；稀疏签名/大小占位下586个唯一ID(193/64/237/92)，除证据描述外歌曲记录及details一致，重复规划649项跳过。缺少名称表仍92条RUNWAY显示内部名称；没有真实音频解码、试听或Windows编译。验证脚本validation/check_auto_runway.py及v0428-auto-runway.json。

### 53.3 BGM 原版公共封面研究续查
- 再次检查全部可访问ZIP名称，没有找到缺失23项的资源键；getent对游戏CDN域名仍无解析结果。本次没有实际获取新的原始Bundle。按现有资源索引对全部21个SpriteAtlas清点427个contents及427个content_addresses；显式封面/默认图/BGM相关命名仅命中MusicSelection的base_cdjacket.png、img_noimage_inframe.png、img_noimage_base.png、deco_cdjacketunderline.png，均已知界面图元。专门搜索BGM/音乐鉴赏/音乐房间等Prefab命名并排除bgmodel背景模型，仅命中runwaybgmsettingpopupview.prefab（命名搜索不能证明不存在其他界面）。保存走秀Prefab的全部直接依赖清单，未发现明确普通BGM封面名。新审计validation/check_bgm_atlas_inventory.py及v0428-atlas-inventory.json。此项为索引元数据调查，未渲染其余20个图集，也不证明无普通BGM封面。
- 以原有26历史解包Bundle及当前3个raw重跑完整对象研究，29/52包、480/480对象、98/98纹理、6图像像素对照、报告/对象/图像确定性、3份真实raw模拟传输故障续跑均通过；仍缺23项3285616字节、无新增确认原版普通BGM封面。保留原分类占位图及已验证走秀主题图，不导入任何候选原曲图片。继续以真实缺失UI资源及运行时封面机制为下一研究入口，不扩大剧情样本或反复要求用户测试。

### 53.4 回归及交付限制
- 本轮126项Python、31项静态测试通过。初次静态回归3处失败为旧程序集版本、InformationalVersion和12行下载窗布局的旧断言，按已批准的改动同步更新，并新增GUI不依赖映射文件契约。首轮日志保留。539份真实剧情样本完整复验，结果与上一版相等：171章节、99依赖表、170文本、99未解析日志、67缺失，5553文本、173依赖命中。原13项vgmstream文件逐字节保留。旧档案293112字节逐字节保留，验证文件见validation/v0428-*。
- 当前环境无.NET SDK/Windows，不宣称实际编译、GUI布局、音频播放与导出验收完成；原版BGM封面仍无新确认，CDN访问受限。仅交付已验证的RUNWAY自动关联功能和研究证据，不嵌入用户游戏图片、音频、原始资源或完整索引。用户可复用现有649文件，无须重新下载或运行中间研究工具。


## 第54章：V0.4.2.9-dev — BGM 分类占位封面回退与功能保护

### 54.1 用户决策及范围
2026-12-08，第3个开发聊天窗口，用户要求“改回去”，继续以 V0.4.2.8-dev 为基线，保留正常播放、下载、原版封面和滚动，研究与普通播放器适当分离，不为未证实的封面增加核心依赖。仅撤销自制 BGM 分类图，不整体回退至 V0.4.2.6.1-dev 或更早版本。实际基线为用户重新上传的 ZIP，185 个文件，CRC 校验通过。版本号采用 V0.4.2.9-dev。

### 54.2 实际修改
- 删除 `src/PublicBgmCover.cs`；主窗仅保留 `NativeCovers.Apply`，原生提取失败处理、取消流程与封面选项保持不变。删除生成分类图、分类着色及报告覆盖字段的运行路径。普通 BGM 索引报告恢复“无封面候选”；保留原 BGM 封面未匹配计数语义。无原版封面时使用未修改的 SongGrid 灰色“暂无封面”分支。
- 旧清单兼容性补充：`Library.LoadManifest` 忽略 BGM 已知 v2 分类图文件名（13种固定分类），不删除缓存、不改音轨、不屏蔽其他文件名。对于其他更早或用户改名的人工图片不主动识别或清理；重新导入索引可避免旧清单引用。
- 保留 NativeCovers、Audio、vgmstream、索引桥接、下载及传输、自动 RUNWAY、多音轨历史数据、滚动和独立研究入口；不迁移或删减已有研究工具，不新增依赖。程序集及标题同步至 V0.4.2.9-dev；历史章节不改写。

### 54.3 测试与限制
- 修改前与修改后均通过 126 Python / 31 静态测试。移除已失效的分类图契约，替换为回退契约；补充 BGM 无图、多音轨、主题封面候选测试。首轮测试误将未入库诊断记录视作歌曲，KeyError；限定测试记录范围后全通过，日志保留。新增 C# 旧清单兼容性自检，因环境无 .NET SDK 尚未运行。
- 文件 SHA-256 差异详见 validation/v0429-byte-comparison.json；保留所有原历史验证结果，原档案字节前缀一致。本次不宣称真实索引、Windows 构建、播放、滚动、导出、封面渲染、CDN 下载已复验。原版普通 BGM 封面仍未证实，不将研究候选导入播放器。用户应解压到新目录，复用现有资源并重新导入索引，不需重新下载。


## 第55章：V0.4.2.10-dev — 主界面按钮精简与功能保留

### 55.1 用户反馈与明确要求（2026-12-08，第3个开发聊天窗口）
- 基线为上一轮交付的完整 V0.4.2.9-dev ZIP，非旧版重建。用户截图可见该版已打开、偶像演唱歌曲类别显示193项、Happier处于暂停状态（00:53 / 01:54），多首原版封面可见；截图不代表所有歌曲、下载、导出、滚动均已验收。
- 用户原话：“导入歌曲清单、保存歌曲清单、索引报告按钮 移除按钮，不要删除，记得记录详细MD文档”；同时询问内置解码器后是否应移除解码器按钮。此前用户表示从未使用手动导入/保存清单，并记得索引报告为早期功能。此次以保留所有旧功能方法、仅移除普通界面入口为准，不执行此前讨论的删除手动方法方案。
- 解码器采用本轮设计决定：正常启动时若内置EXE存在则不创建按钮；若缺失仍创建原按钮用于应急。用户没有明确要求永久删除解码器入口，此条件隐藏为保守处理，不改变解码器优先级。版本号使用 V0.4.2.10-dev。

### 55.2 源码审计及实际变更
- `src/MainForm.cs` 顶部 `FlowLayoutPanel` 不再注册 `Button("导入歌曲清单",ImportManifest)`、`Button("保存歌曲清单",SaveManifest)`、`Button("索引报告",SaveReport)`；这三项不会创建控件或注册进 `actions`，不占用工具栏空间。原 `ImportManifest()`、`SaveManifest()`、`SaveReport()` 方法整行与基线逐字节相同，旧数据结构、字段及对话框代码保留；本轮不另加菜单或快捷键，也不承诺隐藏方法仍可通过普通GUI调用。
- `LoadIndex` 仍生成 `app/data/<GUID>/scsp_music_library.json` 与 `SCSP_index_report.json`（以实际 AppContext.BaseDirectory 为准）；`Library.LoadManifest(manifest)`、`NativeCovers.Apply(list,rep,...)`、`indexReport=rep` 和 JSON `issues` 提示逻辑不变。仅删除完成状态末尾的“可保存索引报告。”提示，避免指向不可见按钮。需要报告时，可直接从本次导入生成的GUID目录复制，按修改时间定位，并注意本地路径隐私。手动保存清单原先序列化内存中的歌曲列表（含已提取封面路径），内部生成的清单不保证与该手动导出完全等价。无自动清理、迁移、删除原清单/报告/缓存操作。
- 内置解码器路径保持 `AppContext.BaseDirectory/tools/vgmstream/vgmstream-cli.exe`，在恢复旧设置路径之前记录 `bundledDecoderAvailable=File.Exists(decoder)`；仅 `!bundledDecoderAvailable` 时在原位置创建 `Button("解码器…",ChooseDecoder)`。原 `if(!File.Exists(decoder)&&File.Exists(saved.Decoder))decoder=saved.Decoder;`、`ChooseDecoder()`、`SaveSettings()`、`Audio.Prepare` 参数及 `PlayerSettings.Decoder` 不变。内置优先，内置缺失时可恢复已保存的有效外部路径，也能手动选择；内置存在时普通界面不再提供主动切换。仅启动时检查EXE是否存在，不验证DLL完整性、运行权限、位数或解码可用性，也不动态刷新；若DLL缺失/文件损坏，建议重新解压完整包并重新构建，不把文件存在等同于解码成功。
- 保留顶部资源目录、浏览、导入资源索引、取消索引、扫描进度、提取封面、歌曲名称表、定向下载、独立资源目录；搜索、分类、播放/暂停、单曲循环、拖动、音量、单首/批量导出以及网格、滚动布局原代码未改。自动换行机制保持，不固定为一行；实际DPI布局需Windows验收。
- 主窗标题与项目 Version/InformationalVersion 更新。`tests/test_v038_contract.py` 和 `tests/test_v04241_contract.py` 只同步版本断言；新增 `tests/test_v04210_ui_contract.py` 四项源级契约。无删减源码文件，无新核心依赖，无额外研究修改；13个vgmstream文件及复制到构建/发布输出的项目项保留。

### 55.3 功能恢复及维护原则
- 如未来需要恢复三个手动按钮，仅在 MainForm 构造函数的 top.Controls 中重新注册对应 `Button(label,method)`，不需重写方法或数据处理逻辑；如需要恢复始终可见的解码器按钮，取消其注册条件即可。当前不新增额外隐藏开关，普通用户不必编辑配置或单独安装解码器。用户如需临时导出研究报告，优先取现有 `app/data` 内部JSON，不改变索引机制。历史MD按原文完整保留，最新说明置于README/CURRENT_VERSION首部，旧版操作指引仅供历史查阅。

### 55.4 自动化验证及交付边界
- 对完整基线ZIP执行CRC校验；逐文件SHA-256差异审计，四个旧手动方法与基线逐字节一致。除 MainForm（控件注册、提示、标题）及项目版本之外所有生产源码保持不变；engine、tools、下载、原版封面、索引、音频、滚动、设置、自动RUNWAY与独立研究工具均逐字节保留。所有历史验证文件与开发历史原始字节保留。详见 `validation/v04210-byte-comparison.json`。
- 实际命令：`python -m unittest discover -s engine -p 'test_*.py'` 126/126；`python -m unittest discover -s tests -p 'test_*.py'` 35/35（含4个新增契约）。总161项，首次运行全部通过。日志见 `validation/v04210-python.log` 与 `validation/v04210-static.log`。未安装.NET SDK，无Windows GUI及声卡，未运行C#编译/自检、真实播放/下载、封面渲染或DPI布局；静态测试不能替代Windows实测。未获取新游戏资源，不宣称BGM原版公共封面研究有新成果。
- 交付完整源码ZIP；解压到新目录运行 `Build_and_Start.bat`，复用已有资源目录、索引与名称表即可。实机确认正常内置解码器情况下四个入口均不显示，其他按钮仍正常使用；无需为验证故意删除解码器文件。保留V0.4.2.9-dev原包可直接回退，不覆盖已有用户目录。
