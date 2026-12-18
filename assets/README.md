# 上海 · 延安东路立交

基于公开地图数据制作的《城市：天际线 1》右行五层互通立交独立资产，范围约 1,316 × 892 米，内置全套高架主线、转向匝道与中央标志性艺术支柱「盘龙柱」。道路数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供，详见[线位说明](../data/README.md)。

| 文件 | 说明 |
| --- | --- |
| [PM109NCR.crp](../dist/PM109NCR.crp) | **NCR 精细版**（推荐）：含盘龙柱与 16 处分合流口节点优化预设，需启用 Harmony 与 Node Controller Renewal |
| [PM109.crp](../dist/PM109.crp) | **龙柱版**：含完整五层路网与盘龙柱，无需额外模组 |
| [PM109Roads.crp](../dist/PM109Roads.crp) | **纯路网版**：仅包含完整五层路网，无需额外模组 |

## 安装方法

1. 退出游戏，任选一份 `.crp` 文件复制到游戏资产目录：
   - **Windows**：`%LOCALAPPDATA%\Colossal Order\Cities_Skylines\Addons\Assets`
   - **macOS**：`~/Library/Application Support/Colossal Order/Cities_Skylines/Addons/Assets`
2. 如选用 **NCR 精细版**，请先订阅并启用 [Harmony](https://steamcommunity.com/sharedfiles/filedetails/?id=2040656402) 与 [Node Controller Renewal](https://steamcommunity.com/sharedfiles/filedetails/?id=2472062376)。
3. 启动游戏并在内容管理器中启用资产（若「延安东路 · 盘龙柱」单独列出，请一并启用）。
4. 在游戏内 **道路 → 交叉口** 菜单查找「上海 · 延安东路立交」放置即可。

## 放置与接驳建议

- 预留约 1,500 × 1,000 米连续平整空地，以默认高度 `0` 米放置（整体地面高差控制在 1 米以内，确保中央盘龙柱正常生成）。
- 东西高架接口高度约 8 米，南北高架接口高度约 20 米，四向地面道路直接与周边主干道平接即可。
- NCR 精细版已内置 16 处主线与匝道分合流口的平滑过渡配置，放置后自动生效：

![16 处分合流节点与端部偏移](../docs/ncr.svg)

## 从源码重建

需安装 .NET SDK 11、Python 3.10+、Blender 5.3+ 及本地一代游戏程序集：

```sh
blender -b --factory-startup --python-exit-code 1 -P assets/mesh.py
ManagedDllDir="/path/to/Cities_Data/Managed" ./assets/build.sh
```
