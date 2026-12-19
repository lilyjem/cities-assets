# 钱塘 · 澄光智造厂

《城市：天际线 1》零污染现代透明玻璃超级工厂资产。采用极简珍珠白拉丝铝大挑檐、48 米圆柱形玻璃成品展示塔、全通透落地玻璃装配大厅、屋顶深蓝光伏阵列与镜面水庭花园设计，占地 16×16 格，配置为 **3 级一般工业（满级）、1,200 就业岗位、409 产能、零土地污染与零噪音污染**，可直接向「武林 · 天廊汇」与全城商业区稳定供应通用商品。

| 日间 | 夜间 | 俯瞰 |
| --- | --- | --- |
| ![日间](day.png) | ![夜间](night.png) | ![俯瞰](aerial.png) |

## 建筑特色

- **48 米圆柱玻璃成品展示塔**：24 边光滑圆柱玻璃立面配 12 层暖枫木展台内环与银铝结构环，顶部悬浮圆形冠檐配环绕常亮灯环，并通过高架玻璃传送连廊接入主车间；夜间整座玻璃塔如水晶灯塔倒映在镜面水庭之中。
- **透明装配大厅与屋顶光伏**：四层双倍层高冰蓝落地玻璃车间与三层研发展廊翼楼，屋面四周悬挑 3 米配底面暖枫木吊顶与连续灯槽，屋顶整齐铺设 5 组单晶硅光伏方阵。
- **镜面水庭与公园式厂区**：前西侧设大尺度镜面水庭与跨水石桥，前东侧设阶梯花坛与草坪花园，背街东侧配洁净货运装卸雨棚；内置 **59 件基础版原版喷泉、花圃、开花乔木、乔木、灌木、长椅与路灯**，**零创意工坊及 DLC 依赖**。
- **真·零污染高产能**：通过 Ploppable RICO Revisited 启用 `enable-pollution="false"`，土地污染与噪音污染均为 0，可直接邻近住宅或商业区布局；16×16 满级一般工业原生提供 409 产能（普通 4×4 满级工厂的 16 倍），近景仅 1,856 三角面、远景 LOD 336 三角面。

## 安装方法

1. 订阅并启用 [Harmony](https://steamcommunity.com/sharedfiles/filedetails/?id=2040656402) 与 [Ploppable RICO Revisited](https://steamcommunity.com/sharedfiles/filedetails/?id=2016920607)。
2. 退出游戏，将整个 [QT1200 文件夹](../dist/QT1200)（保持内部 `QT1200.crp` 与 `PloppableRICODefinition.xml` 同级）复制到游戏资产目录：
   - **Windows**：`%LOCALAPPDATA%\Colossal Order\Cities_Skylines\Addons\Assets`
   - **macOS**：`~/Library/Application Support/Colossal Order/Cities_Skylines/Addons/Assets`
3. 启动游戏并在内容管理器中启用资产，进入游戏后在 **RICO → 一般工业** 分类或 **Find It!** 中搜索「澄光智造厂」或 `QT1200` 即可沿街放置。
4. 配置中的 `ignore-reality="true"` 保留 1,200 岗位设定（兼容 Realistic Population 2），`enable-pollution="false"` 关闭土地与噪音污染。

## 规格与规划建议

| 项目 | 参数 |
| --- | --- |
| 分类与等级 | 一般工业 · 3 级（手动放置，固定满级） |
| 污染 | **零土地污染 · 零噪音污染**（`enable-pollution="false"`） |
| 占地与高度 | 16×16 格（128×128 米） · 玻璃塔高 48 米 / 主车间 25.7 米 |
| 就业岗位 | 1,200 岗位（未受教育 120 / 普通 240 / 中等 420 / 高等 420） |
| 原生工业产能 | 409（直接产出通用商品 Goods 供应商业区） |
| 建造成本 | 520,000 |

- **物流与城市闭环**：可直接与 [钱江 · 双湾云邸（LJ1600）](../residence/README.md) 及 [武林 · 天廊汇（WL1200）](../commercial/README.md) 布局在同一片区或相邻高速出口旁；建议门前采用宽阔主干道并临近货运火车站 / 高速枢纽，保障原材料进货与成品货车顺畅出车。

## 从源码重建

需安装 Blender 5.3+、Python 3.10+、Pillow、.NET SDK 11 及本地一代游戏程序集：

```sh
BLENDER=/path/to/blender ManagedDllDir=/path/to/Cities_Data/Managed ./factory/build.sh
python3 -m unittest discover -s tests -v
```
