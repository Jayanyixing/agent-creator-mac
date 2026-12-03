# 可选 PDF 叠图与重打比对

两版图纸需要定位改动时，使用 OmniCAD v1.3.0 的 `pdf-compare`。本技能通过[可选依赖清单](../scripts/requirements-pdf-overlay.txt)引用上游发布的 wheel，并固定其 SHA-256。DXF 验收和交付版本校验可以独立运行。[上游发布说明](https://github.com/Haruhi764/OmniCAD-Skill/releases/tag/v1.3.0)

## 对齐并比较一页

在图纸目录创建 `controls.json`，填写两版页面上同一组固定点。优先选本轮未改动的轴网交点，至少三对，前三点不共线。坐标以旋转后可见裁切框左下角为原点，单位为 PDF 点（72 pt = 1 英寸）。下例数值仅演示格式，实际点位及容差按图纸选取。

```json
{
  "reference": [[72,72],[360,72],[72,288]],
  "generated": [[74,72],[362,72],[74,288]],
  "tolerance_pt": 0.5
}
```

以下示例使用 uv，按需在隔离环境中运行。将 `skill_dir` 设为当前客户端的技能目录。输出目录须使用新名称；两份文件的页码均从 1 开始。

```sh
skill_dir="$HOME/.codex/skills/cad-creator-mac"
uv run --no-project --isolated --python 3.12 --with-requirements "$skill_dir/scripts/requirements-pdf-overlay.txt" \
  python -m omnicad pdf-compare "改前.pdf" "改后.pdf" controls.json "叠图-第2页" \
  --reference-page 2 --generated-page 2
```

Antigravity 的全局技能目录为 `~/.gemini/config/skills/cad-creator-mac`。已有独立 Python 3.10+ 环境时，也可用该环境的 `python -m pip install -r "$skill_dir/scripts/requirements-pdf-overlay.txt"` 安装，再直接执行同一条 `python -m omnicad pdf-compare` 命令。

查看 `differences.json` 中的输入哈希、页面尺寸、配准缩放和差异，再用 `overlay.png` 定位增删的线条和文字。需要局部图时追加 `--crop LEFT BOTTOM RIGHT TOP`。配准允许缩放，核对定比例图时仍要在原始 PDF 上量取已知尺寸。扫描页或缺少可比路径时，报告会提示改做逐页视觉复核；安装 Poppler 后可输出对应的页面预览。复杂裁剪、透明内容及字体外观也应查看原页。

**退出状态。** v1.3.0 产出比对报告后返回 2，报告中的 `review_required` 为真。调用方须同时检查本次新目录中的报告及所需输出；参数解析错误也可能返回 2。叠图完成后由审图者解释差异。

## 复核同版重打的外观

相同布局、纸幅及比例的两次打印预期外观一致时，可用 Poppler 在相同分辨率将每页渲染为 PPM，然后比较整组文件。只有线宽、线型或字形变化时，路径坐标仍可能吻合。以下命令把像素差异定位到页；在原始 PDF 上放大检查对应位置。分辨率以下的细节需要提高 DPI 重测。

```sh
print_check=$(mktemp -d) &&
  mkdir "$print_check/first" "$print_check/second" &&
  pdftoppm -r 150 -cropbox "第一次打印.pdf" "$print_check/first/page" &&
  pdftoppm -r 150 -cropbox "第二次打印.pdf" "$print_check/second/page" &&
  diff -qr "$print_check/first" "$print_check/second"
```

`diff` 返回 0 表示同分辨率下各页渲染相同，1 表示存在差异。记录复核意见时，按[交付版本校验](delivery-review.md)关联本次实际查看的文件和页码。
