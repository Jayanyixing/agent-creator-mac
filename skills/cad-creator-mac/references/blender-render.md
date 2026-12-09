# SKP 到 Blender 导入、实时 MCP 控制与渲染

支持两套无缝衔接的执行方式：**Live 实时操控桌面 Blender（`blender` MCP）** 与 **无界面后台出图（`blender_render.py`）**。更完整的建模/材质/动画/QA 等 28 个子技能已全量内置在 [blender-skills/](../blender-skills/)，入口与 5.x API 规则见 [blender-core](../blender-skills/blender-core/SKILL.md) 与 [api-changes-5x.md](../blender-skills/blender-core/references/api-changes-5x.md)。建筑室内外的相机、灯光、材质、陈设和植物配景要点见[建筑与室内 Blender 参考库](../blender-library/index.md)。

## 1. 本地 MCP 环境与防冲突配置

- **端口分配（关键）**：SketchUp `su_mcp` 默认监听 `127.0.0.1:9876`，`mcp-for-blender` 默认也是 `9876`。两者同时运行时，SketchUp 保持 `9876`，Blender MCP 固定用 `9877`。
  1. 运行 `uvx mcp-for-blender install-addon` 安装 Blender 插件（位于 `~/Library/Application Support/Blender/<版本>/scripts/addons/`），在 Blender 偏好设置中启用，并把插件端口设为 `9877`。
  2. 在客户端注册名为 `blender` 的 MCP：`uvx` 写绝对路径，参数为 `mcp-for-blender --port 9877`，并设环境变量 `BLENDER_PORT=9877`。各客户端的命令和超时设置见[客户端配置](client-setup.md#mcp-注册)。
  3. 运行 `uvx mcp-for-blender update` 后，插件端口可能恢复默认值。此时在桌面 Blender 右侧 `N` 面板的 **MCP for Blender** 中把 Port 改回 `9877`。
- **端口安全**：两个桥接端口都没有身份验证，只监听 `127.0.0.1`。

## 2. 从 SKP 导出中间文件

- **优先用 `sketchup` MCP 的 `export_for_render`**：在目标目录生成米制 Y-up `<name>.obj`、`.mtl`、贴图文件夹、`<name>_cameras.json` 与 `<name>_lights.json`（临时将组/组件继承材质烘焙到面后回滚，不改原 `.skp`）。
- **未注册 `sketchup` MCP 但运行 SU MCP Bridge 时**：向 `127.0.0.1:9876` 发 `export_for_render` JSON 行请求；也可在 SketchUp 桌面端 **文件 → 导出 → 三维模型** 导出 `.obj` / `.glb` / 二进制 `.fbx`。
- **避坑要点**：
  - **不要导出 `.dae`（Collada）**：Blender 5.0 起已永久移除原生 Collada 导入器；SketchUp ASCII FBX 亦无法在 Blender 读取。
  - 数百 MB 级大模型（如 300 MB+ 建筑组团）导出 OBJ 耗时 3–5 分钟，须将 `SKETCHUP_MCP_TIMEOUT` 设至 `300–600` 秒。

## 3. 路由：Live MCP 控制 vs 无界面脚本

| 场景 | 首选路线 | 说明 |
|---|---|---|
| 需要实时看桌面 Blender 视口、交互调相机/灯光/材质 | **Live MCP**（`blender` MCP） | 先确认 Blender 已打开且监听 `9877`；用 `get_scene_info` / `execute_blender_code` / `look` 操作并看图 |
| 大体量 OBJ 初次导入、批量多机位出图、无人值守后台渲染 | **无界面 CLI**（[blender_render.py](../scripts/blender_render.py)） | 自动启用 Apple Silicon `METAL` GPU Cycles、修补 OBJ 材质、保存 `.blend` 并输出 PNG |

- **Live MCP 调用共享脚本（推荐，零重复代码）**：在 `execute_blender_code` 内可直接导入 `blender_render` 把模型拉进当前桌面窗口，或实时调当前打开的场景：
  ```python
  import sys; sys.path.insert(0, "<skill_dir>/scripts")  # 换成本技能目录的绝对路径
  import blender_render
  # 导入到当前桌面窗口并保存 .blend：
  blender_render.run("/path/to/model.obj", save_blend="/path/to/scene.blend")
  # 或直接对桌面已打开场景切换鸟瞰/调日光并渲染：
  blender_render.run(camera="birdseye", sun_elevation=24, output="/path/to/out.png")
  ```
  Live 中导入 OBJ、glTF、FBX 或 USD 默认追加到当前场景。单独查询当前场景用 `blender_render.run(info=True)`，查询指定文件会在独立后台进程读取。只有任务明确要求替换当前工程且已妥善保存工作时，传 `replace_scene=True`；Live 中打开另一份 .blend 也需要这一参数。导入文件时的替换相当于 **文件 → 新建** 一个空文件：未保存的场景数据会丢失，但偏好设置和已启用的插件保持不变，MCP 连接不会中断。

  每次 `execute_blender_code` 都在新命名空间执行，按需 `import`；改过脚本文件后加 `importlib.reload(blender_render)`；调 `look` 检查视口结果。

## 4. 无界面控制命令（`blender_render.py`）

支持 `.obj`（自动读同目录 `*_cameras.json` / `*_lights.json`、修补 `Kd` sRGB→线性色值、修正 `Roughness=1.0` 与透明玻璃/水体 `Thin Wall`）、`.glb`/`.gltf`、`.fbx`、`.usd`/`.usdz` 与 `.blend`：

```bash
# 1) 首次导入 OBJ，保存 .blend 并用 Cycles Metal GPU 出图
python3 "$skill_dir/scripts/blender_render.py" "/path/to/model.obj" \
  --save-blend "/path/to/scene.blend" -o "/path/to/render.png" --samples 64 --width 1600

# 2) 基于 .blend 快速切换机位/日光/引擎出图（免重读大 OBJ）
python3 "$skill_dir/scripts/blender_render.py" "/path/to/scene.blend" \
  --camera birdseye -o "/path/to/birdseye.png" --samples 64 --width 1600

python3 "$skill_dir/scripts/blender_render.py" "/path/to/scene.blend" \
  --eye "53,40,1.8" --target "25,51,5.0" --fov 46 \
  --sun-elevation 24 --sun-rotation 55 -o "/path/to/courtyard.png" --samples 64 --width 1600
```

- 常用参数：`--info`、`--camera <名称|auto|birdseye>`、`--engine CYCLES|BLENDER_EEVEE`、`--samples`、`--width` / `--height`、`--exposure`、`--sky-strength`、`--no-sky`。
- 若需桌面人工继续调整，运行 `open -a Blender /path/to/scene.blend`；Blender 打开后 MCP `9877` 会自动连上。

## 5. 验收核对与全套子技能路由

- 自检：`python3 "$skill_dir/scripts/blender_render.py" --self-test` 返回 `SELF_TEST_OK`。Blender 不在默认位置时，设 `BLENDER_BIN` 为其可执行文件。
- 数据回读：核对 `BLENDER_OK:` JSON（网格/材质/相机/边界框/是否命中 `METAL`）或 Live `get_scene_info` / `blender-skills/blender-core/scripts/env_report.py`。
- 视觉检查：Live 模式用 `look`，批量出图先确认进程退出码为 0，再打开本轮 PNG（或调用 `blender-skills/blender-asset-qa/scripts/qa_check.py` 与 `review_shots.py` 做几何/法线/UV/贴图审计）。
- 需要细分任务（如 `blender-pbr-materials`、`blender-lighting-lookdev`、`blender-time-of-day`、`blender-geometry-nodes`、`blender-rendering` 等）时，从 [blender-core](../blender-skills/blender-core/SKILL.md) 按表路由加载对应子技能；运行其内置脚本时以 `<skill_dir>/blender-skills` 作为 `<skills_dir>`（目录约定见[客户端配置](client-setup.md#技能目录)）。
