# 上海延安东路立交独立资产测试版

| 文件 | 用途 |
| --- | --- |
| [PM109.crp](../dist/PM109.crp) | 主版本，内含盘龙柱、远景网格和材质 |
| [PM109Roads.crp](../dist/PM109Roads.crp) | 对照版本，仅包含同一路网，排查龙柱或材质问题时使用 |

每个文件都是独立交叉口。两者都不含代码，无需 Yanan109 插件。请先单独测试主版本。右行路网，实尺约 1,316 × 892 米。道路数据 © [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供，详见[线位说明](../data/README.md)。

## 穿模修订版

旧版照片中存在岔口折面、护栏横穿车道和双幅引道端头相交。本次为原版道路重新布点，16 处分合流口前后各一段等高，四组高架接口中心距统一为 28 米。外接端尚未接路时出现断头提示属于预期，立交内部出现同样提示需记录位置。

![西侧引道与分流口修订对比](../docs/west.svg)

退出游戏后用同名文件替换旧包，在测试城空地重新放置。已建成的道路不会随文件更新而重排。建议先不启用路网修改模组，方便对比实际效果。

若仍有局部问题，可在存档副本中试用 [Node Controller Renewal](https://steamcommunity.com/sharedfiles/filedetails/?id=2472062376) 调整路口端部偏移与坡度。[Network Anarchy](https://steamcommunity.com/sharedfiles/filedetails/?id=2862881785) 的碰撞开关用于放置限制。两者均为可选工具，本包未包含模组配置，也未验证与它们组合运行的效果。

## 实机检查

1. 退出一代，将 **PM109.crp** 复制到下列位置，启动游戏，在内容管理器的资产页启用。若盘龙柱单独列出，请一并启用。测试时禁用旧放置插件。
   - Windows `%LOCALAPPDATA%\Colossal Order\Cities_Skylines\Addons\Assets`
   - macOS `~/Library/Application Support/Colossal Order/Cities_Skylines/Addons/Assets`
2. 使用新的右行测试城，解锁高速道路，准备约 1,500 × 1,000 米连续平整空地。到道路的交叉口分类中找「上海 · 延安东路立交 · 龙柱」。
3. 以默认高度 0 米放置。龙柱为同包的装饰物，原版交叉口在整体放置高差小于 1 米时才放置装饰物。检查中央、北侧汇入和西侧分流，尤其注意游戏自动生成的支柱。
4. 东西高架从约 8 米接出，南北高架从约 20 米接出。分别连接四条地面来路和去路。完成[通车和存读档检查](../docs/checklist.md)。
5. 如果主版本未出现或无法摆放，退出后换成纯路网文件复测。保留错误截图、版本号和游戏日志中的资产名称与报错。避免在缺少资产时覆盖正式存档。

## 验证边界

两份文件均已在本地用一代托管包读取器回读，校验元数据、中文标题和组件。原版路径反序列化读回 318 段道路。离线资源表用占位对象提供原版道路、物品分类及装饰物，未执行 Unity 渲染、实际道路创建或寻路。独立的 Python 测试逐项校验包内数据、网格索引、曲线采样、314 个共享节点和 12 个高架流向。用包内控制点近似采样，检查非共节点路段在高差小于 6 米处的边缘间距、分合流夹角与桥面高程。假定主线和地面道路半宽 8 米、匝道半宽 4 米，245 个高架节点各预留 4 米桥墩半径，离线未检出下层道路侵入。实际路口裁切、支柱尺寸、龙柱盖梁衔接、寻路和存读档仍待实机确认。

一代的 IntersectionAI 以路网方式放置，建筑尺寸字段设为零，实际范围由路径决定。装饰编辑区域为 64 × 64 格。此包保留外围引道，不将编辑区域视作已验证的摆放上限。尚未确认能否在原版资产编辑器里完整重新保存。

## 重建

在仓库根目录设置游戏程序集目录并运行。使用 .NET SDK 11、Bash、Python 3.10+，无需运行游戏。仅在进程内对旧版纯托管程序集做架构兼容处理，不改写原 DLL。脚本调用游戏的包写入与读取方法，并独立解析最终输出。

```sh
ManagedDllDir="/path/to/Cities_Data/Managed" ./assets/build.sh
```

如改动模型，先以 Blender 5.3 运行 `blender -b --factory-startup --python-exit-code 1 -P assets/mesh.py` 生成装饰物近景和远景网格。图集使用本项目的 Blender 预览图。道路资源名依据 [NetworkSkins 中的道路列表](https://github.com/boformer/NetworkSkins/blob/master/NetworkSkins/Net/NetTextureUtils.cs)核对。道路分类采用 [Small Road](https://community.simtropolis.com/forums/topic/69634-custom-street-lights-and-other-light-props/)，交叉口菜单由 RoadsIntersection 指定。

本地程序集静态检查记录为 `ev_7cb2d0625323a16dbfbdca2c6f8de8b5ed3c154059e71a067122b139c7c533ca`（ColossalManaged.dll）与 `ev_4c70f793559e44ca6c32271fa1c4b83c116be4d57719e4249eb7fa250e7f600a`（Assembly-CSharp.dll）。字段和行为另经本地 PackageHelper、BuildingDecoration、BuildingTool 及 IntersectionAI 相关方法核对。
