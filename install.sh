#!/usr/bin/env bash
# Sync agent-creator-mac into each selected local skill directory.
# Written for the bash 3.2 that ships with macOS.
set -euo pipefail

skill=agent-creator-mac
legacy_skill=cad-creator-mac
repo="$(cd "$(dirname "$0")" && pwd -P)"
src="$repo/skills/$skill"
all_clients="codex claude antigravity gemini hermes"

usage() {
  cat <<'EOF'
用法: ./install.sh [--dry-run] [--client 名称]...

默认更新本机已安装新旧版本的客户端。Hermes 使用当前 HERMES_HOME。
  --client 名称  只处理指定客户端，可重复；未安装时新装。
                 名称: codex, claude, antigravity, gemini, hermes
  --dry-run      只列出将要改动的文件，不写入。

覆盖前把旧版本备份到 ~/.local/state/agent-creator-mac/backups/，
已安装的 mcp/photoshop/node_modules 原样保留。旧名称只保留 Photoshop MCP 兼容路径。
EOF
}

skills_root() {
  case "$1" in
    codex) echo "${CODEX_HOME:-$HOME/.codex}/skills" ;;
    claude) echo "$HOME/.claude/skills" ;;
    antigravity) echo "$HOME/.gemini/config/skills" ;;
    gemini) echo "$HOME/.gemini/skills" ;;
    hermes) echo "${HERMES_HOME:-$HOME/.hermes}/skills" ;;
    *) return 1 ;;
  esac
}

dry_run=0
requested=""
while [ $# -gt 0 ]; do
  case "$1" in
    -n|--dry-run) dry_run=1 ;;
    --client)
      shift
      [ $# -gt 0 ] || { usage >&2; exit 2; }
      skills_root "$1" >/dev/null || { echo "未知客户端: $1" >&2; exit 2; }
      requested="$requested $1" ;;
    -h|--help) usage; exit 0 ;;
    *) usage >&2; exit 2 ;;
  esac
  shift
done

[ -f "$src/SKILL.md" ] || { echo "找不到 $src/SKILL.md" >&2; exit 2; }
command -v rsync >/dev/null || { echo "需要 rsync" >&2; exit 2; }

# Protect both physical node_modules directories and links to shared dependencies.
pending=.migration-pending
excludes=(--exclude 'mcp/photoshop/node_modules' --exclude "$pending" --exclude '__pycache__/' --exclude '.DS_Store')
lock=mcp/photoshop/package-lock.json
backup_root="${XDG_STATE_HOME:-$HOME/.local/state}/$skill/backups/$(date +%Y%m%d-%H%M%S)-$$"

synced=0
for client in ${requested:-$all_clients}; do
  root="$(skills_root "$client")"
  if [ -d "$root" ]; then root="$(cd "$root" && pwd -P)"; fi
  dst="$root/$skill"
  legacy="$root/$legacy_skill"
  previous="$dst"
  if [ -f "$legacy/SKILL.md" ]; then
    if [ -e "$dst" ] || [ -L "$dst" ]; then
      echo "[$client] 新旧技能同时存在，未覆盖：$legacy → $dst" >&2
      exit 1
    fi
    previous="$legacy"
  fi
  if [ -L "$previous" ]; then
    echo "[$client] 跳过：$previous 是指向 $(readlink "$previous") 的符号链接"
    continue
  fi
  for target in "$dst" "$previous"; do
    case "$src/" in "$target/"*) echo "[$client] 源目录与目标重叠，未覆盖：$target" >&2; exit 1 ;; esac
    case "$target/" in "$src/"*) echo "[$client] 源目录与目标重叠，未覆盖：$target" >&2; exit 1 ;; esac
  done
  if [ -e "$previous" ]; then
    expected="${previous##*/}"
    # A moved but not yet synced directory still has the old manifest name.
    if [ "$previous" = "$dst" ] && [ -d "$dst/$pending" ] && [ ! -L "$dst/$pending" ]; then
      expected="$skill|$legacy_skill"
    fi
    if ! grep -Eq "^name:[[:space:]]*($expected)[[:space:]]*$" "$previous/SKILL.md" 2>/dev/null; then
      echo "[$client] 目标不是本技能的安装目录，未覆盖：$previous" >&2
      exit 1
    fi
  elif [ -z "$requested" ]; then
    echo "[$client] 未安装，跳过"
    continue
  fi

  if [ "$dry_run" = 1 ]; then
    if [ "$previous" != "$dst" ]; then
      echo "[$client] 将迁移 $previous → ${dst}，保留旧 Photoshop MCP 路径"
    elif [ -d "$dst/$pending" ]; then
      echo "[$client] 将完成未结束的迁移：$dst"
    fi
    if [ -d "$previous" ]; then
      # Compare contents, not timestamps: copies made with cp -R never share the repo's mtimes.
      echo "[$client] $previous 与仓库版本的内容差异（Only in 已安装目录 = 将删除）："
      diff -rq -x node_modules -x "$pending" -x __pycache__ -x .DS_Store "$previous" "$src" | sed 's/^/  /' || true
    else
      echo "[$client] 将新装到 $dst"
    fi
    continue
  fi

  old_lock=""
  if [ -d "$previous" ]; then
    backup="$backup_root/$client/$(basename "$previous")"
    mkdir -p "$backup"
    rsync -a "${excludes[@]}" "$previous/" "$backup/"
    if [ -f "$previous/$lock" ]; then old_lock="$(cksum < "$previous/$lock")"; fi
  fi
  if [ "$previous" = "$legacy" ]; then
    mkdir -p "$legacy/$pending"
    mv "$legacy" "$dst"
  fi
  if [ -d "$dst/$pending" ]; then
    # Resume after an interrupted move without registering a duplicate SKILL.md.
    link="$legacy/mcp/photoshop"
    target="../../$skill/mcp/photoshop"
    if [ -L "$legacy" ] || [ -L "$legacy/mcp" ]; then
      echo "[$client] 兼容目录指向其他位置，未覆盖：$legacy/mcp" >&2
      exit 1
    fi
    mkdir -p "$legacy/mcp"
    if [ -L "$link" ] && [ "$(readlink "$link")" = "$target" ]; then
      :
    elif [ -e "$link" ] || [ -L "$link" ]; then
      echo "[$client] 旧 MCP 路径已有其他内容，未覆盖：$link" >&2
      exit 1
    else
      ln -s "$target" "$link"
    fi
  fi
  mkdir -p "$dst"
  rsync -a --delete "${excludes[@]}" "$src/" "$dst/"
  if [ -d "$dst/$pending" ]; then rmdir "$dst/$pending"; fi
  echo "[$client] 已同步到 $dst"
  if [ -d "$dst/mcp/photoshop/node_modules" ] && [ "$old_lock" != "$(cksum < "$dst/$lock")" ]; then
    echo "  Photoshop MCP 依赖清单有变化，请在 $dst/mcp/photoshop 运行:"
    echo "  npm ci --omit=dev --omit=optional --ignore-scripts"
  fi
  synced=$((synced + 1))
done

if [ "$dry_run" = 0 ]; then
  if [ "$synced" -gt 0 ] && [ -d "$backup_root" ]; then
    echo "旧版本已备份到 $backup_root"
  fi
  if [ "$synced" -gt 0 ]; then
    echo "共同步 $synced 个客户端。请重开各客户端的会话以加载新版技能。"
  else
    echo "没有同步任何客户端。新装请加 --client，例如 ./install.sh --client claude"
  fi
fi
