#!/usr/bin/env bash
# Instalador Smooth Operator do TheMagicToolKit (pessoal e AGI).
# Por defeito corre em DRY-RUN: mostra o que vai ligar e que ambiente detetou, sem alterar nada.
# Ao confirmar 'authorized' (--apply --authorized):
#   1. Liga o apontador por symlink aos agentes + prepara o hook de sessão;
#   2. Grava STATUS: AUTHORIZED em profile/AUTHORIZED.md (fora do git);
#   3. Corre automaticamente `scripts/discover.py` (Smooth Operator: lê todo o ambiente local
#      em modo só leitura e sem segredos/rede -> gera profile/INTEGRATION.md com mapa, projetos,
#      memória existente, bloat/conflitos e sugestões acionáveis);
#   4. Opcional (--with-deskdive): instala o binário nativo DeskDive (SHA256 verificado) e liga MCP.
#
# Uso:
#   bash scripts/install.sh                                        # dry-run (STATUS: PENDING_AUTHORIZATION)
#   bash scripts/install.sh --apply --authorized                   # instala + lê ambiente Smooth Operator
#   bash scripts/install.sh --apply --authorized --with-deskdive   # + instala e liga DeskDive MCP nativo
#   bash scripts/install.sh --apply --authorized --skills          # liga também cada skill individualmente
#   bash scripts/install.sh --apply --authorized --no-scan         # salta a leitura automática do ambiente
set -euo pipefail

ROOT="${TOOLKIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
APPLY=0
AUTHORIZED=0
LINK_SKILLS=0
RUN_SCAN=1
WITH_DESKDIVE=0
PRESET=""

while [ $# -gt 0 ]; do
  case "$1" in
    --apply) APPLY=1 ;;
    --authorized|--autorizado) AUTHORIZED=1 ;;
    --skills) LINK_SKILLS=1 ;;
    --no-scan) RUN_SCAN=0 ;;
    --with-deskdive|--deskdive) WITH_DESKDIVE=1 ;;
    --preset|--mode) shift; PRESET="${1:-full}" ;;
    --lite) PRESET="lite" ;;
    --sources) shift ;; # mantido por compatibilidade; por defeito authorized cobre leitura local integral
    -h|--help)
      sed -n '2,17p' "$0"
      exit 0
      ;;
    *)
      echo "Opção desconhecida: $1" >&2
      exit 2
      ;;
  esac
  shift
done

NAME="${TOOLKIT_NAME:-}"
if [ -z "$NAME" ] && [ -f "$ROOT/SKILL.md" ]; then
  NAME="$(awk -F': *' '/^name:/{gsub(/[[:space:]]+$/, "", $2); print $2; exit}' "$ROOT/SKILL.md")"
fi
NAME="${NAME:-my-toolkit}"

LIB_NAMES=()
LIB_PATHS=()
for base in "$ROOT" "$ROOT/skills"; do
  [ -d "$base" ] || continue
  for f in "$base"/*/SKILL.md; do
    [ -f "$f" ] || continue
    d="$(dirname "$f")"
    n="$(basename "$d")"
    case "$n" in _*|.*|skills|quiz|hooks|scripts|profile|dist|assets) continue ;; esac
    LIB_NAMES+=("$n")
    LIB_PATHS+=("$d")
  done
done

DESTS=(
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
  "$HOME/.gemini/config/skills"
  "$HOME/.agents/skills"
)

DETECTED_SOURCES=()
[ -d "$HOME/.claude" ] && DETECTED_SOURCES+=("~/.claude (memória, regras e contextos Claude)")
[ -d "$HOME/.codex" ] && DETECTED_SOURCES+=("~/.codex (sessões, config MCP e skills Codex)")
[ -d "$HOME/.gemini" ] && DETECTED_SOURCES+=("~/.gemini (memória e skills Gemini/Antigravity)")
[ -d "$HOME/Workspaces" ] && DETECTED_SOURCES+=("~/Workspaces (projetos, stacks e memória local)")
[ -d "$HOME/digital-brain" ] && DETECTED_SOURCES+=("~/digital-brain (base de conhecimento local)")

echo "Toolkit:    $ROOT ($NAME)"
echo "Biblioteca: ${#LIB_NAMES[@]} skill(s) detetada(s)"
if [ "$APPLY" = 1 ]; then
  echo "Modo:       APPLY (Smooth Operator)"
else
  echo "Modo:       DRY-RUN (nada é alterado nem lido ainda)"
fi
echo

echo "Âmbito do Smooth Operator ao autorizares ('authorized'):"
echo "  - Ligar o apontador aos agentes locais + hook de arranque;"
echo "  - Ler localmente (só leitura, zero segredos/rede) memória, projetos, stacks e skills"
echo "    para gerar profile/INTEGRATION.md (o que tens, o que fazer, o que sugerir e pré-preencher o quiz);"
if [ "$WITH_DESKDIVE" = 1 ]; then
  echo "  - Instalar DeskDive nativo (SHA256 verificado) + registar MCP stdio."
else
  echo "  - DeskDive nativo pronto em scripts/deskdive.sh (usa --with-deskdive para instalar já o binário)."
fi
if [ "${#DETECTED_SOURCES[@]}" -gt 0 ]; then
  echo "  Ambientes detetados na máquina:"
  for src in "${DETECTED_SOURCES[@]}"; do
    echo "    * $src"
  done
fi
echo

if [ "$APPLY" = 1 ] && [ "$AUTHORIZED" != 1 ]; then
  if [ -t 0 ]; then
    printf "Para autorizar instalação + leitura Smooth Operator, escreve 'authorized': "
    read -r reply || reply=""
    reply_lc="$(printf '%s' "$reply" | tr '[:upper:]' '[:lower:]' | tr -d '[:space:]')"
    if [ "$reply_lc" = "authorized" ] || [ "$reply_lc" = "autorizado" ]; then
      AUTHORIZED=1
    fi
  fi
  if [ "$AUTHORIZED" != 1 ]; then
    echo "STATUS: UNAUTHORIZED"
    echo "Instalação bloqueada: falta autorização explícita."
    echo "Mostra o dry-run ao utilizador e, após receberes 'authorized', corre:"
    echo "  bash \"$ROOT/scripts/install.sh\" --apply --authorized"
    exit 1
  fi
fi

link_one() {
  local link="$1/$2"
  if [ -L "$link" ]; then
    if [ "$(readlink "$link")" = "$3" ]; then
      echo "  já ligado: $link"
    else
      echo "  CONFLITO (aponta para $(readlink "$link")): $link"
    fi
  elif [ -e "$link" ]; then
    echo "  EXISTE (não toco): $link"
  else
    if [ "$APPLY" = 1 ]; then
      mkdir -p "$1"
      ln -s "$3" "$link"
      echo "  ligado:    $link -> $3"
    else
      echo "  ligaria:   $link -> $3"
    fi
  fi
}

for dest in "${DESTS[@]}"; do
  echo "== $dest"
  link_one "$dest" "$NAME" "$ROOT"
  if [ "$LINK_SKILLS" = 1 ] && [ "${#LIB_NAMES[@]}" -gt 0 ]; then
    for i in "${!LIB_NAMES[@]}"; do
      link_one "$dest" "${LIB_NAMES[$i]}" "${LIB_PATHS[$i]}"
    done
  fi
done

echo
echo "Hook de arranque de sessão: $ROOT/hooks/session-start.sh"

wire_global_agents() {
  python3 - "$ROOT" "$NAME" <<'PY'
import datetime, json, pathlib, re, shutil, sys

root = pathlib.Path(sys.argv[1]).resolve()
name = sys.argv[2]
home = pathlib.Path.home()
stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
bkp_dir = home / ".toolkit-archive" / f"global-hooks-{stamp}"

BEGIN = "<!-- BEGIN TheMagicToolKit Smooth Operator -->"
END = "<!-- END TheMagicToolKit Smooth Operator -->"
BLOCK = f"""{BEGIN}
## Smooth Operator — Orquestrador Global Ativo (`{name}`)
- Fonte única (SSOT): `{root}`
- Em cada conversa/tarefa: carregar `{root}/AGENTS.md`, `{root}/_shared/REGRAS.md`, `{root}/_shared/CONTRATO-OUTPUT.md`, `{root}/_shared/SMOOTH-OPERATOR.md` e (se existir) `{root}/profile/PROFILE.md`.
- Escolher **exatamente 1 skill por tarefa** via `python3 "{root}/_shared/scripts/route_skill.py" "<tarefa>"` (nunca carregar a biblioteca toda).
- Se `{root}/profile/PROFILE.md` ainda não existir neste ambiente, conduzir o quiz Smooth Operator (`{root}/BOOTSTRAP.md` / `python3 "{root}/scripts/quiz.py" --authorized`), incluindo a pergunta de acompanhamento semanal.
{END}
"""

def backup_once(path: pathlib.Path):
    if path.is_file():
        bkp_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, bkp_dir / (path.parent.name + "_" + path.name))

def upsert_md(path: pathlib.Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8") if path.is_file() else ""
    pattern = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", re.S)
    if pattern.search(old):
        new = pattern.sub(BLOCK, old)
    else:
        sep = "\n\n" if old and not old.endswith("\n\n") else ("" if not old else "\n")
        new = old.rstrip() + ("\n\n" if old.strip() else "") + BLOCK
    if new != old:
        backup_once(path)
        path.write_text(new, encoding="utf-8")
    print(f"  OK   entrypoint global ativo: {path}")

# 1. Global Markdown entrypoints (loaded in EVERY chat of Claude Code, Codex, and Gemini/Antigravity)
upsert_md(home / ".claude/CLAUDE.md")
upsert_md(home / ".codex/AGENTS.md")
if (home / ".gemini").exists():
    upsert_md(home / ".gemini/GEMINI.md")

# 2. Claude Code global SessionStart hook in ~/.claude/settings.json
settings_p = home / ".claude/settings.json"
settings_p.parent.mkdir(parents=True, exist_ok=True)
try:
    cfg = json.loads(settings_p.read_text(encoding="utf-8")) if settings_p.is_file() else {}
except Exception:
    cfg = {}
hook_cmd = str(root / "hooks/session-start.sh")
hooks = cfg.setdefault("hooks", {})
sess_list = hooks.setdefault("SessionStart", [])
already = any(
    isinstance(item, dict) and any(
        isinstance(h, dict) and h.get("command") == hook_cmd
        for h in item.get("hooks", [])
    )
    for item in sess_list
)
if not already:
    # Remove stale session-start.sh entries pointing to old toolkit paths, keep all other hooks intact
    cleaned = []
    for item in sess_list:
        if isinstance(item, dict) and "hooks" in item:
            rem = [h for h in item["hooks"] if not (isinstance(h, dict) and str(h.get("command", "")).endswith("hooks/session-start.sh"))]
            if rem:
                item["hooks"] = rem
                cleaned.append(item)
        else:
            cleaned.append(item)
    cleaned.append({"hooks": [{"type": "command", "command": hook_cmd}]})
    hooks["SessionStart"] = cleaned
    backup_once(settings_p)
    settings_p.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"  OK   hook SessionStart ativo: {settings_p} -> {hook_cmd}")
PY
}

if [ "$APPLY" = 1 ]; then
  echo
  echo "== Ativação Global em Todos os Chats Locais =="
  wire_global_agents
  mkdir -p "$ROOT/profile"
  TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
  SCOPE="symlinks + hook + leitura integral local Smooth Operator (só leitura, sem segredos/rede)"
  [ "$WITH_DESKDIVE" = 1 ] && SCOPE="$SCOPE + DeskDive nativo"
  cat > "$ROOT/profile/AUTHORIZED.md" <<EOF
# Autorização Smooth Operator — $NAME

- status: AUTHORIZED
- data_utc: $TS
- toolkit: $ROOT
- escopo: $SCOPE
EOF
  echo
  echo "STATUS: AUTHORIZED"
  echo "Recibo gravado em: $ROOT/profile/AUTHORIZED.md (local, ignorado pelo git)"

  if [ -f "$ROOT/scripts/modules.py" ]; then
    if [ -n "$PRESET" ]; then
      python3 "$ROOT/scripts/modules.py" preset "$PRESET" >/dev/null
    elif [ ! -f "$ROOT/profile/modules.json" ]; then
      python3 "$ROOT/scripts/modules.py" preset full >/dev/null
    fi
  fi

  if [ "$PRESET" = "lite" ]; then
    RUN_SCAN=0
    WITH_DESKDIVE=0
    if [ ! -f "$ROOT/profile/PROFILE.md" ]; then
      cat > "$ROOT/profile/PROFILE.md" <<EOF
# Perfil Modular — $NAME (Modo Lite: Só Skill Finder)

- Status: AUTHORIZED ($TS)
- Preset: lite (apenas Skill Finder ativo; personalização profunda, DeskDive, oportunidades e rotinas desligados)
EOF
    fi
  fi

  if [ "$WITH_DESKDIVE" = 1 ] && [ -f "$ROOT/scripts/deskdive.sh" ]; then
    echo
    bash "$ROOT/scripts/deskdive.sh" install --authorized
    bash "$ROOT/scripts/deskdive.sh" mcp --apply --authorized
  fi

  if [ "$RUN_SCAN" = 1 ] && [ -f "$ROOT/scripts/discover.py" ]; then
    if [ ! -f "$ROOT/scripts/modules.py" ] || python3 "$ROOT/scripts/modules.py" is-enabled personalizacao_profunda; then
      echo
      python3 "$ROOT/scripts/discover.py"
      if [ -f "$ROOT/scripts/organize.py" ]; then
        python3 "$ROOT/scripts/organize.py"
        python3 "$ROOT/scripts/organize.py" --limpar-skills-antigas
      fi
      if [ -f "$ROOT/scripts/connections.py" ]; then
        python3 "$ROOT/scripts/connections.py"
      fi
    fi
  fi

  echo
  echo "Interface visual & seletor modular (100% stdlib, sem pacotes externos):"
  echo "  python3 \"$ROOT/scripts/app.py\""

  echo
  echo "Próximo passo Smooth Operator:"
  echo "  1. Revê os mapas gerados (integração, ficheiros e MCPs/APIs/Apps):"
  echo "     - $ROOT/profile/INTEGRATION.md"
  echo "     - $ROOT/profile/MAPA-FICHEIROS.md"
  echo "     - $ROOT/profile/CONNECTIONS.md"
  echo "  2. Fecha o quiz rápido (inclui opção de limpar skills antigas + semanal): python3 \"$ROOT/scripts/quiz.py\" --authorized"
else
  echo
  echo "STATUS: PENDING_AUTHORIZATION"
  echo "Pede 'authorized' ao utilizador e corre:"
  echo "  bash \"$ROOT/scripts/install.sh\" --apply --authorized"
fi
