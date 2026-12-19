"""从安装目录读取「钱塘 · 澄光智造厂」（QT1200）无污染透明工厂，沿游戏对象引用逐项检查。"""
import math
import struct
import unittest
import xml.etree.ElementTree as ET

from test_crp import DIST, ROOT, Reader, decode_rgb_png, package, unpack_object

SOURCE = ROOT / 'factory'
INSTALL = DIST / 'QT1200'


class Factory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.name, cls.entries = package(INSTALL / 'QT1200.crp')
        cls.assets = {digest: data for _, digest, data in cls.entries.values()}
        cls.key = cls.name + '_Data'
        _, cls.components = unpack_object(cls.entries[cls.key][2])
        cls.info = cls.components['BuildingInfo']
        _, cls.lod = unpack_object(cls.assets[cls.info['m_lodObject']])

    def test_configuration(self):
        self.assertEqual(self.name, 'QT1200')
        self.assertFalse(self.info['m_AssetEditorTemplate'])
        self.assertIn('IndustrialBuildingAI', self.components)
        self.assertEqual(self.info['m_class'], 'Industrial - Level3')
        self.assertEqual((self.info['m_cellWidth'], self.info['m_cellLength']), (16, 16))
        self.assertIn(self.entries[self.key][1].encode(), self.entries[self.name][2])
        root = ET.parse(INSTALL / 'PloppableRICODefinition.xml').getroot()
        self.assertEqual(root.tag, 'PloppableRICODefinition')
        definition, = root.findall('Buildings/Building')
        self.assertEqual(definition.get('name') + '_Data', self.key)
        for key, value in {'service': 'industrial', 'sub-service': 'generic', 'level': '3',
                           'enable-rico': 'true', 'growable': 'false', 'ignore-reality': 'true',
                           'enable-pollution': 'false',
                           'workplaces': '120,240,420,420', 'ui-category': 'industrial'}.items():
            self.assertEqual(definition.get(key), value, key)
        self.assertEqual(sum(int(v) for v in definition.get('workplaces').split(',')), 1200)

    def test_building_layer(self):
        for data in (self.entries[self.key][2], self.assets[self.info['m_lodObject']]):
            r = Reader(data)
            self.assertEqual(r.header(), 'UnityEngine.GameObject')
            r.text()
            self.assertEqual((r.text(), r.val('i')), ('Untagged', 11))

    def test_props(self):
        props = self.info['m_props']
        self.assertEqual(len(props), 59)
        allowed_props = {'Large Fountain', 'Small Fountain', 'Flowerbed 02',
                         'High Flower Pot 01', 'High Flower Pot 02', 'High Flower Pot 03',
                         'High Bench', 'StreetLamp01 1'}
        allowed_trees = {'Bush01', 'Tree2variant', 'Flower Tree 01', 'Flower Tree 02', 'Flower Tree 03'}
        for prop_name, tree_name, (x, y, z, angle, prob, fixed) in props:
            self.assertNotEqual(bool(prop_name), bool(tree_name))
            if prop_name:
                self.assertIn(prop_name, allowed_props)
            else:
                self.assertIn(tree_name, allowed_trees)
            self.assertTrue(-63.5 <= x <= 63.5 and -63.5 <= z <= 63.5)
            self.assertTrue(0 <= y <= 2)
            self.assertEqual((prob, fixed), (100, True))

    def test_thumbnail_atlas(self):
        data = self.entries[self.key][2]
        png = (SOURCE / 'thumb.png').read_bytes()
        self.assertIn(struct.pack('<i', len(png)) + png, data)
        self.assertEqual(struct.unpack('>IIBB', png[16:26]), (512, 512, 8, 6))
        self.assertEqual(self.info['m_Thumbnail'], 'thumb')
        self.assertEqual(self.info['m_InfoTooltipThumbnail'], 'tooltip')
        expected = {'thumb' + s for s in ('', 'Focused', 'Hovered', 'Pressed', 'Disabled')}
        expected.add('tooltip')
        boxes = []
        for region, name in self.info['m_Atlas']:
            self.assertIn(name, expected)
            expected.remove(name)
            x, y, w, h = (v * 512 for v in region)
            self.assertEqual((w, h), (492, 147) if name == 'tooltip' else (109, 100))
            self.assertTrue(0 <= x <= 512 - w and 0 <= y <= 512 - h)
            for left, bottom, right, top in boxes:
                self.assertTrue(x + w + 2 <= left or y + h + 2 <= bottom or x >= right + 2 or y >= top + 2)
            boxes.append((x, y, x + w, y + h))
        self.assertFalse(expected)

    def test_bounds(self):
        r = Reader(self.assets[self.info['m_generatedInfo']])
        self.assertEqual((r.header(), r.text(), r.val('i')), ('BuildingInfoGen', self.name + '_Gen', 9))
        for key, expected in [('m_size', (127, 48, 127)), ('m_min', (-63.5, 0, -63.5)), ('m_max', (63.5, 48, 63.5))]:
            self.assertEqual((r.header(), r.text(), r.val('fff')), ('UnityEngine.Vector3', key, expected))
        for key in ('m_baseArea', 'm_baseNormals'):
            self.assertEqual((r.header(), r.text()), ('UnityEngine.Vector2[]', key))
            self.assertEqual(len(r.array('ff')), 4)
        for key, threshold in [('m_triangleArea', 16 * 16 * 32), ('m_uvmapArea', 0)]:
            self.assertEqual((r.header(), r.text()), ('System.Single', key))
            self.assertGreater(r.val('f'), threshold)
        for key in ('m_walkLevel', 'm_heights'):
            self.assertEqual((r.header(), r.text(), r.array('f')), ('System.Single[]', key, []))
        self.assertFalse(r.read())

    def test_geometry(self):
        for obj, key, limit in [(self.components, 'main', 4000), (self.lod, 'lod', 400)]:
            r = Reader(self.assets[obj['UnityEngine.MeshFilter']['mesh']])
            self.assertEqual(r.header(), 'UnityEngine.Mesh')
            r.text()
            points, colors, uv, normals, tangents = [r.array(fmt) for fmt in ('fff', 'ffff', 'ff', 'fff', 'ffff')]
            self.assertEqual(r.val('iii'), (0, 0, 1))
            indices = r.array('i')
            self.assertFalse(r.read())
            self.assertEqual(len(indices) % 3, 0)
            self.assertLessEqual(len(indices), limit * 3)
            self.assertEqual(set(indices), set(range(len(points))))
            bounds = [(min(axis), max(axis)) for axis in zip(*points)]
            for (lo, hi), (elo, ehi) in zip(bounds, [(-63.5, 63.5), (0, 48), (-63.5, 63.5)]):
                self.assertAlmostEqual(lo, elo, places=4)
                self.assertAlmostEqual(hi, ehi, places=4)
            if key == 'main':
                # 临街入口悬挑雨棚前角 (-(-10), 6.2, -(-39.1)) = (10, 6.2, 39.1)
                self.assertTrue(any(math.dist(p, (10, 6.2, 39.1)) < 1e-4 for p in points))
            self.assertTrue(all(0 <= c <= 1 for pair in uv for c in pair))
            data = bytearray(struct.pack('<ii', len(points), len(indices)))
            for p, _, pair, n, t in zip(points, colors, uv, normals, tangents, strict=True):
                self.assertAlmostEqual(math.hypot(*n), 1, places=5)
                self.assertAlmostEqual(math.hypot(*t[:3]), 1, places=5)
                self.assertEqual(abs(t[3]), 1)
                data.extend(struct.pack('<12f', *p, *n, *t, *pair))
            data.extend(struct.pack(f'<{len(indices)}H', *indices))
            self.assertEqual(bytes(data), (SOURCE / (key + '.bin')).read_bytes())

    def test_materials(self):
        for obj, prefix, size in [(self.components, 'QT1200', 1024), (self.lod, 'LOD', 256)]:
            digest, = obj['UnityEngine.MeshRenderer']['material']
            r = Reader(self.assets[digest])
            self.assertEqual(r.header(), 'UnityEngine.Material')
            self.assertEqual(r.text(), prefix + 'Material')
            self.assertEqual(r.text(), 'Custom/Buildings/Building/Default')
            self.assertEqual((r.val('ii'), r.text(), r.val('ffff')), ((5, 0), '_Color', (1, 1, 1, 1)))
            self.assertEqual((r.val('i'), r.text(), r.val('ffff')), (1, '_FloorParams', (0, 6, 6, 12)))
            for slot, suffix in [('_MainTex', 'd'), ('_XYSMap', 'XYS'), ('_ACIMap', 'ACI')]:
                self.assertEqual((r.val('i'), r.text(), r.val('?')), (3, slot, False))
                tex = Reader(self.assets[r.text()])
                self.assertEqual(tex.header(), 'UnityEngine.Texture2D')
                self.assertEqual(tex.text(), prefix + slot)
                self.assertEqual(tex.val('?i'), (suffix != 'd', 1))
                png = tex.read(tex.val('i'))
                self.assertEqual(struct.unpack('>II', png[16:24]), (size, size))
                self.assertEqual(png, (SOURCE / f'{prefix}_{suffix}.png').read_bytes())
                self.assertFalse(tex.read())
                _, _, pixels = decode_rgb_png(png)
                if suffix == 'ACI':
                    self.assertEqual(set(pixels[0::3]), {0})
                    self.assertEqual(set(pixels[1::3]), {255})
                    if prefix == 'QT1200':
                        # 常亮灯槽色块（第 5 列下半）应为 i=104，透明车间玻璃应有夜景亮灯。
                        self.assertEqual(pixels[(100 * size + 700) * 3 + 2], 104)
                        hall_i = [pixels[(y * size + x) * 3 + 2]
                                  for y in range(610, 690, 4) for x in range(40, 960, 4)]
                        self.assertLess(min(hall_i), 160)
                        self.assertGreater(max(hall_i), 230)
                elif suffix == 'XYS':
                    self.assertTrue(0 <= min(pixels[2::3]) < max(pixels[2::3]) <= 255)
                    if prefix == 'QT1200':
                        # 实体珍珠白拉丝铝 (s=82 -> B=173) 比透明玻璃 (s=205 -> B=50) 更哑光。
                        self.assertEqual(pixels[2], 255 - 82)
                        self.assertEqual(pixels[(172 * size + 35) * 3 + 2], 255 - 205)
            self.assertFalse(r.read())
