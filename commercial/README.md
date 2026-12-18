# 武林 · 天廊汇

《城市：天际线 1》大型现代都市商业综合体资产。采用 152 米 / 122 米错落双塔、标志性高空双层玻璃连廊与六层退台暖光商业裙房设计，占地 16×16 格，配置为 **3 级高密度商业（满级）、1,200 个就业岗位、1,024 个同时消费位**。

| 日间 | 夜间 | 俯瞰 |
| --- | --- | --- |
| ![日间](day.png) | ![夜间](night.png) | ![俯瞰](aerial.png) |

## 建筑特色

- **错落双塔与高空玻璃连廊**：西主塔 152 米、东副塔 122 米，香槟金竖向主肋配银蓝反光玻璃幕墙，高空 68–79 米处与裙房中庭设双层全景玻璃连廊；夜间塔冠灯环、连廊上下灯带及大跨度入口雨棚均亮起连续暖金色建筑灯光。
- **六层退台旗舰商业裙房**：1–2 层双层挑空奢品橱窗与主入口大堂全暖光照明，3–6 层错落亮灯，4 层屋面设大尺度绿地退台观景花园与双景观小喷泉。
- **喷泉花坛市民广场**：临街留出近 20 米深大广场，居中设镜面喷泉水池与阶梯石材花坛；内置 **61 件基础版原版喷泉、花圃、开花乔木、灌木、花钵、长椅与路灯**，**零创意工坊及 DLC 依赖**。
- **高容量与轻量化**：近景 2,438 三角面（1024² 贴图）、远景 LOD 240 三角面（256² 贴图）；16×16 满级商业原生获得 1,024 同时在店消费位及 65,535 引擎上限货物库存缓冲。

## 安装方法

1. 订阅并启用 [Harmony](https://steamcommunity.com/sharedfiles/filedetails/?id=2040656402) 与 [Ploppable RICO Revisited](https://steamcommunity.com/sharedfiles/filedetails/?id=2016920607)。
2. 退出游戏，将整个 [WL1200 文件夹](../dist/WL1200)（保持内部 `WL1200.crp` 与 `PloppableRICODefinition.xml` 同级）复制到游戏资产目录：
   - **Windows**：`%LOCALAPPDATA%\Colossal Order\Cities_Skylines\Addons\Assets`
   - **macOS**：`~/Library/Application Support/Colossal Order/Cities_Skylines/Addons/Assets`
3. 启动游戏并在内容管理器中启用资产，进入游戏后在 **RICO → 高密度商业** 分类或 **Find It!** 中搜索「武林 · 天廊汇」或 `WL1200` 即可沿街放置。
4. 配置中的 `ignore-reality="true"` 会保留 1,200 岗位设定（兼容 Realistic Population 2）。

## 规格与规划建议

| 项目 | 参数 |
| --- | --- |
| 分类与等级 | 高密度商业 · 3 级（手动放置，固定满级） |
| 占地与高度 | 16×16 格（128×128 米） · 双塔 152 米 / 122 米 |
| 就业岗位 | 1,200 岗位（未受教育 120 / 普通 240 / 中等 420 / 高等 420） |
| 同时消费位 / 库存上限 | 1,024 消费位 / 65,535 货物库存 |
| 建造成本 | 560,000 |

- **交通与货运接驳**：建议临宽阔地面主干道放置，并在附近配套地铁/公交站点承接大客流，同时保持与货运火车站或高速出口的畅通衔接以保障大客流补货。
- **城市组团**：与 [钱江 · 双湾云邸（LJ1600）](../residence/README.md) 搭配布局，可在同一片区形成高密度居住、就业与商业消费闭环。

## 从源码重建

需安装 Blender 5.3+、Python 3.10+、Pillow、.NET SDK 11 及本地一代游戏程序集：

```sh
BLENDER=/path/to/blender ManagedDllDir=/path/to/Cities_Data/Managed ./commercial/build.sh
python3 -m unittest discover -s tests -v
```
