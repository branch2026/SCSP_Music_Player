<img width="1106" height="793" alt="屏幕截图 2026-12-08 065726" src="https://github.com/user-attachments/assets/f9bfab52-cc89-416e-b03f-0abaf01a1174" />


# SCSP Music Player

**THE IDOLM@STER SHINY COLORS Song for Prism Music Player**  
偶像大师 闪耀色彩 Song for Prism 本地音乐播放器

## 项目简介

SCSP Music Player 是一款面向《アイドルマスター シャイニーカラーズ Song for Prism》（简称 SCSP）的本地音乐播放器。

本项目主要参考 [MirishitaMusicPlayer](https://github.com/MarshmallowAndroid/MirishitaMusicPlayer) 的播放器设计，从 DMM版游戏的本地资源中读取歌曲，自动提取原版歌曲封面，提供音乐浏览、播放及 WAV 导出功能。也支持使用定向资源下载功能，而无需下载游戏

项目采用 C#、.NET 9 和 Windows Forms 开发。封面解析使用 AssetsTools.NET，无需安装 Unity 编辑器或 UnityPy、Pillow 等 Python 图片处理依赖。

## 功能特性

- **本地资源读取**：通过 SCSP 资源索引定位游戏文件，无需逐个扫描全部游戏资源。
- **原版歌曲封面**：自动关联歌曲编号，读取 Unity 资源并提取游戏内封面。
- **歌曲浏览**：封面网格、歌曲名称显示、曲名及 ID 搜索、连续纵向滚动，无需分页。
- **滚动优化**：双缓冲虚拟化绘制、后台封面缩略图预加载、平滑滚轮滚动与垂直滚动条。
- **音乐播放**：播放、暂停、进度跳转、音量调节及单曲循环。
- **快速切歌**：播放中单击其他歌曲封面即可切换并播放；双击封面或按 Enter 也可播放。
- **音乐导出**：单首 WAV 导出、当前筛选列表批量导出，保护已有文件。
- **音乐分类**：偶像演唱歌曲、伴奏、背景音乐（BGM）及 SHINY RUNWAY，支持分类筛选。
- **定向下载**：按所选类别下载缺失的音乐及封面资源，支持独立资源目录、并发下载、进度及速度显示，跳过已验证的资源。
- **内置音频解码器**：集成 vgmstream r2168，无需另行准备解码器。
- **辅助功能**：设置记忆、内部歌曲清单及资源索引报告。

## 运行环境

| 项目 | 要求 |
| --- | --- |
| 构建环境 | [.NET 9 SDK x64](https://dotnet.microsoft.com/download/dotnet/9.0) |
| 运行环境 | .NET 9 Desktop Runtime x64（当前为框架依赖发布方式） |
| Python | Python 3，确保 CMD 中可以执行 `python --version`；已有 Python 3.14 环境的测试记录 |
| 游戏资源 | SCSP DMM版已下载的本地游戏数据，或通过定向下载获取的独立资源目录 |
| 资源索引 |可使用 [SCSP Resource Indexer](https://github.com/branch2026/SCSP_Resource_Indexer) 获取资源索引 `scsp-index.json` ，或使用 [SCSP-Resource-Downloader](https://github.com/patchouliwxy/SCSP-Resource-Downloader) 内置的 `official-current-index.json` |
| 歌曲名称表 | 与索引版本一致的 `song-names.json`（用于显示官方曲名），可使用 [SCSP Master Data Extractor](https://github.com/branch2026/SCSP_Master_Data_Extractor) 获取，或使用 [SCSP-Resource-Downloader](https://github.com/patchouliwxy/SCSP-Resource-Downloader) 内置的 `song-names.json` |
| 音频解码器 | 已内置 [vgmstream r2168 Windows x64](https://github.com/vgmstream/vgmstream/releases/tag/r2168) 及其配套文件 |

首次构建需要联网下载 NuGet 依赖。播放器正常使用不需要执行 `pip install`、创建 `.venv` 或安装 Python 封面依赖，但仍需要 Python 执行资源索引和音频准备模块。独立研究工具的可选依赖不属于播放器运行要求。

## 使用方法

### 1. 获取项目

下载本项目的源码压缩包并完整解压至任意可写目录。

### 2. 准备资源索引及歌曲名称表

使用 [SCSP Resource Indexer](https://github.com/branch2026/SCSP_Resource_Indexer) 获取资源索引，并使用 [SCSP Master Data Extractor](https://github.com/branch2026/SCSP_Master_Data_Extractor) 生成歌曲名称表；或使用 [SCSP-Resource-Downloader](https://github.com/patchouliwxy/SCSP-Resource-Downloader) 内置的文件。

```text
资源数据目录/
├── scsp-index.json
└── song-names.json
```

以上为相关文件的目录示意，资源索引文件名以实际生成结果为准。资源索引及歌曲名称表应与本地游戏资源版本相匹配。解码器已内置于项目的 `tools/vgmstream/` 目录，无需另行下载，请保留其配套文件。SHINY RUNWAY 自动关联不再需要单独的 `runway_mapping.json`。

### 3. 构建并启动

首次使用时，双击项目目录中的：

```text
Build_and_Start.bat
```

脚本会调用 .NET SDK 下载依赖、构建项目，并启动生成的播放器。构建成功后，后续可直接运行 `Start.bat` 或：

```text
app\SCSPMusicPlayer.exe
```

### 4. 导入本地游戏资源

播放器默认使用以下游戏数据目录（请根据实际情况调整）：

```text
%USERPROFILE%\AppData\LocalLow\BNE\imasscprism
```

1. 确认「资源目录」指向包含 `D` 子目录的游戏数据目录，或点击「独立资源目录…」选择已下载资源的根目录。两者可合并读取，也可仅使用独立资源目录。
2. 勾选「提取封面」。
3. 点击「导入资源索引」，选择 [SCSP Resource Indexer](https://github.com/branch2026/SCSP_Resource_Indexer) 获取的资源索引 `scsp-index.json` ，或使用 [SCSP-Resource-Downloader](https://github.com/patchouliwxy/SCSP-Resource-Downloader) 内置的 `official-current-index.json`
4. 程序会优先使用已设置的歌曲名称表，未设置有效路径时尝试读取索引同目录的 `song-names.json`，也可通过「歌曲名称表…」手动选择，匹配本地音频与封面资源。
5. 程序优先使用内置解码器。启动时内置 `vgmstream-cli.exe` 缺失才显示「解码器…」按钮，可手动选择解码器。
6. 导入完成后，选择歌曲并播放。

### 5. 定向下载

1. 点击「定向下载…」，选择资源索引及独立下载根目录；游戏资源目录可选填。
2. 勾选需要下载的资源类别：偶像演唱歌曲、伴奏音乐、背景音乐（BGM）、歌曲封面及 SHINY RUNWAY。
3. 点击「检查下载计划」，确认资源数量、容量及文件状态。
4. 点击「开始下载」，确认后执行。默认并发任务数为 4，网络不稳定时可改为 1 或 2。
5. 下载完成后关闭窗口，按提示刷新歌曲列表。已有资源可直接复用，不必重复下载。

### 6. 播放与导出

| 操作 | 说明 |
| --- | --- |
| 单击歌曲封面 | 选择歌曲；正在播放时单击其他歌曲会自动切歌 |
| 双击歌曲封面 / Enter | 播放选中的歌曲（Enter 适用于歌曲列表获得焦点时） |
| 播放 / 继续、暂停 | 控制播放状态 |
| 单曲循环 | 当前歌曲自然结束后自动重播 |
| 播放进度条 | 跳转至指定时间 |
| 导出 WAV | 将选中歌曲导出为 WAV PCM 16-bit 文件 |
| 批量导出 | 导出当前筛选结果中的全部歌曲 |

## 技术架构

| 组件 | 用途 |
| --- | --- |
| C# / .NET 9 / Windows Forms | 播放器主程序与界面 |
| [AssetsTools.NET](https://github.com/nesrak1/AssetsTools.NET) 3.0.5 | Unity AssetBundle 解析 |
| AssetsTools.NET.Texture 3.0.2 | Texture2D 纹理解码 |
| [NAudio](https://github.com/naudio/NAudio) 2.2.1 | 音频播放与 WAV 处理 |
| [vgmstream](https://github.com/vgmstream/vgmstream) r2168 | 游戏音频解码（内置 Windows x64 版本） |
| Python | SCSP 资源索引解析、文件映射、定向下载及音频准备 |

### 主要版本记录

| 版本 | 更新内容 |
| --- | --- |
| v0.2.2-dev | SCSP 专用资源索引及真实游戏音乐播放 |
| v0.3.0-dev | 引入 AssetsTools.NET，实现 C# 原版封面提取 |
| v0.3.1-dev | 取消分页，改为连续滚动 |
| v0.3.2-dev | 进度条跳转修复及停止按钮移除 |
| v0.3.3-dev | 增加单曲循环 |
| v0.3.4-dev | 精简界面及导出提示 |
| v0.3.5-dev | 自绘虚拟化歌曲列表及双缓冲渲染 |
| v0.3.6-dev | 后台缩略图预加载、平滑滚动及滑块优化 |
| v0.3.7-dev | 播放中单击封面自动切歌 |
| v0.3.8-dev | 设置记忆、播放状态优化及移除演示入口 |
| v0.4.0-dev | 定向资源下载 |
| v0.4.1-dev | 定向下载重制及独立资源目录 |
| v0.4.2-dev | 音乐分类及定向下载扩展 |
| v0.4.2.1-dev | 界面布局及下载操作精简 |
| v0.4.2.2-dev | 下载性能及使用体验优化 |
| v0.4.2.3-dev | 并发下载及性能优化 |
| v0.4.2.4-dev | BGM 解码修复及内置 vgmstream |
| v0.4.2.4.1-dev | 编译修复 |
| v0.4.2.5-dev | BGM 原版资源研究 |
| v0.4.2.5.1-dev | BGM 原版资源研究增强 |
| v0.4.2.6-dev | BGM 多音轨及 SHINY RUNWAY 音乐扩展 |
| v0.4.2.6.1-dev | BGM 封面显示优化及原版资源研究 |
| v0.4.2.7-dev | BGM 原版资源关联专项研究 |
| v0.4.2.7.1-dev | BGM 剧情调用解析研究 |
| v0.4.2.7.2-dev | BGM 原版公共封面专项研究 |
| v0.4.2.7.2.1-dev | BGM 原版公共封面研究增强 |
| v0.4.2.8-dev | RUNWAY 自动关联及 BGM 原版公共封面研究 |
| v0.4.2.9-dev | 回退 BGM 分类占位封面 |
| v0.4.2.10-dev | 主界面按钮精简，保留原有功能代码 |

当前版本：**V0.4.2.10-dev**。普通 BGM 原版公共封面尚未确认，未取得封面的 BGM 显示「暂无封面」。主界面移除「导入歌曲清单」「保存歌曲清单」「索引报告」按钮，保留原有功能代码及内部数据处理机制。

详细开发记录请参阅 [DEVELOPMENT_HISTORY_zh-CN.md](SCSP_Music_Player_V0.4.2.10-dev/DEVELOPMENT_HISTORY_zh-CN.md)。本版 126 项 Python 单元测试及 35 项静态契约测试通过，Windows 编译及实机验收尚未完成。详细测试范围请参阅 [VALIDATION.md](SCSP_Music_Player_V0.4.2.10-dev/VALIDATION.md)。

## 文件与隐私

程序通过只读方式访问原始游戏资源，不修改游戏文件。定向下载的资源存放于用户选择的独立资源目录。构建依赖主要存放在项目的 `.nuget` 目录，生成的程序及封面缓存存放于 `app` 目录。播放时仍可能使用系统临时目录，不能保证系统盘完全无写入。

歌曲清单、索引报告和导出失败日志可能包含本机文件路径。提交 Issue 或共享报告前，请检查并删除个人信息。

## 参考项目与致谢

感谢以下项目及其开发者：

- [MirishitaMusicPlayer — MarshmallowAndroid](https://github.com/MarshmallowAndroid/MirishitaMusicPlayer)：主要设计参考，尤其是音乐播放器架构、歌曲封面浏览及 AssetsTools.NET 的使用思路。
- [SCSP-Resource-Downloader — patchouliwxy](https://github.com/patchouliwxy/SCSP-Resource-Downloader)：SCSP 资源索引、资源命名映射。
- [AssetsTools.NET](https://github.com/nesrak1/AssetsTools.NET)、[NAudio](https://github.com/naudio/NAudio)、[vgmstream](https://github.com/vgmstream/vgmstream)：相关开源技术及库。

具体代码来源及历史变更见 [SOURCE_NOTES.md](SCSP_Music_Player_V0.4.2.10-dev/SOURCE_NOTES.md)。

## License

本项目源码依据 [GNU General Public License v3.0 (GPL-3.0)](LICENSE) 发布。第三方组件及复用代码遵循其各自的许可证和版权声明。
