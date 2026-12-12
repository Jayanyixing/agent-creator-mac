---
name: blender-reference-scene
description: 使用建筑照片、室内透视图、平立剖或实测资料在 Blender 复刻空间。用于相机匹配、墙体与洞口定位、柜体分格、净距复核和多角度一致性检查。
license: MIT
---

# 从参考资料复刻空间

1. 按空间、视图和版本整理依据。图纸和测量值注明来源。把估计尺寸单独记录，未拍到的转角、墙后与柜内保留为未知。视觉参考只决定被指定的外观。遇到冲突，用已批准的资料约束对应构件并记录差异。
2. 以完成地面和两条可靠基线建立坐标系。优先从带尺寸的平面或立面确定尺度，锁定层高、净宽和开口。没有可靠长度时先用相对比例，不能承诺真实毫米精度。先在灰模匹配消失线、相机高度、焦距和移轴，再固定相机。把一条已知尺寸或另一个视角留作独立验证。
3. 从墙、地、顶、门窗到固定家具和设备，按可编辑对象构建。同一墙段的分格以共同的起点、间距和收边驱动，末端核对总宽。检查柜门开启、台面进深、设备嵌入与通行间隙。CAD 或 SKP 是设计源文件时，涉及变更的部分按[跨软件衔接](../references/pipeline-handoff.md)同步。
4. 用原机位全景、重点区域等比例裁图、正交立面或平面交叉核对。门洞看两侧完成面，柜体看分缝和转角收口，灯槽看剖面与遮挡。先解决几何和相机，再调光材。对照第二机位验证近大远小与遮挡顺序。成品从最终路径重开。

## 可复查的尺寸

将 `skill_dir` 设为上级 `agent-creator-mac` 安装目录。通过 [Workbench](../blender-workbench/references/inspection.md) 获取测量对象的世界坐标包围盒。把临时报告写在项目工作目录下，每次使用新的目录。

```sh
blender="/Applications/Blender.app/Contents/MacOS/Blender"
"$blender" -b --factory-startup --disable-autoexec room.blend --python-exit-code 1 \
  --python "$skill_dir/blender-workbench/scripts/scene_probe.py" -- \
  --objects LeftJamb RightJamb Cabinet --no-render --out audit-01
python3 "$skill_dir/blender-reference-scene/scripts/check_dimensions.py" \
  audit-01/scene-probe.json dimensions.json
```

`dimensions.json` 示例中的数字仅演示字段。按本项目已知基准确定尺度和公差。

```json
{
  "mm_per_unit": 1000,
  "checks": [
    {"name":"洞口净宽","axis":"X","from":["LeftJamb","max"],"to":["RightJamb","min"],
     "basis":"known","target_mm":900,"tolerance_mm":2,"source":"实测记录 A"},
    {"name":"柜体深度","axis":"Y","from":["Cabinet","min"],"to":["Cabinet","max"],
     "basis":"inferred","target_mm":600,"source":"侧面照片估计"}
  ]
}
```

- 每项测量为沿世界轴的 `to − from`，单位毫米。负值提示方向或投影重叠，结合其余两轴判断。对同一对象取最小面和最大面可测总长。仅适用于与坐标轴对齐且测量面位于包围盒边界的构件。斜墙、曲面、局部凹口需在副本对齐截面或直接测对应点。不能把整体包围盒当通行净空。
- 场景有单位时用 `scale_length` 换算，显式比例不符会报错。场景为 `NONE` 时必须给出经核实的 `mm_per_unit` 才能检查。视口与渲染几何可能不同，检查报告中的实例与修改器警告。
- `known` 需要绝对公差。`inferred` 仅报告偏差，不参与验收。退出码 0 表示所有已知检查通过，3 表示超差或没有已知检查，2 表示资料错误或报告未完成。核对 `run_id`、源文件和实际视图，保留未确认项。

交付渲染图时复查灯光、玻璃、木纹方向、贴图尺度和边缘裁切。交付交换格式时再做[独立回读](../blender-skills/blender-interchange-qa/SKILL.md)。
