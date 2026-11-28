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
