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

while [ $# -gt 0 ]; do
  case "$1" in
    --apply) APPLY=1 ;;
    --authorized|--autorizado) AUTHORIZED=1 ;;
    --skills) LINK_SKILLS=1 ;;
    --no-scan) RUN_SCAN=0 ;;
    --with-deskdive|--deskdive) WITH_DESKDIVE=1 ;;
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

if [ "$APPLY" = 1 ]; then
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

  if [ "$WITH_DESKDIVE" = 1 ] && [ -f "$ROOT/scripts/deskdive.sh" ]; then
    echo
    bash "$ROOT/scripts/deskdive.sh" install --authorized
    bash "$ROOT/scripts/deskdive.sh" mcp --apply --authorized
  fi

  if [ "$RUN_SCAN" = 1 ] && [ -f "$ROOT/scripts/discover.py" ]; then
    echo
    python3 "$ROOT/scripts/discover.py"
    if [ -f "$ROOT/scripts/organize.py" ]; then
      python3 "$ROOT/scripts/organize.py"
      python3 "$ROOT/scripts/organize.py" --limpar-skills-antigas
    fi
  fi

  echo
  echo "Próximo passo Smooth Operator:"
  echo "  1. Revê o mapa de integração e o mapa dos teus ficheiros:"
  echo "     - $ROOT/profile/INTEGRATION.md"
  echo "     - $ROOT/profile/MAPA-FICHEIROS.md"
  echo "  2. Fecha o quiz rápido (inclui opção de limpar skills antigas + semanal): python3 \"$ROOT/scripts/quiz.py\" --authorized"
else
  echo
  echo "STATUS: PENDING_AUTHORIZATION"
  echo "Pede 'authorized' ao utilizador e corre:"
  echo "  bash \"$ROOT/scripts/install.sh\" --apply --authorized"
fi
