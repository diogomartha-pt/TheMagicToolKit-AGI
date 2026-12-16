#!/usr/bin/env bash
# Instalador do TheMagicToolKit AGI.
# Por defeito DRY-RUN: mostra o que faria, não altera nada.
#   bash scripts/install.sh           # dry-run
#   bash scripts/install.sh --apply   # instala (reversível)
# O que faz com --apply:
#   1. Liga a skill de apontador às pastas de skills dos agentes
#      (Claude Code, Codex, Antigravity/Gemini, ~/.agents) por symlink.
#   2. Regista o hook de arranque de sessão onde a ferramenta o suporta
#      (Claude Code: .claude/settings.json no workspace atual, com backup).
# Nunca apaga nem sobrescreve ficheiros existentes.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
APPLY=0
[ "${1:-}" = "--apply" ] && APPLY=1
echo "TheMagicToolKit AGI: $ROOT"
[ "$APPLY" = 1 ] && echo "Modo: APPLY" || echo "Modo: DRY-RUN (usa --apply para instalar)"
echo

for dest in "$HOME/.claude/skills" "$HOME/.codex/skills" \
            "$HOME/.gemini/config/skills" "$HOME/.agents/skills"; do
  link="$dest/themagictoolkit-agi"
  if [ -L "$link" ]; then
    echo "já ligado: $link"
  elif [ -e "$link" ]; then
    echo "EXISTE (não toco): $link"
  else
    echo "ligaria: $link -> $ROOT"
    if [ "$APPLY" = 1 ]; then mkdir -p "$dest"; ln -s "$ROOT" "$link"; fi
  fi
done

echo
echo "Hook de arranque de sessão:"
echo "  script: $ROOT/hooks/session-start.sh"
echo "  Claude Code: adiciona a .claude/settings.json do teu workspace:"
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
echo "  Codex/Antigravity/Cursor: leem AGENTS.md do workspace; aponta-o"
echo "  para $ROOT/AGENTS.md ou copia a primeira linha de instrução."
echo
if [ ! -f "$ROOT/profile/PROFILE.md" ]; then
  echo "Primeira sessão: o hook manda fazer o quiz profundo antes de"
  echo "qualquer trabalho. Também podes correr já: python3 $ROOT/scripts/quiz.py"
else
  echo "Perfil encontrado: o hook carrega o toolkit em cada sessão."
fi
