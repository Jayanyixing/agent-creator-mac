# Agent-creator-mac

`agent-creator-mac` 仓库提供 macOS 上的 `$agent-creator-mac` 技能，支持无界面 DXF、AutoCAD 原生 DWG 编辑与出图、SketchUp 建模、Blender 5.2+/5.3 建模与渲染、建筑汇报 PPT 设计及 Photoshop 展板。CAD 工作流内置 GB/T 制图规范、批量事务助手与 L1–L4 分级验收。可安装在 Codex、Claude Code、Google Antigravity、Gemini CLI 和 Hermes 等客户端。

---

## 核心特性

- **CAD 工作流**提供无界面 DXF 和 AutoCAD for Mac 桌面操作。原生 DWG 编辑保留既有样式、块和外参，亦可创建 AutoCAD 三维实体或使用原生布局打印。
- **关键几何验收**可按批准坐标核对轴线或墙线两端，并核查圆弧半径、标高文字、线长与标注，支持比对同源 DXF 的改动范围。[DXF 验收指南](skills/agent-creator-mac/references/dxf-qa.md)
- **交付版本校验**把复核过的布局、页码和检查项关联到 DWG、DXF 或 PDF 的 SHA-256，交付时列出有变化或缺失的文件。[版本校验指南](skills/agent-creator-mac/references/delivery-review.md)
- **可选 PDF 叠图**使用 OmniCAD v1.3.0 对齐两版矢量 PDF，标出线条及文字差异。同版重打可逐页比较渲染外观。[PDF 叠图与重打比对](skills/agent-creator-mac/references/pdf-overlay.md)
- **SketchUp 与 Blender** 通过本机 Ruby 扩展建模并保存原生 SKP。[渲染脚本](skills/agent-creator-mac/scripts/blender_render.py) 把导出模型送入 Blender，支持 Apple Silicon Metal Cycles。内置 [EL4CTEO/blender-skills 2.0.0](https://github.com/EL4CTEO/blender-skills/releases/tag/v2.0.0) 的 32 项技能和 45 个后台工具，按任务调用。保留 [arjun988/blender-skills](https://github.com/arjun988/blender-skills) 的 12 篇[建筑可视化指南](skills/agent-creator-mac/blender-library/index.md)。
- **实物与空间复刻** [实物复核](skills/agent-creator-mac/blender-workbench/SKILL.md) 集成 [1Pio/blender-workbench](https://github.com/1Pio/blender-workbench) 的轮廓、局部遮罩、特征点和场景测量工具，另加径向剖面。[空间复刻](skills/agent-creator-mac/blender-reference-scene/SKILL.md) 区分已知和推断尺寸，校验开口、构件与净距。GLB 等交付件可在独立进程中[重新导入核对](skills/agent-creator-mac/blender-skills/blender-interchange-qa/SKILL.md)。
- **建筑汇报 PPT**覆盖按参考排版、原稿局改、字体与艺术字、备注清理、可编辑 PPTX 和带水印的客户 PDF。[PPT 设计与交付指南](skills/agent-creator-mac/architecture-ppt-design/SKILL.md)
- **Photoshop 展板**通过本机 Photoshop MCP 排版 CAD 图、渲染图和必要标注，硬性交付可编辑的分层 PSD（禁止拼合），完成后逐区去除 AI 痕迹、保留制作痕迹，并用 `psd_audit.py` 自检，再按需导出 PDF 或预览图。[展板工作流与各客户端配置](skills/agent-creator-mac/references/photoshop-mcp.md)
- **GB/T 国标制图内置**：涵盖幅面、图框边距与比例（GB/T 14689 / 14690）、机械图线宽（GB/T 17450 / 4457.4）与字高（GB/T 14691 / 14665），以及建筑图线宽组、轴号、标高和索引符号（GB/T 50001 / 50104）、`ByLayer` / 0 层建块铁律、标注三不原则、中文字体统一（防 `???` 与 SHX 混排）、剖视图后壁可见轮廓线规则。
- **安全批量执行与防踩坑**：提供 [batch-task.lsp](skills/agent-creator-mac/scripts/batch-task.lsp) 事务助手，执行前校验活动文档/空间/命令空闲状态，自动包裹撤销组并恢复临时系统变量（如 `OSMODE`、`CMDECHO`）；内置防串图、防 `_AUDIT`/`_PURGE` 交互挂起、打印完成后回读新 PDF等实战护栏。
- **L1–L4 分级验收与熔断**：从脚本回执（L1）、实体数量（L2）、重开结构审计（L3）到同版 PDF 视觉交叉审查（L4）闭环把关；同类错误连续 3 次或上下文异常自动熔断排查。

建筑改版可按[出图验收](skills/agent-creator-mac/references/gb-drafting-standards.md#建筑改版与出图验收)核对底模、尺寸与同版图纸；交付时检查 DWG 重开首屏、SKP 分层场景及可编辑构件。

## 工作方式选择

| 任务场景 | 推荐路线 | 说明 |
| :--- | :--- | :--- |
| 常规 2D DXF 新建、查询、批量修改、结构审计 | **无界面路线**（`cad-dxf` MCP / `ezdxf`） | 无需打开 AutoCAD，执行快、纯数据回读准确 |
| 已有 DWG 原位改图（保留布局/块/外参/样式） | **AutoCAD 桌面路线**（桌面操作 + AutoLISP） | 完整保留 DWG 原生编辑语义 |
| 原生三维实体、复杂交互命令、原生 PDF 打印 | **AutoCAD 桌面路线**（桌面操作 + AutoLISP） | 支持线宽层次打印、中文字体与原生布局出图 |
| 规则 2D 工程图需交付真实 DWG | **无界面转换**（生成 DXF → `AcCoreConsole` 转 DWG） | 生成原生 DWG，并以只读模式回读单位、实体数量和布局 |
| SketchUp 几何与房间建模、材质、场景、SKP 交付 | **SketchUp 路线**（`sketchup` MCP + SU MCP Bridge） | 直接调用 SketchUp Ruby API |
| SKP 渲染、Blender 建模或批量交付 | [渲染脚本](skills/agent-creator-mac/scripts/blender_render.py) 与 [Blender 核心](skills/agent-creator-mac/blender-skills/blender-core/SKILL.md) | 后台批处理、桌面桥 9877 或可选 Lab 9878 |
| 按照片复刻、局部改形或室内尺寸复核 | [实物复核](skills/agent-creator-mac/blender-workbench/SKILL.md) 或[空间复刻](skills/agent-creator-mac/blender-reference-scene/SKILL.md) | 保持参照机位，分开复查几何、外观与交付文件 |
| 建筑方案汇报、PPT 原版精修、预览水印 | **建筑 PPT 路线** | [设计指南](skills/agent-creator-mac/architecture-ppt-design/SKILL.md)，交可编辑 PPTX，可另出 PDF |
| 建筑、室内与客户汇报展板 | **Photoshop 路线**（`photoshop` MCP） | 在本机 Photoshop 排版，保存分层 PSD，并按需导出 PDF 或预览图 |

---

## 安装

新装可将仓库中的 [skills/agent-creator-mac](skills/agent-creator-mac) 复制到下表的技能目录。已装旧版的客户端请直接用安装器迁移，不要先手工复制或用对话安装。

| 客户端 | 用户级技能目录 |
| :--- | :--- |
| Codex | `~/.codex/skills/agent-creator-mac` |
| Claude Code | `~/.claude/skills/agent-creator-mac` |
| Google Antigravity | `~/.gemini/config/skills/agent-creator-mac` |
| Gemini CLI | `~/.gemini/skills/agent-creator-mac` |
| Hermes | `$HERMES_HOME/skills/agent-creator-mac`（未设置时为 `~/.hermes/skills/agent-creator-mac`） |

**在命令行安装到 Codex**

```bash
git clone https://github.com/Jayanyixing/agent-creator-mac.git
cd agent-creator-mac
./install.sh --client codex
```

安装到 Google Antigravity 时，从仓库根目录运行 `./install.sh --client antigravity`。

**更新已安装的客户端**

拉取新版本后，在仓库根目录运行 `./install.sh`，把技能同步到本机所有已安装的客户端。脚本先把旧版本备份到 `~/.local/state/agent-creator-mac/backups/`，并保留已安装的 Photoshop MCP 依赖。原技能名为 `cad-creator-mac`；安装器会迁移至新名称，并保留旧的 Photoshop MCP 路径，不保留重复的技能入口。若已经手工装了新版而新旧目录并存，先检查两份目录是否有自定义内容、MCP 配置指向哪份；备份后将手工复制的新目录移出技能搜索目录，再运行迁移。

```bash
./install.sh --dry-run          # 预览每个客户端的差异
./install.sh                    # 同步全部已安装的客户端
./install.sh --client claude    # 新装或只更新 Claude Code
```

各客户端的技能目录与 MCP 注册命令见[客户端配置](skills/agent-creator-mac/references/client-setup.md)。

**在 Codex 对话中新装**

> 安装这个 Skill <https://github.com/Jayanyixing/agent-creator-mac/tree/main/skills/agent-creator-mac>

### 启用 Photoshop MCP

技能的 [`mcp/photoshop/`](skills/agent-creator-mac/mcp/photoshop) 包含 Photoshop MCP `1.7.38` 的依赖清单和锁文件。已有可用的 `photoshop` MCP 时可直接沿用。

1. 首次配置时，进入已安装的技能目录下的 `mcp/photoshop/`，运行 `npm ci --omit=dev --omit=optional --ignore-scripts`。
2. 在所用客户端注册名为 `photoshop` 的本地 MCP。[Codex、Antigravity、Claude Code、Gemini CLI 和 Hermes 配置说明](skills/agent-creator-mac/references/photoshop-mcp.md#首次配置)
3. 打开 Photoshop，再调用 `photoshop_ping` 验证连接。若提示自动化权限问题，在 macOS「系统设置 → 隐私与安全性 → 自动化」核对启动 MCP 的应用是否获准控制 Photoshop。

---

## 环境要求

- **无界面 DXF 路线**：已配置 `cad-dxf` MCP（基于 [id0o0bi/autocad-mcp](https://github.com/id0o0bi/autocad-mcp)）或本机可用的 Python `ezdxf` 环境。配置步骤见 [headless-dxf.md](skills/agent-creator-mac/references/headless-dxf.md)。
- **AutoCAD 桌面路线**：macOS + Autodesk AutoCAD 桌面版（已在简体中文版 AutoCAD 2027 验证）+ 客户端可用的 macOS 桌面操作工具（如 Codex Computer Use、Antigravity `computer-use` MCP、Hermes `computer-use` 或 Claude 桌面版的 computer use）。
- **SketchUp 路线**需要 SketchUp 桌面版、SU MCP Bridge Ruby 扩展及客户端配置的 `sketchup` MCP。安装、连接和建模说明见 [sketchup-mcp.md](skills/agent-creator-mac/references/sketchup-mcp.md)，已在 macOS SketchUp 2026 上验证。
- **Blender** 需要 macOS 上的 Blender 5.2 或 5.3。已在 5.3.0 实测。后台渲染与 [Blender 核心](skills/agent-creator-mac/blender-skills/blender-core/SKILL.md) 无需 MCP。[桌面桥与 Blender Lab](skills/agent-creator-mac/references/blender-mcp.md) 分别配置，安装技能不会自动启用服务。图片比对脚本用 `uv run --python 3.12` 加载固定版本的依赖。[SKP 导入出图说明](skills/agent-creator-mac/references/blender-render.md)
- **Photoshop 展板路线**需要 macOS 本机 Adobe Photoshop 与 Node.js。参见 [Photoshop MCP 安装及 macOS 自动化授权](skills/agent-creator-mac/references/photoshop-mcp.md#首次配置)。

---

## 无界面 DXF 转 DWG

需要 Python 3 和带 `AcCoreConsole` 的 AutoCAD for Mac。本流程已在 AutoCAD 2027 上使用。克隆仓库后，在仓库根目录运行：

```bash
python3 skills/agent-creator-mac/scripts/dxf_to_dwg.py "输入 图纸.dxf" "输出 图纸.dwg"
```

默认保存为 DWG 2018 格式，可用 `--version` 指定其他支持的版本。省略输出路径时，脚本在输入文件旁生成同名 DWG。脚本以只读方式重开 DWG，比对单位、布局、总实体数和模型空间实体数；全部一致才替换指定路径上已有的 DWG。结果以 JSON 输出，退出码 0 表示完成，1 表示转换或回读不符，2 表示输入或环境问题。AutoCAD 不在 `/Applications/Autodesk` 下时，用环境变量 `ACCORECONSOLE_BIN` 指定 `AcCoreConsole` 路径。详见 [DXF 工作流](skills/agent-creator-mac/references/headless-dxf.md)。

## DXF 验收与改图比对

在仓库根目录，用装有 `ezdxf` 的 Python 执行以下示例。`check` 按规则验收单份 DXF，`diff` 按允许清单比对同源的改前与改后 DXF。两条命令均生成 JSON 报告。规则和允许清单的写法见 [DXF 验收指南](skills/agent-creator-mac/references/dxf-qa.md)。

```bash
python3 skills/agent-creator-mac/scripts/dxf_qa.py check delivery.dxf --rules rules.json > check-report.json
python3 skills/agent-creator-mac/scripts/dxf_qa.py diff before.dxf after.dxf --policy allowed.json > diff-report.json
```

例如，检查 6000 mm 轴线是否整体偏移时，在规则中填写直线两端的批准坐标和容差；同一份规则还可以按句柄核查弧墙半径和标高文字。

## 核对正式交付的版本

复核开始时记录文件及检查范围，复核后或交付前运行第二条命令。路径相对当前目录，以下示例从仓库根目录运行。

```sh
python3 skills/agent-creator-mac/scripts/delivery_version.py record review-R2.json \
  --review "一层平面.dwg" "布局 A-01，轴线定位" --review "图册.pdf" "第 2 页，标注及纸面比例"
python3 skills/agent-creator-mac/scripts/delivery_version.py verify review-R2.json
```

需要对齐改版前后的 PDF 时，按[可选叠图指南](skills/agent-creator-mac/references/pdf-overlay.md)提供控制点和对应页码。PDF 工具在单独的 Python 环境中运行。

## 使用示例

在支持 Agent Skills 的客户端中调用 `$agent-creator-mac`，或直接说明制图和建模任务。

1. **无界面快速出图（DXF）**
   > 用 `agent-creator-mac` 无界面画一块 120 × 80 mm 的公制底板，四角各一个 Ø10 mm 通孔，按国标分层，生成 DXF 后做结构审计并回读核对。

2. **AutoCAD 桌面绘制国标工程图并打印 PDF**
   > 用 `agent-creator-mac` 在 AutoCAD 中新建公制空白图，绘制双视图法兰底座（含图层、线宽、中心线、45° 剖面线、原生标注和 A3 标题栏），另存 DWG 并开启对象线宽打印黑白 PDF 视觉核验。

3. **安全修改已有 DWG**
   > 用 `agent-creator-mac` 检查当前打开的 AutoCAD 图纸路径、单位与图层，另存副本后把全部 Ø10 mm 安装孔改为 Ø12 mm，更新对应标注并重开回读验证。

4. **SketchUp 建模并保存 SKP**
   > 用 `agent-creator-mac` 在 SketchUp 里建一个 4000 × 3200 mm 的房间，加一扇门和一扇窗，分配材质，创建平面与透视场景后另存 SKP。

5. **SKP 导出至 Blender 并使用 Metal Cycles 渲染**
   > 用 `agent-creator-mac` 把桌面的 `.skp` 模型导出并导入 Blender，启用 Apple Silicon Metal 加速与物理天空，保存 `.blend` 并渲染输出原视角与鸟瞰视角效果图。

---

## 仓库结构

```text
agent-creator-mac/
├── skills/agent-creator-mac/
│   ├── SKILL.md                             # 技能主入口：路由、开工检查、验收与汇报
│   ├── agents/openai.yaml                   # 客户端元数据与默认提示
│   ├── mcp/photoshop/                       # Photoshop MCP 的 npm 清单和锁文件
│   ├── scripts/
│   │   ├── batch-task.lsp                   # AutoLISP 安全事务与撤销组助手
│   │   ├── dxf_qa.py                        # DXF 规则验收与改动范围比对
│   │   ├── delivery_version.py              # 记录和校验正式交付的文件版本
│   │   ├── requirements-pdf-overlay.txt     # 可选 OmniCAD 叠图工具
│   │   ├── psd_audit.py                     # 展板 PSD 分层与 AI 痕迹自检
│   │   ├── requirements-psd-audit.txt       # psd_audit.py 依赖（psd-tools）
│   │   ├── dxf_to_dwg.py                    # macOS AcCoreConsole 无界面 DXF→DWG 转换与校验
│   │   ├── blender_mcp_addon.py             # 检查桌面插件版本，显式安装时备份
│   │   ├── blender_lab_session.py           # 可选的隔离后台会话
│   │   └── blender_render.py                # macOS Blender 导入、相机/天空控制与 Metal Cycles 出图
│   ├── architecture-ppt-design/SKILL.md     # 建筑 PPT 子技能
│   ├── blender-skills/                      # 内置 EL4CTEO/blender-skills v2.0.0 的 32 项技能（MIT）
│   │   ├── blender-core/                    # 入口调度、run_in_blender.py、env_report.py 与 5.x API 速查
│   │   ├── blender-rendering/               # Cycles/EEVEE 批量渲染与合成器
│   │   ├── blender-lighting-lookdev/        # 布光、转台与相机规范
│   │   ├── blender-asset-qa/                # 几何/法线/UV/贴图自动化检查与预览表
│   │   └── ...                              # 其余 24 个专项子技能（建模/材质/节点/绑定/动画/仿真/导出等）
│   ├── blender-workbench/                   # 实物对照、特征点与局部剖面
│   ├── blender-reference-scene/             # 室内复刻、净距与尺寸差异
│   ├── blender-library/                     # 建筑与室内 Blender 参考库：arjun988/blender-skills 12 篇指南（MIT）
│   └── references/
│       ├── client-setup.md                  # 各客户端技能目录与 MCP 注册命令
│       ├── pipeline-handoff.md              # 跨软件衔接与单位对照
│       ├── gb-drafting-standards.md         # GB/T 机械与建筑制图规范、L1–L4 验收
│       ├── headless-dxf.md                  # cad-dxf MCP 与 ezdxf 无界面操作指南
│       ├── dxf-qa.md                        # DXF 验收规则与改图范围格式
│       ├── delivery-review.md               # 复核页码、布局和文件版本
│       ├── pdf-overlay.md                   # 可选的矢量叠图和同版重打比对
│       ├── sketchup-mcp.md                   # SketchUp Ruby 桥接、建模与 SKP 保存
│       ├── blender-mcp.md                   # 桌面桥和可选 Lab 的独立配置
│       ├── blender-render.md                # SKP → Blender 导出、Live MCP 与渲染控制
│       ├── photoshop-mcp.md                 # Photoshop MCP 配置、分层 PSD 硬性要求、去 AI 痕迹审核
│       ├── desktop-runners.md               # Codex / Antigravity / Hermes 桌面操作适配
│       ├── batch-workflow.md                # 批量脚本、故障恢复与熔断纪律
│       └── autocad-operations.md            # AutoLISP 实体读写、中文字体、线型与出图
├── install.sh                               # 同步技能到本机各客户端（备份旧版、保留 Photoshop 依赖）
└── tests/
    ├── smoke-test.md                        # 可复现冒烟测试与验证记录
    ├── test_install.py                     # 新旧技能迁移、备份、MCP 兼容
    ├── test_dxf_qa.py                       # DXF 验收与改图比对
    ├── test_dxf_delivery.py                 # DXF→DWG 回读比对、失败时保留旧 DWG、命令行 JSON
    ├── test_delivery_version.py             # 交付版本记录与校验，含不支持硬链接的磁盘
    ├── test_pdf_overlay.py                  # 可选 PDF 叠图（需安装叠图依赖）
    ├── test_psd_audit.py                    # 展板 PSD 分层自检（需安装 psd-tools）
    ├── test_blender_reference.py            # 参考复刻、实测、漏采与备份
    └── blender_delivery.py                  # 在 Blender 内运行：追加、替换与只读查询
```

---

## 验证与许可证

- 冒烟测试用例与各客户端实测记录见 [tests/smoke-test.md](tests/smoke-test.md)。
- 本项目采用 [MIT](LICENSE) 许可证开源。内置的 [blender-skills/](skills/agent-creator-mac/blender-skills/) 与 [blender-library/](skills/agent-creator-mac/blender-library/) 分别沿用其上游的 MIT 许可证（[blender-skills 许可证](skills/agent-creator-mac/blender-skills/LICENSE)、[blender-library 许可证](skills/agent-creator-mac/blender-library/LICENSE)）。
- Workbench 的两个上游脚本和对应检查指南保留 [MIT 许可](skills/agent-creator-mac/blender-workbench/LICENSE)。[空间复刻思路参考](https://github.com/JZatJZDesign/reference-scene-modeling)，本库独立编写流程与测量代码。Blender Lab 和 MCP for Blender 独立安装，仓库不分发这两个服务或插件。
