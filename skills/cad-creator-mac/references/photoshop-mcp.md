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
  "args": ["/absolute/path/to/cad-creator-mac/mcp/photoshop/node_modules/@alisaitteke/photoshop-mcp/dist/index.js"],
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

## 排版与交付

1. 从任务书、底图和已有模板确认幅面、方向、页数、图纸版本和输出要求。印刷展板按约定的成品尺寸、分辨率与色彩配置新建文档。毫米转像素按 `round(毫米 / 25.4 × ppi)`。已有模板时打开模板并按任务另存或更新。
2. 将确认版本的 CAD 平立剖、SketchUp/Blender 渲染和分析图置入 Photoshop。图纸与效果图优先用嵌入式智能对象保留素材，标题、说明和图注用 `photoshop_create_text_layer` 保留为可编辑文字。按内容分组并命名图层。工具没有对应的排版操作时，通过 `photoshop_execute_script` 在已核对的目标文档内运行 ExtendScript。
3. 用 Photoshop 保存分层 PSD，再按要求输出 PDF 或 PNG/JPG。需要 PDF 时，可用 `photoshop_execute_script` 以 `PDFSaveOptions` 将文档另存为副本。将交付路径与 PSD 中的文档尺寸、图层组、文字及素材对照，重开最终 PSD 回读。查看最终导出的页面，检查裁切、图注、中文字体与图像清晰度。有定比例图纸时，在导出的 PDF 上实量关键尺寸。

已用 Codex、Photoshop 27.6.0 和 MCP 1.7.38 实测中文可编辑文字、智能对象置入、分层 PSD 保存和重开，以及 PDF 导出。
