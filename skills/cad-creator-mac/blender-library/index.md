# 建筑与室内 Blender 参考库

这里收录 12 篇 Blender 专项指南，内容覆盖建筑可视化、相机、灯光、材质、场景摆设、植物配景、环境与合成，用于 Blender 建模和出效果图时补充制作要点。它们取自 [arjun988/blender-skills](https://github.com/arjun988/blender-skills/tree/904f095d8f36a6e72adaebb08d07f884a074743d) 1.3.0（MIT，见 [LICENSE](LICENSE)），经 tripo2blender 整理版收入。

## 使用规则

- 这些指南只有文字说明，不带脚本。执行时用 [blender_render.py](../scripts/blender_render.py) 和 [blender-skills/](../blender-skills/) 中的脚本；写或排错 `bpy` 以 [api-changes-5x.md](../blender-skills/blender-core/references/api-changes-5x.md) 和 [bpy-patterns.md](../blender-skills/blender-core/references/bpy-patterns.md) 为准。
- 文中的 “via MCP” 指已连接的 `blender` MCP。工具名、菜单和面数预算以实际安装和目标资产为准。
- 尺寸、单位和交付验收沿用 [Blender 渲染](../references/blender-render.md) 和 [跨软件衔接](../references/pipeline-handoff.md)。
- 每篇的 `guide.md` 是入口，其表格中的 `references/...` 是同目录下的细节资料，按需读取。

## 按任务选读

| 任务 | 指南 |
| :--- | :--- |
| 建筑室内外效果图的整体流程、尺度、相机和灯光 | [archviz](archviz/guide.md) |
| 镜头焦段、构图、景深、漫游镜头 | [camera-cinematography](camera-cinematography/guide.md) |
| HDRI、日光、人工照明、体积光和氛围 | [lighting](lighting/guide.md) |
| 材质、灯光与相机反复对照直到质感正确 | [lookdev](lookdev/guide.md) |
| 木、石、混凝土、金属、玻璃、织物等材质与程序化磨损 | [materials](materials/guide.md) |
| 门窗、栏杆、家具五金等硬表面构件的倒角、布尔与修改器 | [hard-surface](hard-surface/guide.md) |
| 用几何节点或修改器生成楼体、道路、地形、管线 | [procedural-modeling](procedural-modeling/guide.md) |
| 室内外陈设、物件密度和叙事化摆放 | [set-dressing](set-dressing/guide.md) |
| 树木、灌木、草地与植物配景 | [vegetation-artist](vegetation-artist/guide.md) |
| 模块化建筑套件、地形与场景构图 | [environment-artist](environment-artist/guide.md) |
| 大场景的集合、链接与覆盖 | [scene-assembly](scene-assembly/guide.md) |
| 渲染通道、调色、辉光与成图输出 | [compositing](compositing/guide.md) |

## related-skills 名称对照

指南元数据中 `related-skills` 的名称按下表找：

| 名称 | 位置 |
| :--- | :--- |
| archviz、camera-cinematography、lighting、lookdev、materials、hard-surface、procedural-modeling、set-dressing、vegetation-artist、environment-artist、scene-assembly、compositing | 本目录同名文件夹 |
| rendering | [blender-rendering](../blender-skills/blender-rendering/SKILL.md) |
| geometry-nodes | [blender-geometry-nodes](../blender-skills/blender-geometry-nodes/SKILL.md) |
| texture-workflow | [blender-texturing](../blender-skills/blender-texturing/SKILL.md)、[blender-texture-baking](../blender-skills/blender-texture-baking/SKILL.md) |
| uv-workflow | [blender-retopology-uv](../blender-skills/blender-retopology-uv/SKILL.md) |
| blender-modeler、prop-artist、vehicle-artist | [blender-hardsurface-modeling](../blender-skills/blender-hardsurface-modeling/SKILL.md) |
| qa-review、asset-optimization | [blender-asset-qa](../blender-skills/blender-asset-qa/SKILL.md)、[blender-game-optimization](../blender-skills/blender-game-optimization/SKILL.md) |
| lod-pipeline | [blender-game-optimization](../blender-skills/blender-game-optimization/SKILL.md) |
| animation | [blender-animation](../blender-skills/blender-animation/SKILL.md) |
| vfx-fx | [blender-simulation](../blender-skills/blender-simulation/SKILL.md)、[blender-weather-fx](../blender-skills/blender-weather-fx/SKILL.md) |
| realistic-style、horror-style | 未收录；按 [lighting](lighting/guide.md) 与 [blender-time-of-day](../blender-skills/blender-time-of-day/SKILL.md) 处理 |

## 与上游的差异

- 只收录与建筑、室内、景观出图相关的 12 篇及共用的 [asset-pipeline.md](references/asset-pipeline.md)，正文与参考资料未改写。
- [procedural-modeling](procedural-modeling/guide.md) 中指向 `geometry-nodes` 的引用改为本技能的 [blender-geometry-nodes](../blender-skills/blender-geometry-nodes/SKILL.md)。
