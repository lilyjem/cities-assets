# 城市：天际线 1 · 城市资产

## [钱江 · 双湾云邸｜高密度住宅](residence/README.md)

《城市：天际线 1》现代滨江超高层高密度住宅资产。采用 S 形双翼曲面蓝灰玻璃幕墙、三层夜景裙房、阶梯景观花坛、屋面双空中花园及 62 件原版绿化与广场设施（零工坊及 DLC 依赖）。占地 16×16 格，总高 209 米，5 级高密度住宅，容量 1,600 户，见 [LJ1600 安装目录](dist/LJ1600) 与 [使用说明](residence/README.md)。

## [武林 · 天廊汇｜大型商业综合体](commercial/README.md)

《城市：天际线 1》大型现代都市高密度商业综合体资产。采用 152 米 / 122 米错落双塔、高空双层玻璃连廊、六层退台暖光裙房、喷泉花坛市民广场及 61 件原版喷泉绿化与夜灯（零工坊及 DLC 依赖）。占地 16×16 格，3 级满级高密度商业，配置 1,200 个就业岗位与 1,024 个同时消费位，见 [WL1200 安装目录](dist/WL1200) 与 [使用说明](commercial/README.md)。

## [钱塘 · 澄光智造厂｜零污染透明工厂](factory/README.md)

《城市：天际线 1》零污染现代透明玻璃一般工业资产。采用 48 米圆柱形玻璃成品展示塔、全通透落地玻璃装配大厅、屋顶光伏方阵、镜面水庭花园及 59 件原版喷泉绿化与夜灯（零工坊及 DLC 依赖）。占地 16×16 格，3 级满级一般工业，配置 1,200 个就业岗位、409 产能及零土地/噪音污染，见 [QT1200 安装目录](dist/QT1200) 与 [使用说明](factory/README.md)。

## [钱江 · 潮门中心｜超高层 CBD 办公地标](office/README.md)

《城市：天际线 1》超高层 CBD 办公地标资产。采用 260 米对称流线展翼双塔、中央 45 米跨度抛物线「月门」悬挑巨拱、70 米高空生态天桥、潮涌镜面水廊、4 座流线弧形绿岛及 61 件原版植栽与市政设施（零工坊及 DLC 依赖）。占地 16×16 格，3 级满级办公区，提供 2,000 个高学历办公岗位且零污染无货运压力，见 [QJ2000 安装目录](dist/QJ2000) 与 [使用说明](office/README.md)。

## [上海 · 延安东路立交｜五层互通](assets/README.md)

基于公开地图数据制作的《城市：天际线 1》右行五层互通立交资产，包含弯曲南北轴、四条高架主线、八条转向匝道与中央标志性九龙盘绕艺术支柱「盘龙柱」。中心线范围约 1,314 × 891 米，中心桥面分五个标高；平面依据公开地图数据构建，立交标高与盘龙柱纹饰均为原创设计。

![立交桥模型](preview/hub.png)

**[NCR 精细版 PM109NCR.crp](dist/PM109NCR.crp)** · [龙柱版 PM109.crp](dist/PM109.crp) · [纯路网版 PM109Roads.crp](dist/PM109Roads.crp) · [安装与使用说明](assets/README.md)

三个版本均为独立交叉口资产，任选一份放入 `Addons/Assets` 即可使用。**NCR 精细版**需启用 [Harmony](https://steamcommunity.com/sharedfiles/filedetails/?id=2040656402) 与 [Node Controller Renewal](https://steamcommunity.com/sharedfiles/filedetails/?id=2472062376)，内置盘龙柱及 [16 处分合流节点优化预设](docs/ncr.svg)；龙柱版与纯路网版无需额外模组。

| 资源 | 说明 |
| --- | --- |
| 可编辑场景 | [Yanan.blend](model/Yanan.blend) · [场景分层与重建](model/README.md) |
| 模型预览 | [侧视](preview/layers.png) · [全线俯视](preview/plan.png) · [盘龙柱](preview/pier.png) |
| 路网数据 | [坐标、来源与标高说明](data/README.md) |

## 本地构建与校验

使用 Python 3.10+ 运行离线校验（无需第三方 Python 库）：

```sh
python3 layout.py
python3 -m unittest discover -s tests -v
```

## 许可

本仓库代码、文档与原创模型采用 [MIT License](LICENSE)。道路数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供，其中 `data/survey.json` 及由其生成的路网数据沿用 ODbL 1.0。
