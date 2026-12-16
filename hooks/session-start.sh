#!/usr/bin/env bash
# Hook de arranque de sessão do TheMagicToolKit (pessoal e AGI).
# Corre no início de cada sessão:
#   1. Sem autorização (profile/AUTHORIZED.md): pede dry-run + 'authorized'.
#   2. Sem perfil neste ambiente (profile/PROFILE.md): manda fazer o quiz de
#      implementação (incluindo pergunta final sobre quiz/relatório semanal).
#   3. Com autorização e perfil: ativa camada 0 + 1 skill por tarefa e emite
#      lembrete semanal apenas se o utilizador ativou o acompanhamento semanal.
# Só imprime instruções locais para o agente. Sem rede.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME="$(awk -F': *' '/^name:/{gsub(/[[:space:]]+$/, "", $2); print $2; exit}' "$ROOT/SKILL.md" 2>/dev/null || echo "TheMagicToolKit")"

if [ ! -f "$ROOT/profile/AUTHORIZED.md" ]; then
  cat <<EOF
[$NAME] Instalação ainda não autorizada neste ambiente (STATUS: PENDING_AUTHORIZATION).
Mostra o dry-run (bash "$ROOT/scripts/install.sh") e pede ao utilizador que confirme
com 'authorized' antes de correres: bash "$ROOT/scripts/install.sh" --apply --authorized
EOF
  exit 0
fi

if [ ! -f "$ROOT/profile/PROFILE.md" ]; then
  cat <<EOF
[$NAME] STATUS: AUTHORIZED — falta o quiz de implementação para esta IA/ambiente.
Antes de tarefas genéricas, conduz o quiz de $ROOT/quiz/QUIZ.md (ou python3 "$ROOT/scripts/quiz.py"):
pré-preenche a partir das fontes autorizadas, pergunta só as lacunas, pergunta no fim
se quer ativar o quiz/relatório semanal, e gera $ROOT/profile/PROFILE.md.
EOF
  exit 0
fi

cat <<EOF
[$NAME] STATUS: AUTHORIZED | Toolkit ativo.
Lê $ROOT/AGENTS.md, $ROOT/_shared/REGRAS.md, $ROOT/_shared/CONTRATO-OUTPUT.md e
$ROOT/profile/PROFILE.md. Por tarefa, carrega exatamente 1 skill.
Entregas substanciais incluem diagrama legível por defeito.
EOF

if [ -f "$ROOT/scripts/weekly.py" ]; then
  if [ ! -f "$ROOT/scripts/modules.py" ] || python3 "$ROOT/scripts/modules.py" is-enabled notificacoes_rotinas 2>/dev/null; then
    python3 "$ROOT/scripts/weekly.py" lembrete 2>/dev/null || true
  fi
fi
