# 客户端目录与 MCP 注册

## 技能目录

`<skill_dir>` 指本技能 `SKILL.md` 所在目录的绝对路径。以本次加载的 `SKILL.md` 实际路径为准；未知时按客户端查下表。命令行示例写作 `"$skill_dir"`，运行前先设置变量，例如 `skill_dir="$HOME/.claude/skills/cad-creator-mac"`。内置 Blender 子技能里的 `<skills_dir>` 是 `<skill_dir>/blender-skills`。

| 客户端 | 用户级技能目录 |
| :--- | :--- |
| Codex | `~/.codex/skills/cad-creator-mac` |
| Claude Code | `~/.claude/skills/cad-creator-mac` |
| Google Antigravity | `~/.gemini/config/skills/cad-creator-mac` |
| Gemini CLI | `~/.gemini/skills/cad-creator-mac` |
| Hermes | `~/.hermes/skills/cad-creator-mac` |

更新仓库后，在 Mac 的仓库根目录运行 `./install.sh`，把技能同步到上表中已存在的客户端目录。脚本先备份旧版本，并保留已安装的 `mcp/photoshop/node_modules`。可先加 `--dry-run` 预览，或用 `--client claude` 等参数只装指定客户端。

## MCP 注册

各 MCP 的安装步骤见对应指南：[cad-dxf](headless-dxf.md#首次配置-mcp)、[sketchup](sketchup-mcp.md#配置与连接)、[blender](blender-render.md#1-本地-mcp-环境与防冲突配置)、[photoshop](photoshop-mcp.md#首次配置)。注册名固定为 `cad-dxf`、`sketchup`、`blender`、`photoshop`，命令中的可执行文件和脚本都写绝对路径。下面先把路径存进变量，再按客户端注册。

```sh
dxf_python=/path/to/autocad-mcp/.venv/bin/python
dxf_server=/path/to/autocad-mcp/server.py
su_node="$(command -v node)"
su_server=/path/to/sketchup-mcp/server/index.mjs
uvx_bin="$(command -v uvx)"
```

**Codex**

```sh
codex mcp add cad-dxf -- "$dxf_python" "$dxf_server"
codex mcp add sketchup --env SKETCHUP_MCP_TIMEOUT=600 -- "$su_node" "$su_server"
codex mcp add blender --env BLENDER_PORT=9877 -- "$uvx_bin" mcp-for-blender --port 9877
```

大模型导出和渲染较慢，在 `~/.codex/config.toml` 的 `[mcp_servers.sketchup]` 与 `[mcp_servers.blender]` 下加 `tool_timeout_sec = 600`。

**Claude Code**

```sh
claude mcp add --scope user --transport stdio cad-dxf -- "$dxf_python" "$dxf_server"
claude mcp add --scope user --env SKETCHUP_MCP_TIMEOUT=600 --transport stdio sketchup -- "$su_node" "$su_server"
claude mcp add --scope user --env BLENDER_PORT=9877 --transport stdio blender -- "$uvx_bin" mcp-for-blender --port 9877
```

长时间渲染前，可在启动 Claude Code 的环境里设 `MCP_TOOL_TIMEOUT=600000`（毫秒）。

**Gemini CLI 与 Antigravity**：把下列条目合并到 Gemini CLI 的 `~/.gemini/settings.json` 或 Antigravity 的 `~/.gemini/config/mcp_config.json` 中已有的 `mcpServers`，并替换为实际绝对路径。

```json
"cad-dxf": {"command": "/abs/autocad-mcp/.venv/bin/python", "args": ["/abs/autocad-mcp/server.py"]},
"sketchup": {"command": "/abs/node", "args": ["/abs/sketchup-mcp/server/index.mjs"],
             "env": {"SKETCHUP_MCP_TIMEOUT": "600"}},
"blender": {"command": "/abs/uvx", "args": ["mcp-for-blender", "--port", "9877"],
            "env": {"BLENDER_PORT": "9877"}}
```

**Hermes**：沿用 [Photoshop 示例](photoshop-mcp.md#首次配置)的格式，即 `hermes mcp add <名称> --command <绝对路径> --env KEY=VALUE --args <参数>`。

```sh
hermes mcp add cad-dxf --command "$dxf_python" --args "$dxf_server"
hermes mcp add sketchup --command "$su_node" --env SKETCHUP_MCP_TIMEOUT=600 --args "$su_server"
```

Blender 的参数里有 `--port`。若 Hermes 把它当作自己的选项而报错，就在 Hermes 的 MCP 配置中把参数写成 `mcp-for-blender`、`--port`、`9877` 三项。

注册后重新加载 MCP 或开启新会话，确认工具已出现：`drawing_summary`、`ping`、`get_scene_info`、`photoshop_ping`。

## 已验证范围

cad-dxf、sketchup 和 photoshop 已在 Codex 中实测。Blender MCP 已在 Codex、Claude Code 和 Antigravity 中配置，并实测过 `get_scene_info` 与 `execute_blender_code`。其余组合按各客户端的注册格式编写，尚未逐一实测；首次使用时先调用一次只读工具确认连接。
