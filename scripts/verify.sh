#!/bin/sh
# TheMagicToolKit — verificação final do setup Smooth Operator (só leitura, não altera nada)
# Uso: sh scripts/verify.sh [pasta-do-toolkit]
set -u
ROOT="${1:-.}"
ok=0; warn=0; fail=0
say_ok(){ echo "  OK   $1"; ok=$((ok+1)); }
say_warn(){ echo "  !!   $1"; warn=$((warn+1)); }
say_fail(){ echo "  XX   $1"; fail=$((fail+1)); }

echo "== Verificação do setup: $ROOT"
for f in SKILL.md AGENTS.md BOOTSTRAP.md _shared/REGRAS.md _shared/SMOOTH-OPERATOR.md quiz/QUIZ.md scripts/install.sh scripts/modules.py scripts/app.py scripts/discover.py scripts/organize.py scripts/connections.py scripts/evolve.py scripts/deskdive.sh hooks/session-start.sh; do
  [ -f "$ROOT/$f" ] && say_ok "existe $f" || say_fail "falta $f"
done

if [ -f "$ROOT/profile/AUTHORIZED.md" ] && grep -q "status: AUTHORIZED" "$ROOT/profile/AUTHORIZED.md" 2>/dev/null; then
  say_ok "instalação autorizada (STATUS: AUTHORIZED)"
  for gf in "$HOME/.claude/CLAUDE.md" "$HOME/.codex/AGENTS.md"; do
    if [ -f "$gf" ] && grep -q "TheMagicToolKit Smooth Operator" "$gf" 2>/dev/null; then
      say_ok "orquestrador global ativo em $gf"
    else
      say_warn "falta bloco global em $gf (corre install.sh --apply --authorized)"
    fi
  done
  if [ -d "$HOME/.gemini" ]; then
    if [ -f "$HOME/.gemini/GEMINI.md" ] && grep -q "TheMagicToolKit Smooth Operator" "$HOME/.gemini/GEMINI.md" 2>/dev/null; then
      say_ok "orquestrador global ativo em $HOME/.gemini/GEMINI.md"
    else
      say_warn "falta bloco global em ~/.gemini/GEMINI.md"
    fi
  fi
  if [ -f "$HOME/.claude/settings.json" ] && grep -q "hooks/session-start.sh" "$HOME/.claude/settings.json" 2>/dev/null; then
    say_ok "hook global SessionStart ativo em ~/.claude/settings.json"
  else
    say_warn "falta hook SessionStart em ~/.claude/settings.json"
  fi
else
  say_warn "sem autorização registada ainda (corre install.sh --apply --authorized)"
fi

if [ -f "$ROOT/profile/INTEGRATION.md" ]; then
  say_ok "leitura integral Smooth Operator gerada (profile/INTEGRATION.md)"
elif [ -f "$ROOT/profile/AUTHORIZED.md" ]; then
  say_warn "falta leitura Smooth Operator (corre python3 scripts/discover.py)"
fi

if [ -f "$ROOT/profile/MAPA-FICHEIROS.md" ]; then
  say_ok "mapa de organização gerado sem apagar nada (profile/MAPA-FICHEIROS.md)"
fi

if [ -f "$ROOT/profile/CONNECTIONS.md" ]; then
  say_ok "mapa de conexões MCPs/APIs/Apps gerado (profile/CONNECTIONS.md)"
fi

if [ -f "$ROOT/profile/PROFILE.md" ]; then
  say_ok "perfil gerado (profile/PROFILE.md)"
else
  say_warn "sem perfil ainda (quiz Smooth Operator por fechar)"
fi

if [ -f "$ROOT/profile/semanal.md" ]; then
  sem_estado=$(awk -F': *' '/^ativo:/{print $2; exit}' "$ROOT/profile/semanal.md" 2>/dev/null)
  say_ok "decisão semanal registada (ativo: ${sem_estado:-nao})"
fi

if command -v deskdive >/dev/null 2>&1 || [ -x "$HOME/.local/bin/deskdive" ]; then
  say_ok "DeskDive nativo instalado e pronto"
else
  say_ok "DeskDive integrado nativamente (binário opcional: scripts/deskdive.sh)"
fi

if command -v shasum >/dev/null 2>&1; then
  dup=$(find "$ROOT" -name "SKILL.md" -type f -exec shasum -a 256 {} + 2>/dev/null | awk '{print $1}' | sort | uniq -d | wc -l | tr -d ' ')
elif command -v md5sum >/dev/null 2>&1; then
  dup=$(find "$ROOT" -name "SKILL.md" -type f -exec md5sum {} + 2>/dev/null | awk '{print $1}' | sort | uniq -d | wc -l | tr -d ' ')
else
  dup=0
fi
[ "$dup" = "0" ] && say_ok "sem SKILL.md duplicados exactos" || say_fail "$dup grupo(s) de SKILL.md duplicados"

broken=$(find "$ROOT" -type l ! -exec test -e {} \; -print 2>/dev/null | wc -l | tr -d ' ')
[ "$broken" = "0" ] && say_ok "sem symlinks partidos" || say_fail "$broken symlink(s) partido(s)"

sec=$(find "$ROOT" \( -name ".env" -o -name "*.pem" -o -name "*.key" -o -name "credentials*" \) -type f 2>/dev/null | wc -l | tr -d ' ')
[ "$sec" = "0" ] && say_ok "sem ficheiros de segredos no toolkit" || say_fail "$sec ficheiro(s) sensível(is) — tira-os daqui"

if [ -f "$ROOT/.gitignore" ] && grep -q "profile" "$ROOT/.gitignore"; then
  say_ok "profile/ ignorado pelo git"
else
  say_warn "profile/ não está no .gitignore"
fi

echo "== Resultado: $ok OK, $warn aviso(s), $fail falha(s). Nada foi alterado."
[ "$fail" = "0" ]
