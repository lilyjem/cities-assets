# 上海 · 延安东路立交 PM109

《城市：天际线 1》右行城市放置测试版。仅适用于这一座立交。当前未完成游戏实测，建议在新建的测试城或存档副本中使用。

## 安装

退出游戏，将压缩包中的 Yanan109 文件夹解压到以下目录之一。在内容管理器中启用「上海 · 延安东路立交 PM109」，再进入右行城市。

- Windows `%LOCALAPPDATA%\Colossal Order\Cities_Skylines\Addons\Mods`
- macOS `~/Library/Application Support/Colossal Order/Cities_Skylines/Addons/Mods`

本包包含放置插件和内嵌数据。独立 .crp 另见[独立资产说明](../assets/README.md)。无需安装 Blender 或 GridRoadBuilder。请勿放进 Assets 文件夹。

## 放置

1. 先保存副本并关闭其他建造工具。准备约 1,500 × 1,000 米的平整、已解锁空地。默认方向柱心以西约需 730 米、以东 610 米、以北 480 米、以南 440 米。先将地形抬离水面并整平，沿线相对柱心高差不超过 0.7 米。
2. 按 Ctrl+Shift+J 打开面板。把画面中心对准龙柱位置，按 P 锁定。移动镜头后可以再次按 P。按 R 顺时针旋转 15°，Shift+R 反向。按 Esc 关闭预览。
3. 红色表示正在检查或存在冲突。通过后青色为主线，黄色为匝道，白色为地面道路。预览采用节点之间的直线，游戏实际绘制曲线。按 Ctrl+Enter 确认，程序会重新检查用地并一次建立全部道路。该测试工具不收取一次性建造费，游戏照常处理维护费。
4. 在面板打开时按 Ctrl+Backspace 尝试撤销。只在同一局且所建道路未经改动时提供整座撤销。接路、升级或重载后可能无法撤销。确认无误再接路。东西主线接口为 8 米，南北接口为 20 米。另有地面四对接口，需自行连接外部路网。
5. 每个存档追踪一座立交。中心柱采用额外网格，依赖插件显示。禁用插件后请勿覆盖唯一存档。内置道路预计会保留，需通过读档实测确认。

## 限制与验收

游戏版采用一代自带的单向高速、高架匝道和单向地面道路，车道数与实景有差异。按道路宽度局部调整中心线，未整体压缩。相对原始采样点，高架最大平面位移约 44.5 米，地面约 62.4 米，详见[线位说明](../data/README.md)。独柱墩、标线、树木由游戏环境决定。检查覆盖沿线地形、水面、默认道路与建筑碰撞，不能排除自动桥墩穿模、第三方道路冲突和寻路异常。放置失败时会尝试清理新增路段，若提示清理失败请读回存档副本。

游戏操作、接路、车辆通行、存读档和独立资产验证跟踪于 [#22](https://github.com/lilyjem/cities-assets/issues/22)。[预览图](https://github.com/lilyjem/cities-assets/tree/main/preview)来自 Blender。

道路数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，衍生道路数据按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。来源及调整见[路网说明](https://github.com/lilyjem/cities-assets/blob/main/data/README.md)。
