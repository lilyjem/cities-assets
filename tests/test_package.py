import unittest,zipfile,layout,export_game
class Package(unittest.TestCase):
    def test_graph_file_matches_current_model(self):
        self.assertEqual((layout.ROOT/'game/Yanan.txt').read_text(),export_game.encode())

    @unittest.skipUnless((layout.ROOT/'dist/Yanan109.zip').exists(),'尚未运行 build.sh 构建安装包')
    def test_installer_contains_custom_code_and_data_only(self):
        with zipfile.ZipFile(layout.ROOT/'dist/Yanan109.zip') as package:
            self.assertEqual(sorted(package.namelist()),['Yanan109/README.md','Yanan109/Yanan109.dll'])
            dll=package.read('Yanan109/Yanan109.dll')
            self.assertTrue(dll.startswith(b'MZ'))
            for filename in ['model/Pier.bin','game/Yanan.txt']:
                self.assertIn((layout.ROOT/filename).read_bytes(),dll)
