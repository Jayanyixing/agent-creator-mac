#!/usr/bin/env bash
# Sync skills/cad-creator-mac into the skill directory of each local agent client.
# Written for the bash 3.2 that ships with macOS.
set -euo pipefail

skill=cad-creator-mac
repo="$(cd "$(dirname "$0")" && pwd)"
src="$repo/skills/$skill"
all_clients="codex claude antigravity gemini hermes"

usage() {
  cat <<'EOF'
用法: ./install.sh [--dry-run] [--client 名称]...

默认更新本机所有已安装 cad-creator-mac 的客户端。
  --client 名称  只处理指定客户端，可重复；未安装时新装。
                 名称: codex, claude, antigravity, gemini, hermes
  --dry-run      只列出将要改动的文件，不写入。

覆盖前把旧版本备份到 ~/.local/state/cad-creator-mac/backups/<时间>/，
已安装的 mcp/photoshop/node_modules 原样保留。
EOF
}

skills_root() {
  case "$1" in
    codex) echo "$HOME/.codex/skills" ;;
    claude) echo "$HOME/.claude/skills" ;;
    antigravity) echo "$HOME/.gemini/config/skills" ;;
    gemini) echo "$HOME/.gemini/skills" ;;
    hermes) echo "$HOME/.hermes/skills" ;;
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

# Installed Photoshop MCP dependencies stay; excluded paths are never deleted on the receiver.
excludes=(--exclude 'mcp/photoshop/node_modules/' --exclude '__pycache__/' --exclude '.DS_Store')
lock=mcp/photoshop/package-lock.json
backup_root="${XDG_STATE_HOME:-$HOME/.local/state}/$skill/backups/$(date +%Y%m%d-%H%M%S)"

synced=0
for client in ${requested:-$all_clients}; do
  dst="$(skills_root "$client")/$skill"
  if [ -L "$dst" ]; then
    echo "[$client] 跳过：$dst 是指向 $(readlink "$dst") 的符号链接"
    continue
  fi
  if [ -e "$dst" ] && [ ! -d "$dst" ]; then
    echo "[$client] 跳过：$dst 不是目录" >&2
    continue
  fi
  if [ -z "$requested" ] && [ ! -d "$dst" ]; then
    echo "[$client] 未安装，跳过"
    continue
  fi

  if [ "$dry_run" = 1 ]; then
    if [ -d "$dst" ]; then
      # Compare contents, not timestamps: copies made with cp -R never share the repo's mtimes.
      echo "[$client] $dst 与仓库版本的内容差异（Only in 已安装目录 = 将删除）："
      diff -rq -x node_modules -x __pycache__ -x .DS_Store "$dst" "$src" | sed 's/^/  /' || true
    else
      echo "[$client] 将新装到 $dst"
    fi
    continue
  fi

  old_lock=""
  if [ -d "$dst" ]; then
    mkdir -p "$backup_root"
    rsync -a "${excludes[@]}" "$dst/" "$backup_root/$client/"
    if [ -f "$dst/$lock" ]; then old_lock="$(cksum < "$dst/$lock")"; fi
  fi
  mkdir -p "$dst"
  rsync -a --delete "${excludes[@]}" "$src/" "$dst/"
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
