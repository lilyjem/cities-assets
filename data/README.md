# 数据与尺度

[道路中心线 © OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。采集于 2026-12-16。[查看交汇处](https://www.openstreetmap.org/#map=17/31.22630/121.46467)。目录中的 survey.json 及由其生成的路网数据沿用 ODbL 1.0。预览图和模型使用这些数据。

原始数据取自 [OSM API 范围](https://api.openstreetmap.org/api/0.6/map?bbox=121.458,31.218,121.474,31.234)。extract.py 记录每条道路的 way 编号与 Python 切片，省略了周边非互通出入口和部分辅路。用 `python3 data/extract.py /path/to/sh.osm` 从同一快照重建。以后 OSM 分段有变时要复核切片。工程已包含所需的截取数据，正常使用无需联网。

layout.py 将经纬度在估计柱心 121.464669°E、31.226303°N 处按 WGS84 椭球局部线性化，X 东、Y 北、Z 上，1 单位为 1 米。以道路来向和去向命名，如 WN 从西向北，in/out 是外接端，split/join 是转弯共用段，G 表示地面。西、北出口截断过长尾段，地面四个角以单向路段补齐。中心线范围约 1314 × 891 米，包含四向引道，不代表工程征地面积。

## 独立资产的放置线位

[placement.json](placement.json) 固定本座立交在原版道路上的布点调整。每行依次为路径内从零起算的节点序号、向东位移、高程增量和向南位移，单位为米。基准为 export_game.py 中 raw_network 的等距采样点，分合流共享节点仅在首次出现的路径中记录一次。变更采样步长或源线位后须重新校对。运行 python3 export_game.py 可重建 game/Yanan.txt。

这些位移经过局部几何优化，约束包括平坦岔口、分支张角、上下层支柱净距、相邻路肩、接口对齐和弯道平顺。原始测绘线位和 Blender 场景保持不变。调整包含沿线移墩和横向拓宽，高架与地面采样点的最大平面位移分别约 44.5 和 62.4 米，放置中心线范围约 1316 × 892 米。实际道路按游戏生成的桥面与护栏为准。

## 哪些数据是估计值

- [上观新闻对施工人员的采访](https://www.shobserver.com/wx/detail.do?id=4610)记录了 5 米直径、32 米高的中心柱和五层顺序。[另一份口述](https://www.xinminweekly.com.cn/renwu/2019/08/14/12795.html)给出了不同口径。模型采用前者。
- [立交设计案例第 4.2 节](https://cn.front-sci.com/index.php/etd/article/download/16784/16329#page=3)与 OSM 的主要层级用于判断两组转向的上下关系。地面、延安高架、南北转延安、延安转南北、南北主线的中心标高取 0、8、16、24、32 米。南北外接端为 20 米，东西为 8 米。右转匝道和引道按同组分合流连续过渡。
- 无施工测量断面，标高、桥宽、装饰、支座和车道布置均为建模估计。交叉检测计算中心线相交处的高差，不包含梁厚、横向扫掠或自动生成的游戏桥墩。
