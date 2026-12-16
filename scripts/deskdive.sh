#!/usr/bin/env bash
# Integração nativa do DeskDive (lymvista/DeskDive — MIT/Apache-2.0, Rust computer-use + stdio MCP).
# Sem `curl | sh` cego: verifica SHA-256 oficial antes de extrair e exige --authorized para instalar/escrever.
#
# Uso:
#   bash scripts/deskdive.sh status                       # diagnóstico só de leitura (defeito)
#   bash scripts/deskdive.sh install --authorized         # instala binário verificado por SHA256 em ~/.local/bin
#   bash scripts/deskdive.sh mcp                          # dry-run: mostra config MCP stdio sem tocar em ficheiros
#   bash scripts/deskdive.sh mcp --apply --authorized     # regista MCP stdio (Codex / Claude Code / Cursor) c/ backup
set -euo pipefail

CMD="${1:-status}"
[ $# -gt 0 ] && shift || true

APPLY=0
AUTHORIZED=0
VERSION="${DESKDIVE_VERSION:-v0.2.0}"
REPO="https://github.com/lymvista/DeskDive"
BIN_DIR="${DESKDIVE_INSTALL_DIR:-$HOME/.local/bin}"

while [ $# -gt 0 ]; do
  case "$1" in
    --apply) APPLY=1 ;;
    --authorized|--autorizado) AUTHORIZED=1 ;;
    --version) shift; VERSION="${1:-$VERSION}" ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "Opção desconhecida: $1" >&2; exit 2 ;;
  esac
  shift
done

find_bin() {
  if command -v deskdive >/dev/null 2>&1; then
    command -v deskdive
  elif [ -x "$BIN_DIR/deskdive" ]; then
    echo "$BIN_DIR/deskdive"
  else
    echo ""
  fi
}

require_auth() {
  if [ "$AUTHORIZED" != 1 ]; then
    if [ -t 0 ]; then
      printf "DeskDive (%s): escreve 'authorized' para autorizar: " "$1"
      read -r reply || reply=""
      reply_lc="$(printf '%s' "$reply" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]')"
      if [ "$reply_lc" = "authorized" ] || [ "$reply_lc" = "autorizado" ]; then
        AUTHORIZED=1
      fi
    fi
  fi
  if [ "$AUTHORIZED" != 1 ]; then
    echo "STATUS: UNAUTHORIZED — DeskDive ($1) bloqueado sem --authorized." >&2
    exit 1
  fi
}

cmd_status() {
  local bin
  bin="$(find_bin)"
  echo "== DeskDive (integração nativa TheMagicToolKit) =="
  if [ -n "$bin" ]; then
    echo "  Binário:   OK ($bin)"
    "$bin" --version 2>/dev/null | sed 's/^/  Versão:    /' || true
  else
    echo "  Binário:   não instalado (instalar c/ aprovação: bash scripts/deskdive.sh install --authorized)"
  fi

  local env_file="$HOME/.config/deskdive/env"
  if [ -f "$env_file" ]; then
    local perm
    perm="$(stat -f '%Lp' "$env_file" 2>/dev/null || stat -c '%a' "$env_file" 2>/dev/null || echo '?')"
    echo "  Segredos:  $env_file (permissões: $perm — esperado 600, fora do git)"
  else
    echo "  Segredos:  ~/.config/deskdive/env ainda não criado (opcional; Ollama local não exige API key)"
  fi

  for cfg in "$HOME/.codex/config.toml" "$HOME/.cursor/mcp.json" "$HOME/.claude.json" \
             "$HOME/Library/Application Support/Claude/claude_desktop_config.json"; do
    if [ -f "$cfg" ]; then
      if grep -q "deskdive" "$cfg" 2>/dev/null; then
        echo "  MCP:       registado em $cfg"
      else
        echo "  MCP:       disponível mas não registado em $cfg"
      fi
    fi
  done
}

cmd_install() {
  require_auth "install"
  local os arch platform asset base stage expected actual entry
  case "$(uname -s)" in
    Linux) platform="unknown-linux-gnu" ;;
    Darwin) platform="apple-darwin" ;;
    *) echo "OS não suportado por este script: $(uname -s)" >&2; exit 1 ;;
  esac
  case "$(uname -m)" in
    x86_64|amd64) arch="x86_64" ;;
    arm64|aarch64) arch="aarch64" ;;
    *) echo "Arquitetura não suportada: $(uname -m)" >&2; exit 1 ;;
  esac

  asset="deskdive-${arch}-${platform}.tar.gz"
  if [ "$VERSION" = "latest" ]; then
    base="$REPO/releases/latest/download"
  else
    base="$REPO/releases/download/$VERSION"
  fi

  mkdir -p "$BIN_DIR"
  stage="$(mktemp -d)"
  trap 'rm -rf "$stage"' EXIT

  echo "A descarregar DeskDive ($VERSION) + SHA256SUMS de $REPO..."
  curl -fsSL -o "$stage/$asset" "$base/$asset"
  curl -fsSL -o "$stage/SHA256SUMS" "$base/SHA256SUMS"

  expected="$(awk -v name="$asset" '
    { sub(/\r$/, ""); sub(/^\*/, "", $2); sub(/^\.\//, "", $2) }
    NF == 2 && $2 == name { print tolower($1); exit }
  ' "$stage/SHA256SUMS")"
  if [ -z "$expected" ] || [ "${#expected}" != 64 ]; then
    echo "XX Falha: entrada SHA256 inválida para $asset" >&2
    exit 1
  fi

  if command -v shasum >/dev/null 2>&1; then
    actual="$(shasum -a 256 "$stage/$asset" | awk '{print tolower($1)}')"
  elif command -v sha256sum >/dev/null 2>&1; then
    actual="$(sha256sum "$stage/$asset" | awk '{print tolower($1)}')"
  else
    echo "XX Falha: shasum/sha256sum indisponível para verificar integridade" >&2
    exit 1
  fi

  if [ "$actual" != "$expected" ]; then
    echo "XX Falha crítica: SHA256 não coincide ($actual != $expected). Abortado." >&2
    exit 1
  fi
  echo "  OK   SHA256 verificado: $expected"

  entry="$(tar -tzf "$stage/$asset" | awk -F/ '$NF == "deskdive" { print $0; exit }')"
  [ -n "$entry" ] || { echo "XX Binário deskdive não encontrado no arquivo" >&2; exit 1; }
  tar -xOzf "$stage/$asset" "$entry" > "$stage/deskdive"
  chmod 755 "$stage/deskdive"
  mv -f "$stage/deskdive" "$BIN_DIR/deskdive"

  mkdir -p "$HOME/.config/deskdive"
  chmod 700 "$HOME/.config/deskdive"

  echo "STATUS: AUTHORIZED | DeskDive instalado em $BIN_DIR/deskdive"
  "$BIN_DIR/deskdive" doctor --json 2>/dev/null | head -c 400 || true
  echo
}

cmd_mcp() {
  local bin
  bin="$(find_bin)"
  bin="${bin:-$BIN_DIR/deskdive}"

  echo "== Configuração stdio MCP do DeskDive (não destrutiva) =="
  echo "Claude Code (.mcp.json) / Cursor (~/.cursor/mcp.json) / Claude Desktop:"
  cat <<EOF
{
  "mcpServers": {
    "deskdive": {
      "command": "$bin",
      "args": ["mcp"]
    }
  }
}
EOF
  echo
  echo "Codex (~/.codex/config.toml):"
  cat <<EOF
[mcp_servers.deskdive]
command = "$bin"
args = ["mcp"]
EOF

  if [ "$APPLY" != 1 ]; then
    echo
    echo "Modo DRY-RUN. Para registar automaticamente sem alterar outros providers:"
    echo "  bash scripts/deskdive.sh mcp --apply --authorized"
    return 0
  fi

  require_auth "mcp"
  python3 - "$bin" <<'PY'
import json, pathlib, shutil, sys

bin_path = sys.argv[1]
home = pathlib.Path.home()

# 1. Codex ~/.codex/config.toml (append block only if absent)
codex_cfg = home / ".codex/config.toml"
if codex_cfg.exists():
    txt = codex_cfg.read_text(encoding="utf-8")
    if "mcp_servers.deskdive" not in txt:
        shutil.copy2(codex_cfg, str(codex_cfg) + ".bak")
        block = f'\n[mcp_servers.deskdive]\ncommand = "{bin_path}"\nargs = ["mcp"]\n'
        codex_cfg.write_text(txt.rstrip() + "\n" + block, encoding="utf-8")
        print(f"  OK   Registado em {codex_cfg} (backup .bak criado)")
    else:
        print(f"  OK   Já presente em {codex_cfg}")

# 2. JSON MCP configs (only update existing files, preserving all keys/env)
for jb in (
    home / ".cursor/mcp.json",
    home / "Library/Application Support/Claude/claude_desktop_config.json",
):
    if not jb.exists():
        continue
    try:
        data = json.loads(jb.read_text(encoding="utf-8") or "{}")
    except Exception:
        print(f"  !!   JSON inválido em {jb} — ignorado para não corromper")
        continue
    servers = data.setdefault("mcpServers", {})
    if "deskdive" not in servers:
        shutil.copy2(jb, str(jb) + ".bak")
        servers["deskdive"] = {"command": bin_path, "args": ["mcp"]}
        jb.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"  OK   Registado em {jb} (backup .bak criado)")
    else:
        print(f"  OK   Já presente em {jb}")
PY
  echo "STATUS: AUTHORIZED | MCP DeskDive configurado."
}

case "$CMD" in
  status) cmd_status ;;
  install) cmd_install ;;
  mcp) cmd_mcp ;;
  *) echo "Comando desconhecido: $CMD (usa: status | install | mcp)" >&2; exit 2 ;;
esac
