# 钱江 · 双湾云邸

《城市：天际线 1》现代滨江超高层高密度住宅资产。采用 S 形双翼曲面蓝灰玻璃幕墙与三层夜景裙房设计，楼高 209 米，占地 16×16 格，配置为 **5 级高密度住宅、1,600 户容量**。

| 日间 | 夜间 | 俯瞰 |
| --- | --- | --- |
| ![日间](day.png) | ![夜间](night.png) | ![俯瞰](aerial.png) |

## 建筑特色

- **双翼曲面幕墙**：36 层住宅沿正弦形轴线连成一体，配横向层间腰线、金色顶冠与双机械楼冠，夜间呈现自然分布的暖光窗景。
- **三层裙房夜景**：底层大堂与临街商业幕墙、二三层裙房均配有分格玻璃与暖光夜景，入口设金色雨棚与礼宾柱廊。
- **楼底花坛与空中花园**：前/后广场设对称阶梯石材花坛（金色压顶、绿篱与花带），裙房屋面两侧设双空中花园；并内置 62 件基础版原版花圃、开花乔木、灌木、长椅与路灯，**零创意工坊及 DLC 依赖**。
- **轻量化模型**：近景 3,726 三角面、远景 LOD 148 三角面，主材质 1024²、远景材质 256²。

## 安装方法

1. 订阅并启用 [Harmony](https://steamcommunity.com/sharedfiles/filedetails/?id=2040656402) 与 [Ploppable RICO Revisited](https://steamcommunity.com/sharedfiles/filedetails/?id=2016920607)。
2. 退出游戏，将整个 [LJ1600 文件夹](../dist/LJ1600)（保持内部 `LJ1600.crp` 与 `PloppableRICODefinition.xml` 同级）复制到游戏资产目录：
   - **Windows**：`%LOCALAPPDATA%\Colossal Order\Cities_Skylines\Addons\Assets`
   - **macOS**：`~/Library/Application Support/Colossal Order/Cities_Skylines/Addons/Assets`
3. 启动游戏并在内容管理器中启用资产，进入游戏后在 **RICO → 高密度住宅** 分类或 **Find It!** 中搜索「钱江 · 双湾云邸」或 `LJ1600` 即可沿街放置。
4. 若同时启用了 Realistic Population 2，配置中的 `ignore-reality="true"` 会保留 1,600 户设定。

## 规格与规划建议

| 项目 | 参数 |
| --- | --- |
| 分类与等级 | 高密度住宅 · 5 级（手动放置，固定满级） |
| 占地与高度 | 16×16 格（128×128 米） · 总高 209 米 |
| 容量 | 1,600 户 |
| 建造成本 | 480,000 |

- **临街接入**：建议沿平直地面低速支路预留至少 128 米临街面放置，金色雨棚自动朝向人行道；周边配建地铁站与公交接驳以分流早晚高峰客流。
- **市政配套**：单座体量较大，放置前建议预留充足的水电、垃圾清运、医疗消防与商业/办公岗位，避免集中迁入造成局部拥堵。

## 从源码重建

需安装 Blender 5.3+、Python 3.10+、Pillow、.NET SDK 11 及本地一代游戏程序集：

```sh
BLENDER=/path/to/blender ManagedDllDir=/path/to/Cities_Data/Managed ./residence/build.sh
python3 -m unittest discover -s tests -v
```
