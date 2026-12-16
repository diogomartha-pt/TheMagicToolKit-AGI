#!/usr/bin/env bash
# Instalador universal do TheMagicToolKit (pessoal e AGI).
# Por defeito corre em DRY-RUN: mostra o que vai ligar e que fontes detetou, sem alterar nada.
# Para aplicar exige autorização explícita ("authorized"):
#   bash scripts/install.sh                                  # dry-run (STATUS: PENDING_AUTHORIZATION)
#   bash scripts/install.sh --apply --authorized             # instala e grava recibo AUTHORIZED
#   bash scripts/install.sh --apply --authorized --skills    # liga também cada skill individualmente
#   bash scripts/install.sh --apply                          # em terminal interativo, pede para escrever 'authorized'
# Opções extra:
#   --sources "memória do agente, ~/Workspaces"              # regista fontes de memória autorizadas
# Nunca apaga nem sobrescreve ficheiros existentes. Reversível (basta remover os symlinks).
set -euo pipefail

ROOT="${TOOLKIT_DIR:-$(cd "$(dirname "$0")/.." && pwd)}"
APPLY=0
AUTHORIZED=0
LINK_SKILLS=0
SOURCES="(a definir no quiz)"

while [ $# -gt 0 ]; do
  case "$1" in
    --apply) APPLY=1 ;;
    --authorized|--autorizado) AUTHORIZED=1 ;;
    --skills) LINK_SKILLS=1 ;;
    --sources)
      shift
      SOURCES="${1:-$SOURCES}"
      ;;
    -h|--help)
      sed -n '2,12p' "$0"
      exit 0
      ;;
    *)
      echo "Opção desconhecida: $1" >&2
      exit 2
      ;;
  esac
  shift
done

# Descobre o nome da skill apontadora a partir do frontmatter de SKILL.md.
NAME="${TOOLKIT_NAME:-}"
if [ -z "$NAME" ] && [ -f "$ROOT/SKILL.md" ]; then
  NAME="$(awk -F': *' '/^name:/{gsub(/[[:space:]]+$/, "", $2); print $2; exit}' "$ROOT/SKILL.md")"
fi
NAME="${NAME:-my-toolkit}"

# Descobre skills na raiz (<skill>/SKILL.md) e em skills/ (skills/<skill>/SKILL.md).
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
[ -d "$HOME/.claude" ] && DETECTED_SOURCES+=("~/.claude (memória/sessões Claude)")
[ -d "$HOME/.codex" ] && DETECTED_SOURCES+=("~/.codex (sessões/skills Codex)")
[ -d "$HOME/.gemini" ] && DETECTED_SOURCES+=("~/.gemini (memória/config Gemini/Antigravity)")
[ -d "$HOME/Workspaces" ] && DETECTED_SOURCES+=("~/Workspaces (projetos locais)")

echo "Toolkit:    $ROOT ($NAME)"
echo "Biblioteca: ${#LIB_NAMES[@]} skill(s) detetada(s)"
if [ "$APPLY" = 1 ]; then
  echo "Modo:       APPLY"
else
  echo "Modo:       DRY-RUN (nada é alterado)"
fi
echo

echo "Fontes locais detetadas (só lidas se autorizares):"
if [ "${#DETECTED_SOURCES[@]}" -eq 0 ]; then
  echo "  (nenhuma pasta padrão detetada)"
else
  for src in "${DETECTED_SOURCES[@]}"; do
    echo "  - $src"
  done
fi
echo

# Gate de autorização obrigatório antes de aplicar qualquer alteração.
if [ "$APPLY" = 1 ] && [ "$AUTHORIZED" != 1 ]; then
  if [ -t 0 ]; then
    printf "Para autorizar a instalação, escreve 'authorized': "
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

link_one() { # $1=dest_dir $2=link_name $3=target_path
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
echo "Hook de arranque de sessão:"
echo "  script: $ROOT/hooks/session-start.sh"
echo "  Claude Code (.claude/settings.json no workspace):"
cat <<EOF
  {
    "hooks": {
      "SessionStart": [
        { "hooks": [ { "type": "command",
                       "command": "$ROOT/hooks/session-start.sh" } ] }
      ]
    }
  }
EOF
echo "  Codex/Antigravity/Cursor: leem AGENTS.md do workspace -> aponta para $ROOT/AGENTS.md."
echo

if [ "$APPLY" = 1 ]; then
  mkdir -p "$ROOT/profile"
  TS="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
  cat > "$ROOT/profile/AUTHORIZED.md" <<EOF
# Autorização de Instalação — $NAME

- status: AUTHORIZED
- data_utc: $TS
- toolkit: $ROOT
- escopo: symlinks + hook de arranque
- fontes_autorizadas: $SOURCES
EOF
  echo "STATUS: AUTHORIZED"
  echo "Recibo gravado em: $ROOT/profile/AUTHORIZED.md (local, ignorado pelo git)"
  echo
  echo "Próximo passo obrigatório (implementação):"
  echo "  Conduz o quiz de implementação (pergunta no fim se quer acompanhamento semanal):"
  echo "  python3 \"$ROOT/scripts/quiz.py\""
else
  echo "STATUS: PENDING_AUTHORIZATION"
  echo "Pede autorização ao utilizador ('authorized') e depois corre:"
  echo "  bash \"$ROOT/scripts/install.sh\" --apply --authorized"
fi
