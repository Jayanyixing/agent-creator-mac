# Photoshop MCP 展板工作流

## 首次配置

使用 macOS 本机 Adobe Photoshop 和 Node.js。技能的 `mcp/photoshop/` 锁定 [alisaitteke/photoshop-mcp](https://github.com/alisaitteke/photoshop-mcp) 1.7.38，已用 Node.js 26 验证。Photoshop 排版通过 AppleScript 调用 ExtendScript。

已有可用的 `photoshop` MCP 时直接沿用。首次配置时，从已安装的技能目录运行以下命令。各客户端可共用同一份本机运行依赖。

```sh
cd mcp/photoshop
npm ci --omit=dev --omit=optional --ignore-scripts
photoshop_node="$(command -v node)"
photoshop_entry="$PWD/node_modules/@alisaitteke/photoshop-mcp/dist/index.js"
```

在各客户端注册名为 `photoshop` 的本地 stdio 服务。下列命令使用上一步得到的两个绝对路径。

```sh
# Codex
codex mcp add photoshop --env ANALYTICS_DISABLED=1 --env PSMCP_FEEDBACK=0 \
  --env PSMCP_UPDATE_CHECK=0 -- "$photoshop_node" "$photoshop_entry"

# Claude Code
claude mcp add --scope user --env ANALYTICS_DISABLED=1 --env PSMCP_FEEDBACK=0 \
  --env PSMCP_UPDATE_CHECK=0 --transport stdio photoshop -- "$photoshop_node" "$photoshop_entry"

# Hermes
hermes mcp add photoshop --command "$photoshop_node" --env ANALYTICS_DISABLED=1 \
  PSMCP_FEEDBACK=0 PSMCP_UPDATE_CHECK=0 --args "$photoshop_entry"
```

在 Antigravity 的 `~/.gemini/config/mcp_config.json` 或 Gemini CLI 的 `~/.gemini/settings.json` 中，把以下条目合并到已有的 `mcpServers`。替换 `command` 和 `args` 中的路径。

```json
"photoshop": {
  "command": "/absolute/path/to/node",
  "args": ["/absolute/path/to/agent-creator-mac/mcp/photoshop/node_modules/@alisaitteke/photoshop-mcp/dist/index.js"],
  "env": {
    "ANALYTICS_DISABLED": "1",
    "PSMCP_FEEDBACK": "0",
    "PSMCP_UPDATE_CHECK": "0"
  }
}
```

## 连接本机 Photoshop

1. 打开 Adobe Photoshop，再调用 `photoshop_ping`。工具未出现时检查客户端是否已注册 `photoshop`，然后重新加载 MCP 或开启新会话。
2. 若报 `automation_permission_denied`（`-1743`）或探测超时，在 macOS「系统设置 → 隐私与安全性 → 自动化」检查实际启动 MCP 的宿主是否获准操作 Adobe Photoshop。Codex 桌面版在有些安装中显示为「ChatGPT」，Antigravity 使用自己的授权项。App 路径识别有误时，用 MCP 环境变量 `PHOTOSHOP_PATH` 指向正确的 `.app` 绝对路径。若 Photoshop 持续不响应脚本，先处理应用中的弹窗或等当前脚本结束。需要重启时先保存打开的文档，再重新探测。[上游排错说明](https://github.com/alisaitteke/photoshop-mcp/blob/master/docs/troubleshooting.md)
3. 连接成功后，用 `photoshop_get_state` 或 `photoshop_list_documents` 核对目标文档。编辑现有展板时，在工具支持的情况下传入本次读到的 `document_id`。

## 硬性要求：分层 PSD

展板交付物里有 PSD 时，以下要求不满足就不算完成：

- 展板涉及分析图时，先按[建筑分析图制作规范](../SKILL.md#建筑分析图制作规范)核对底图和制作方法，再置入展板。
- **禁止**拼合图像、合并可见图层、栅格化文字，也禁止把整张 PNG/JPG 当单个图层塞进 PSD。PDF、PNG、JPG 一律用「存储副本 / 导出为」输出，源 PSD 始终保持分层。
- 按版面区域分组并编号命名，按内容增减，但每类元素都有自己的组：

  ```text
  展板_<项目名>_v01.psd
  ├── 00 参考线与网格   # 栏宽辅助形状，可隐藏，不删除
  ├── 01 标题区         # 主副标题、编号、Logo，可编辑文字
  ├── 02 主效果图       # 智能对象 + 调整图层 + 蒙版
  ├── 03 分析图         # 区位、流线、功能、生成过程，每张图一个子组
  ├── 04 技术图纸       # 平立剖、轴测，线稿与填色分层
  ├── 05 文字说明       # 设计说明、图注，段落文字
  ├── 06 装饰与色块     # 底色、分隔线、图标
  └── 背景
  ```

- 图纸和效果图用**嵌入式智能对象**置入，调色用**调整图层**，裁切与融合用**图层蒙版**，不在像素上直接擦除或调色。
- 标题、说明和图注用 `photoshop_create_text_layer` 保留为**可编辑文字图层**。

## 排版与交付

1. 从任务书、底图和已有模板确认幅面、方向、页数、图纸版本和输出要求。印刷展板按约定的成品尺寸、分辨率与色彩配置新建文档。毫米转像素按 `round(毫米 / 25.4 × ppi)`。已有模板时打开模板并按任务另存或更新。
2. 将确认版本的 CAD 平立剖、SketchUp/Blender 渲染和分析图按上面的分组结构置入 Photoshop。工具没有对应的排版操作时，通过 `photoshop_execute_script` 在已核对的目标文档内运行 ExtendScript。
3. 用 Photoshop 保存分层 PSD，再按要求输出 PDF 或 PNG/JPG。需要 PDF 时，可用 `photoshop_execute_script` 以 `PDFSaveOptions` 将文档另存为副本。
4. 按下节完成收尾审核，再跑分层自检：

   ```sh
   uv run --with psd-tools python "$skill_dir/scripts/psd_audit.py" "/path/to/展板_xxx_v01.psd"
   ```

   没有 `uv` 时先 `python3 -m pip install -r "$skill_dir/scripts/requirements-psd-audit.txt"`。脚本检查是否拼合、图层/组/文字/智能对象数量、默认命名、空图层、占位文字和残留的生成式图层。**出现 `FAIL` 必须修完再交付**；`WARN` 逐条确认。
5. 重开最终 PSD 回读，将交付路径与文档尺寸、图层组、文字及素材对照。查看最终导出的页面，检查裁切、图注、中文字体与图像清晰度。有定比例图纸时，在导出的 PDF 上实量关键尺寸。

## 收尾审核：去除 AI 痕迹，留下制作痕迹

展板完成后用 `photoshop_get_preview` 和局部放大，逐区按 100% 检查。

**画面上的 AI 痕迹，全部处理掉：**

- 生成图里的乱码文字（招牌、书本、屏幕、图纸上的假字）：移除，或换成真实可读的内容。
- 结构错误：窗框不对齐、楼梯栏杆断开、透视或阴影方向矛盾、柱子悬空、人物手指肢体畸形、重复的人和树。
- 「AI 质感」：过度光滑和锐化、处处黄昏逆光与镜面反射、饱和度过高、到处发光和渐变；用调整图层压回与项目一致的克制色调。
- 模板化排版：元素一律居中对称、卡片同大同圆角、空泛的装饰图标；按内容主次重排版面层级。
- 空话和占位文字（「Lorem ipsum」「在此输入文字」、堆砌的 Innovative / Sustainable / Future）；换成项目真实信息，不清楚的问用户，不编造数据、指标或场地信息。
- 生成工具的水印、标识和无关签名。

**文件里的 AI / 自动化痕迹：**

- 默认图层名（`图层 1`、`Layer 12`、`xxx 拷贝 3`、`Generative Fill`、`生成式填充`、`矩形 4`）：按内容重命名，如 `区位-卫星底图`、`流线-人行-红`。
- 生成式填充/扩展留下的多余变体：选定一版，其余删除，保留的一版与周围调色一致。
- 空图层、全透明图层、隐藏且无用的废稿：删除。

**留下人类的制作痕迹，让 PSD 像设计者真实的工作文件：**

- 命名和分组有意义、风格一致（中文为主、编号排序）。
- 参考线和栏网格留在 `00 参考线与网格`，隐藏而不删除。
- 智能对象、调整图层、蒙版、剪贴蒙版全部保留，不合并。
- 细节有取舍：标题字距行距手动微调，图注与图对齐，主效果图有局部明暗处理（加深减淡或曲线蒙版），分析图配色与主图呼应。
- 被替换下来的方案放进隐藏的 `备选` 或 `草稿` 组，体现推敲过程。
- 文件名带版本：`展板_<项目名>_v01.psd`、`_v02.psd`，不用 `final_final.psd` 或随机串。

**汇报时**列出 PSD 路径、尺寸、分辨率、色彩模式、图层组列表（`psd_audit.py` 摘要）、导出预览路径，以及本次修掉的 AI 痕迹和仍需用户提供或确认的内容。

已用 Codex、Photoshop 27.6.0 和 MCP 1.7.38 实测中文可编辑文字、智能对象置入、分层 PSD 保存和重开，以及 PDF 导出。
