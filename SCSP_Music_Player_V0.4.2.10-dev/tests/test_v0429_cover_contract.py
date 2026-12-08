"""Source contracts only; actual rendering and manifest C# tests require .NET."""
from pathlib import Path
import unittest
R=Path(__file__).resolve().parents[1]
class BgmCoverRollbackContract(unittest.TestCase):
    def test_no_generation_or_report_rewrite(self):
        self.assertFalse((R/'src/PublicBgmCover.cs').exists())
        for path in (R/'src').glob('*.cs'):
            text=path.read_text(encoding='utf-8')
            for token in ('PublicBgmCover.Apply','GetPlaceholder(', 'bgm_generated_placeholders','bgm_placeholder_families','generated_category_placeholder','cover_display_source','cover_display_family'):
                self.assertNotIn(token,text, f'{path}: {token}')
    def test_native_and_missing_cover_path(self):
        main=(R/'src/MainForm.cs').read_text(encoding='utf-8')
        self.assertEqual(main.count('NativeCovers.Apply(list'),1)
        self.assertIn('if(withCovers)',main)
        native=(R/'src/NativeCovers.cs').read_text(encoding='utf-8')
        self.assertIn('item=song with{Cover=cover}',native)
        self.assertIn('detail["cover_native"]!=null',native)
        self.assertIn('暂无封面',(R/'src/SongGrid.cs').read_text(encoding='utf-8'))
        self.assertNotIn('分类占位封面',(R/'engine/music_index.py').read_text(encoding='utf-8'))
    def test_legacy_manifest_ignores_only_generated_names(self):
        lib=(R/'src/Library.cs').read_text(encoding='utf-8')
        self.assertIn('MusicCategory(song)==3',lib)
        self.assertIn('^scsp_bgm_placeholder_v2_',lib)
        self.assertIn('!IsLegacyBgmCover(s,c)&&File.Exists(c)',lib)
        self.assertNotIn('File.Delete(',lib)
