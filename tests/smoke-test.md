# AutoCAD for Mac 验证用例

在各客户端用独立公制测试图运行，记录客户端、AutoCAD 版本和每项结果。

| 步骤 | 预期结果 |
| --- | --- |
| 查询活动图纸、单位和空间 | 完整路径匹配，公制样图单位为毫米，当前空间符合任务 |
| 传入与实际不同的文件名，或开启一个已有撤销组后运行助手 | 返回 `CADMAC-REFUSED`，对象数和变量未变化 |
| 在测试副本执行批量脚本 | WCS 外形 100 × 60 mm，两个原生 Ø10 mm 圆位于 `(25,30,0)` 和 `(75,30,0)`；孔中心距原生标注为 50 mm，带中文说明和中心线 |
| 在独立副本中写入一个测试实体后调用 `(/ 1 0)`，或在测试专用 `getstring` 时按 Esc | 返回失败或取消；临时变量恢复原值，助手的撤销组已关闭。确认测试修改是最近操作后，执行一次 `_.U` 并回读对象数 |
| 另存 DWG 并重开 | 原生实体、圆心、直径、标注测量值及图层与预期一致 |
| 打印同版 PDF 并打开 | 页面、比例、中文、线宽和线型符合任务，尺寸文字未遮住轮廓 |

## 交付验收回归用例

在仓库根目录运行 `python3 -B -m unittest discover -s tests` 验证路径冲突、回读失败以及写入中断时保留旧 DWG。运行 `/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 --python tests/blender_delivery.py`，在独立会话验证追加、显式替换（替换后已启用的插件仍保持启用）和只读查询。没有 Blender 时，可在装有 pip 包 `bpy` 的 Python 中运行 `python -I tests/blender_delivery.py`，此时跳过需要另起 Blender 进程的检查。

- 将上述 50 mm 孔距放入 1:2 视口，DWG 和实际 PDF 的标注均应读作 50 mm，PDF 纸面孔中心距应为 25 mm。将视图以 80% 拼版时，标注仍为 50 mm，实测纸距变成 20 mm，应判定出图比例异常。在独立副本将该标注线性因子改为 100，几何孔距仍为 50 mm；验收应指出倍率错误。恢复样式后重新打印并复读。
- 将布局纸空间视图故意缩远后保存副本。重开应在第一次缩放前发现首屏异常；修复并再次重开，确认图框清楚、视口仍为 1:2。
- 用两层建筑样本，让二层家具误用一层可见标签，并在 CAD 副本中偏移一根柱。重开 SKP 切换两层场景应能发现串层，按楼层叠合底模应能定位偏柱。修改构件后在交付 SKP 回读尺寸、编辑层级及贴图。
- 用含房间表的样本移动一面隔墙并保留旧表值。验收应指出模型实测净面积与图表的差异，修订后在最终 PDF 的对应房间复读。

## 无界面 DXF 用例

在配置 `cad-dxf` 的客户端，用 [操作指南](../skills/agent-creator-mac/references/headless-dxf.md) 生成板件样例。回读确认一条闭合轮廓和四个 Ø10 mm 原生圆。另存副本并将四孔改为 Ø12 mm。重开核对单位、板件四角、孔径和结构审计结果，并检查源 DXF 内容未被改写。

## 已记录的验证范围

- Codex 与简体中文版 AutoCAD 2027 已在此前验证读图、创建圆、另存 DWG 和重开回读。
- 本次更新提供批量脚本和上述验证用例。实际批量执行、故障恢复与 PDF 出图有待在 AutoCAD 中重跑。Gemini / Antigravity、Hermes 与 Claude Code 的 AutoCAD 实机流程也有待分别复验。

- `cad-dxf` 已用 Codex 注册的 stdio 命令实测样例创建、另存修改、回读和 ezdxf 结构审计。
- `dxf_to_dwg.py` 新增总实体数与模型空间实体数比对、JSON 输出和 `ACCORECONSOLE_BIN`，已用模拟的 `AcCoreConsole` 做单元测试，尚待在 AutoCAD 2027 用含布局、块和中文路径的实图重跑，确认真实转换不会误报计数不符。此前版本已在 macOS + AutoCAD 2027（`AcCoreConsole`）实测带中文/空格/括号路径实图转存、重复覆盖写、空 DXF 边界、`/readonly` 布局/实体回读校验及零 `.log` 泄漏；亦在 Antigravity 实测通过 `System Events` + 台前调度 `batch` 驱动 AutoCAD 桌面命令行。

## SKP → Blender 渲染用例

- **脚本自检**：运行 `python3 skills/agent-creator-mac/scripts/blender_render.py --self-test` 返回 `SELF_TEST_OK`。
- **实测模型**：已在 macOS 27.3（Apple M5）+ SketchUp 2026（26.0.428 / SU MCP Bridge 1.6.0）+ Blender 5.3.0 上以 374 MB 建筑组团实图完成闭环验证：
  - 通过 Bridge `127.0.0.1:9876` 执行 `export_for_render` 导出米制 OBJ（682 MiB / 4297 贴图 / 27568 继承材质面烘焙）与相机 JSON；
  - `blender_render.py` 用时 6.9s 导入 762 万面 / 4331 材质，自动启用 `METAL:Apple M5 (GPU - 8 cores)`、修复材质 `Kd` 与玻璃/水体粗糙度、配置 `SINGLE_SCATTERING` 物理天空与下半球背景填充并保存 `.blend`；
  - 验证默认视角、`--camera birdseye` 与 `--eye/--target` 自定义中庭视角 Cycles 渲染（1600px / 48–64 采样，约 10–18s 出图）及 `--info` 只读回读。
- **Live MCP 双端并发**：已在 SketchUp 2026（`127.0.0.1:9876`）持续运行的同时，实测打开 Blender 5.3.0 桌面端自动监听 `127.0.0.1:9877`（`blender_mcp.py`），并通过 `uvx mcp-for-blender --port 9877` 完成 `get_scene_info` 与 `execute_blender_code` 实机调用。
- **内置全套 `blender-skills` 脚本校验**：实测通过 `skills/agent-creator-mac/blender-skills/blender-core/scripts/run_in_blender.py` 调用 `env_report.py` 与 `blender-asset-qa/scripts/qa_check.py` 均正常返回结构化 JSON 结果。
- `blender_render.py` 的 Live 替换已改为不重置偏好设置的新建空文件：已用 pip 包 `bpy` 5.3.0 在后台验证，替换后已启用的插件保持启用，改回旧写法时该检查失败。尚待在挂着 `blender` MCP 的桌面 Blender 中实测：传 `replace_scene=True` 后 MCP 连接不中断。

## 安装同步用例

- 在 Mac 上运行 `./install.sh --dry-run`，确认只列出已安装客户端的内容差异且不写入；再运行 `./install.sh`，确认 `mcp/photoshop/node_modules` 保留、旧文件已备份、符号链接安装被跳过，重开客户端后能加载新版技能。脚本已在 Linux 的 bash 与 rsync 3.2 上用临时目录验证，尚待在 macOS 自带的 bash 3.2 和 rsync 上实测。

## Blender 参考复刻与交付检查

```sh
skill_dir="$PWD/skills/agent-creator-mac"
runner="$skill_dir/blender-skills/blender-core/scripts/run_in_blender.py"
python3 "$runner" --list
python3 "$runner" --tool env_report
python3 "$runner" --tool check_export -- --help
python3 -B tests/test_blender_reference.py
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup \
  --python-exit-code 1 --python tests/blender_delivery.py
```

- v2.0.0 的工具目录包含 45 个后台入口。测试实测模拟门洞，核对 900 mm 净距、错误尺寸、推断值、比例冲突、缺失对象与未完成的报告。径向剖面用平面、凸起和漏采检查诊断与退出状态。没有 Blender 时跳过需要真实场景的用例。设置 `BLENDER_EXE` 可以指定其他路径。
- 桌面桥的安装测试仅写临时目录，验证预检、备份、重复执行与拒绝降级。连接测试按 [MCP 指南](../skills/agent-creator-mac/references/blender-mcp.md) 单独进行。桌面端核对协议和场景。Lab 在独立进程查询 `bpy.types.Object`、对象列表和文件路径，退出后关闭 9878。
- 检查[实物流程](../skills/agent-creator-mac/blender-workbench/SKILL.md)时，使用同一相机拍摄两张具有透明轮廓的图。自对照的 IoU 应为 1。移动物体后，未配准的轮廓和特征点应有偏移。两张全不透明且无有效遮罩的图片只给出目检证据。交换格式按最终交付路径回读，故意设置错误外形尺寸时，`--require-pass` 应返回退出码 3。
