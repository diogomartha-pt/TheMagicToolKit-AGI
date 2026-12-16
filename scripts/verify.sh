#!/bin/sh
# TheMagicToolKit AGI — verificação final do setup (só leitura, não altera nada)
# Uso: sh scripts/verify.sh [pasta-do-toolkit]
set -u
ROOT="${1:-.}"
ok=0; warn=0; fail=0
say_ok(){ echo "  OK   $1"; ok=$((ok+1)); }
say_warn(){ echo "  !!   $1"; warn=$((warn+1)); }
say_fail(){ echo "  XX   $1"; fail=$((fail+1)); }
echo "== Verificação do setup: $ROOT"
for f in SKILL.md AGENTS.md BOOTSTRAP.md _shared/REGRAS.md quiz/QUIZ.md; do
  [ -f "$ROOT/$f" ] && say_ok "existe $f" || say_fail "falta $f"
done
[ -f "$ROOT/profile/PROFILE.md" ] && say_ok "perfil gerado" || say_warn "sem perfil ainda (quiz por fazer)"
# duplicados exactos por hash
dup=$(find "$ROOT" -name "SKILL.md" -type f -exec md5sum {} + 2>/dev/null | sort | awk '{print $1}' | uniq -d | wc -l | tr -d ' ')
[ "$dup" = "0" ] && say_ok "sem SKILL.md duplicados exactos" || say_fail "$dup grupo(s) de SKILL.md duplicados"
# symlinks partidos
broken=$(find "$ROOT" -type l ! -exec test -e {} \; -print 2>/dev/null | wc -l | tr -d ' ')
[ "$broken" = "0" ] && say_ok "sem symlinks partidos" || say_fail "$broken symlink(s) partido(s)"
# segredos óbvios (só nomes de ficheiros, nunca valores)
sec=$(find "$ROOT" \( -name ".env" -o -name "*.pem" -o -name "*.key" -o -name "credentials*" \) -type f 2>/dev/null | wc -l | tr -d ' ')
[ "$sec" = "0" ] && say_ok "sem ficheiros de segredos no toolkit" || say_fail "$sec ficheiro(s) sensível(is) — tira-os daqui"
# perfil fora do git
if [ -f "$ROOT/.gitignore" ] && grep -q "profile" "$ROOT/.gitignore"; then say_ok "profile/ ignorado pelo git"; else say_warn "profile/ não está no .gitignore"; fi
echo "== Resultado: $ok OK, $warn aviso(s), $fail falha(s). Nada foi alterado."
# Aviso nao e falha: sem perfil antes do quiz e o estado esperado (exit 0).
[ "$fail" = "0" ]
