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
