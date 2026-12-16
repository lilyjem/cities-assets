# 上海 · 延安东路立交

《城市：天际线 1》右行城市实尺复刻。保留弯曲的南北轴、四条高架直行线和八条转向匝道。中心线包围框约 1,314 × 891 米，中心桥面分五个标高。平面按公开地图数据构建，标高和龙纹为参考公开资料所做的推定设计。

![立交桥模型](preview/hub.png)

**[NCR 精细版 PM109NCR.crp](dist/PM109NCR.crp)** · [龙柱版](dist/PM109.crp) · [纯路网对照版](dist/PM109Roads.crp) · [安装和验证说明](assets/README.md)

三个版本均为独立交叉口测试资产，任选一个放入 Addons/Assets，无需原放置插件。精细版需单独启用 [Harmony](https://steamcommunity.com/sharedfiles/filedetails/?id=2040656402) 和 [Node Controller Renewal](https://steamcommunity.com/sharedfiles/filedetails/?id=2472062376)，内含盘龙柱及 [16 个岔口的端部偏移预设](docs/ncr.svg)。另两版无需上述模组。已针对实机照片中的岔口折面和端头相交调整路网，通过离线回读检查。预览来自 Blender，修订版尚待一代客户端复测。完成[实机验收 #22](https://github.com/lilyjem/cities-assets/issues/22)后再推进[通用资产工具和游戏模组](https://github.com/lilyjem/cities-assets/issues/1)。

| 内容 | 入口 |
| --- | --- |
| 可编辑场景 | [Yanan.blend](model/Yanan.blend) · [场景分层与重建](model/README.md) |
| 外观 | [侧视](preview/layers.png) · [全线俯视](preview/plan.png) · [盘龙柱](preview/pier.png) |
| 旧版放置插件 | [安装、快捷键及限制](game/README.md) · [实机验收表](docs/checklist.md) |
| 路网 | [坐标、来源、授权与标高依据](data/README.md) |

## 本地验证

使用 Python 3.10 或更高版本，无需第三方 Python 库。直接运行下列命令检查数据、三维净宽、游戏路网和内嵌模型。未构建安装包时跳过压缩包检查。

```sh
python3 layout.py
python3 -m unittest discover -s tests -v
```

## 构建旧版放置插件

使用 .NET SDK 11、Python 3 和 Bash。将本地游戏的 Assembly-CSharp.dll、ColossalManaged.dll、ICities.dll、UnityEngine.dll 放在仓库根目录的 libs/ 下，或通过环境变量指向程序集目录。

```sh
ManagedDllDir="/path/to/Cities_Data/Managed" ./build.sh
```

脚本从已保存的地图数据生成 game/Yanan.txt，编译 .NET Framework 3.5 插件，用本地程序集读取内嵌路网并测试压缩包。产物为 dist/Yanan109.zip。游戏 DLL 不会打包或上传。调试期间只在测试城或副本中放置。

道路数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供。
