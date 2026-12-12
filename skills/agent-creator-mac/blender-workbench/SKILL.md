---
name: blender-workbench
description: 在 Blender 中按照片或已确认样件复刻、局改和验收实物模型。适合异型轮廓、孔口厚度、局部隆起、接缝和材质过渡争议，需要同机位叠图、特征点投影或剖面实测时使用。
license: MIT
---

# 按参考复核实物模型

核对款号、正反方向、客户指出的部位和允许改动的范围。优先保留已有行业技能里的尺寸、结构和交付约定。此处只补充测量和验收。室内空间的轴线、尺寸来源和通行净距见[空间复刻](../blender-reference-scene/SKILL.md)。

## 把照片变成可复查的观察

1. 选一个能看清问题的角度，再选一个能区分遮挡与真实形状的角度。标记可见特征、可信尺度、未拍到的面。单张照片只能约束一个投影。原图冲突时先核对款号、镜像、透视和版本。
2. 先用稳定特征配准相机。保持焦距、裁切、输出尺寸和视角不变，用同一组视图保存改前和改后证据。别把要检查的偏差本身用作配准基准。仅作风格参考时不用逐像素拟合。
3. 对照整体轮廓、问题区近照和低角度侧影。看灰模、掠射光与成品材质。如果差异只出现在贴图版，先排查法线、UV 接缝和贴图高光。轮廓接近仍可能存在局部台阶或错误厚度。
4. 局改只触及有证据的区域，复看连接处、背面、负空间、纹理走向和未改区域。异型边、翼面与非对称开口按各自原图判断。看不到的细节标为推断。

## 按疑点选择工具

将 `skill_dir` 设为上级 `agent-creator-mac` 安装目录。使用保存文件时优先独立后台进程。需要未保存的现场数据时先确认当前窗口和对象，见 [MCP](../references/blender-mcp.md)。

- [拍摄、遮罩和特征点](references/inspection.md)给出 `scene_probe.py` 和 `compare.py` 的完整用法。只复查几何时用 `--no-render`。对照透明轮廓或人工核对的遮罩，用 `regions` 单独检查问题区，用 `landmarks` 对照可见点。检查实际的 `overlay.png` 和 `side_by_side.png`。无有效遮罩时保留图像审阅，缺失指标留空。重排包围盒会掩盖尺寸或偏移，保留原始结果。
- [局部剖面](scripts/section_probe.py)适用于能沿对象局部 +Z 看到的口沿、凸缘和肩部。在局部 XY 面给定中心和递增半径，先在边界内取样，再跨过怀疑的凸起延伸到外侧稳定面。以下仅为示例坐标。

```sh
runner="$skill_dir/blender-skills/blender-core/scripts/run_in_blender.py"
probe="$skill_dir/blender-workbench/scripts/section_probe.py"
python3 "$runner" --blend model.blend "$probe" -- \
  --object Body --center 0 0 --radii 0.9 0.95 1 1.05 1.1 1.15 --samples 72 > sections.json
```

每条剖面沿局部 −Z 取第一次命中，记录 `z`、相对起点的最高抬升 `rise`、高于首尾连线的最大值 `bulge` 和相邻线段最大转角 `turn_deg`。距离沿用对象局部单位。非等比缩放会影响角度，在对齐并应用变换的副本测量。透视照片不能直接给出毫米值。保留相同半径、步长和角度比较不同版本。用 `--angles 0 30 60` 替代 `--samples` 检查局部扇区。非圆截面可分区移动中心或改看真实切面。

只有已有公差时才选用 `--max-rise`、`--max-bulge` 或 `--max-turn-deg`，并在 `--` 之前加 `--require-pass`。无门限时 `pass` 为 `null`。采样漏空见 `missing_deg`，有门限时漏空或超限均不能通过。剖面读数无法验证内外壁厚度。厚度要在相同断面定位内外两面，按约定法向测距离，检查最薄处和各个转折点。

## 交付前

分别记录[网格检查](../blender-skills/blender-asset-qa/SKILL.md)、参考图及局部实测、灰模和材质目检、[最终导出文件回读](../blender-skills/blender-interchange-qa/SKILL.md)的结论。只有 `ok=true` 说明运行完成，验收看 `pass`、警告、漏项和原图证据。仅走查时保留原件。只交 GLB 时把工作截图与报告留在交付目录外。

```sh
python3 "$runner" --blend model.blend --tool qa_check --require-pass -- --objects Body --profile render
python3 "$runner" --blend model.blend --tool check_export --require-pass -- \
  --file model.glb --source-objects Body --require uv materials textures
```

替换示例对象为本次完整导出集合，按实际材质约定选检查项。用于工程制造时另核对实测尺寸、壁厚及工艺约束。

`scene_probe.py`、`compare.py` 与检查参考来自 [1Pio/blender-workbench](https://github.com/1Pio/blender-workbench/tree/540a658915cd345748a7eb7cece6a57bc0e670cb)，保留 [MIT 许可](LICENSE)。局部剖面工具由本项目实现。
