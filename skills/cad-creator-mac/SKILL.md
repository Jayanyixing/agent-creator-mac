---
name: cad-creator-mac
description: 在 macOS 上完成 CAD 制图、SketchUp 建模、Blender 渲染与 Photoshop 展板。用户提到 AutoCAD、DWG、DXF、AutoLISP、国标制图、出图打印、SketchUp、SKP、Blender、效果图渲染、展板或 PSD，或需要核对图纸尺寸、改图范围与交付版本时使用。DXF 用 cad-dxf MCP 或 ezdxf 无界面处理并经 AcCoreConsole 转 DWG；已有 DWG、原生三维实体与布局打印用 AutoCAD 桌面和 AutoLISP；SketchUp MCP 建模并保存原生 SKP；Blender 5.2+/5.3 支持 SKP 导入、Metal Cycles/EEVEE 渲染、Live MCP、28 个内置 3D 子技能及建筑室内出图参考库；Photoshop MCP 排版并交付分层 PSD。内置 GB/T 机械与建筑制图规范、DXF 验收、交付版本校验和可选 PDF 叠图。
license: MIT
---

# macOS CAD、SketchUp、Blender 与 Photoshop 展板

`<skill_dir>` 指本文件所在目录的绝对路径；命令行示例写作 `"$skill_dir"`，运行前先设好该变量。各客户端的目录和 MCP 注册见[客户端配置](references/client-setup.md)。

## 选择路线

| 任务 | 路线 | 指南 |
| :--- | :--- | :--- |
| 常规 2D DXF 新建、查询、批量修改、结构审计 | 无界面：`cad-dxf` MCP；没有 MCP 时用已可用的 `ezdxf` | [无界面 DXF](references/headless-dxf.md) |
| 规则 DXF 交付原生 DWG | 无界面：[dxf_to_dwg.py](scripts/dxf_to_dwg.py) 调用 AutoCAD 自带的 `AcCoreConsole` 转存并只读回读，不启动桌面端 | [无界面 DXF](references/headless-dxf.md) |
| 保留既有布局、块、外参和样式的 DWG 改图；AutoCAD 原生三维实体；按既有布局交互打印；用户明确要求操作 AutoCAD 桌面端 | AutoCAD 桌面 + AutoLISP；用户指定 AutoLISP 或原生打印工序时照做 | 下文 [AutoCAD 桌面操作](#autocad-桌面操作) |
| SketchUp 几何、墙体、门窗、群组、材质、场景，交付 SKP | `sketchup` MCP 通过 Ruby API 操作活动模型 | [SketchUp MCP](references/sketchup-mcp.md) |
| SKP 导入 Blender，场景构建与出图 | [blender_render.py](scripts/blender_render.py)：无界面 CLI，或在 Live MCP 中调用 `blender_render.run(...)`；SketchUp 用 `9876`，Blender MCP 用 `9877` | [Blender 渲染](references/blender-render.md) |
| 其他 Blender 5.2+/5.3 任务：建模、雕刻、拓扑 UV、PBR、烘焙、几何节点、绑定、动画、布料、毛发、日夜天气、仿真、风格化、剪辑、引擎导出、资产 QA | 加载 [blender-core](blender-skills/blender-core/SKILL.md)，按其路由表调用 [blender-skills/](blender-skills/) 中的子技能；`<skills_dir>` 即 `<skill_dir>/blender-skills` | 写或排错 `bpy` 时查 [api-changes-5x.md](blender-skills/blender-core/references/api-changes-5x.md) 与 [bpy-patterns.md](blender-skills/blender-core/references/bpy-patterns.md) |
| Blender 建筑、室内、景观建模与出图的制作要点：相机构图、灯光、材质、陈设、植物配景、环境、大场景组织、合成 | 先按上两行选执行路线和脚本，再从[参考库索引](blender-library/index.md)按任务读对应指南 | 参考库只有文字说明；`bpy` 写法以 blender-core 的 5.x 规则为准 |
| 建筑、室内、竞赛及客户汇报展板 | 默认用 `photoshop` MCP 连接本机 Photoshop；**硬性交付分层 PSD**（禁止拼合），完成后做去 AI 痕迹审核并跑 [psd_audit.py](scripts/psd_audit.py)，按需导出 PDF 或预览图 | [Photoshop 展板](references/photoshop-mcp.md) |
| 跨软件衔接，如 CAD 底模 → SketchUp → Blender → 展板 | 每次交接都核对单位、已知尺寸和源文件版本 | [跨软件衔接](references/pipeline-handoff.md) |

## 开工前

1. **检查所需工具。** 按所选路线确认工具可用：
   - 无界面 DXF：有 `drawing_summary` 工具，或 `python3 -c "import ezdxf"` 成功。
   - DXF→DWG：能找到 `AcCoreConsole`，或已设 `ACCORECONSOLE_BIN`。
   - AutoCAD 桌面：客户端有桌面控制工具，且能读到目标 AutoCAD 窗口。
   - SketchUp：`ping` 和 `model_info` 都有响应。
   - Blender：Live 模式下 `get_scene_info` 有响应；无界面运行时 `blender_render.py --self-test` 通过，并能找到 Blender。
   - Photoshop：`photoshop_ping` 有响应。
2. **工具缺失时先说明。** 告诉用户缺什么，以及对应指南里的配置方法。不要擅自改用另一条路线交付不同的格式或文件；用户同意后再换路线。
3. **记下验收依据。** 从需求中记下目标文件、单位、修改范围、交付格式和关键尺寸。已有文件按用户要求原位更新或另存副本；不改动与任务无关的内容。

## CAD 工程图规则

- 新建工程图，或用户未指定完整制图规范时，按[国标制图规范与分级验收](references/gb-drafting-standards.md)落实幅面、线宽、图层、字高和标注。机械零件图还要画全剖视后壁轮廓；建筑图还要核对轴号、标高和索引符号。验收按 L1–L4 门禁执行。
- 局部改图沿用原图标准，保留无关的图层、布局、块、外参和样式。
- 先从需求记下关键几何、实体类型、语义图层和输出格式，作为验收依据。
- 建筑局部改图先对齐底模，再按[建筑改版与出图验收](references/gb-drafting-standards.md#建筑改版与出图验收)核对受影响的图纸、模型和说明。

## 验收与交付

- **关键位置或局部修改范围**：按批准底图或任务书写 [DXF 验收规则](references/dxf-qa.md)，核对轴线端点、弧墙半径、标高文字或同源改图范围。移动墙或轴线时核对端点坐标。
- **正式交付 DWG、DXF、PDF 或 PSD**：对准备复核的文件建立[交付版本记录](references/delivery-review.md)，注明布局、页码和检查项。完成 DWG 重开、尺寸实测和 PDF 视觉检查后再验证版本；文件有变化就重新复核。
- **对照两版 PDF**：按[可选 PDF 叠图](references/pdf-overlay.md)逐页对齐并定位差异。线宽、字体和打印比例按最终纸面核验；预期外观一致的重打件可逐页渲染比对。
- **展板 PSD**：必须是分层 PSD，不得拼合或栅格化文字。交付前按[收尾审核](references/photoshop-mcp.md#收尾审核去除-ai-痕迹留下制作痕迹)逐区去除 AI 痕迹、保留制作痕迹，并用 [psd_audit.py](scripts/psd_audit.py) 自检，`FAIL` 清零后再交付。
- **可编辑 SKP**：按 [SketchUp 建模与验收](references/sketchup-mcp.md#建模与验收)从最终路径重开并检查。

## AutoCAD 桌面操作

1. 用[桌面操作指南](references/desktop-runners.md)聚焦 AutoCAD（2027 版的 bundle ID 是 `com.autodesk.AutoCAD2027`）。
   - 在开始页先打开目标文件，或为新图选择符合单位的样板。
   - 新建图纸时，若当前活动文档已有实体，必须先新建空白图（公制优先 `acadiso.dwt`），不得在上一轮遗留的图纸上续画或覆盖。
   - 修改前回读完整路径、`CTAB`、`TILEMODE`、`CVPORT` 和 `INSUNITS`，确认图面单位、空间、WCS/UCS 和目标对象。注意：当前在布局标签内时，也可能正在视口里编辑模型空间。
   - 按用户要求原位更新、另存或建立副本。
2. 从可访问性树定位 `commandPane` 下的 `cmdInput`。确认目标窗口和提示符空闲后，原样输入一条命令或完整的单行表达式，核对文本与焦点，再按一次 `Return`。空输入框上的 `Return` 可能重复上一条命令。
3. 简单操作可直接用 AutoLISP。多实体修改按[批量脚本与失败恢复](references/batch-workflow.md)先加载助手，再执行本次任务。脚本写入前核对上下文，记录返回结果，恢复临时变量，并把本次操作放进一个撤销组。
4. 用 `cmdHistory` 或可见提示符核对结果。遇到弹窗、文档切换或结果不明时，刷新窗口状态，先读回已有改动，再决定是否重试。无法聚焦到确切的图纸时，暂停发送命令。
5. 按 [AutoLISP 与文件操作](references/autocad-operations.md)保存和验证。
   - 重开 DWG/DXF，核对关键坐标、尺寸、空间、图层和原生实体类型。
   - PDF 检查同版实际页面的图幅、比例、字体、线型、线宽和裁切。
   - 交付 DWG 时核对重开后的首屏。
   - 打印带尺寸的工程图时，按[出图验收](references/gb-drafting-standards.md#建筑改版与出图验收)比对实际标注读数，并在定比例视图中量取最终 PDF 上的纸面距离。

## 完成汇报

按以下内容如实汇报，没执行的检查不写成通过：

- 交付文件的绝对路径；
- 实际完成的检查和达到的验收级别（L1–L4）；
- 未核实的项目及原因；
- 需要用户确认或补充的参数，如材料、公差、规范版本或待复核尺寸。
