#!/usr/bin/env bash
# Hook de arranque de sessão do TheMagicToolKit AGI.
# Corre no início de cada sessão do agente: se ainda não houver perfil,
# manda fazer o quiz profundo antes de qualquer outro trabalho; se
# houver, manda carregar perfil + regras + 1 skill por tarefa.
# Só imprime instruções para o agente. Não envia dados para lado nenhum.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -f "$ROOT/profile/PROFILE.md" ]; then
  cat <<EOF
[TheMagicToolKit AGI] Primeira sessão: ainda não existe perfil pessoal.
Antes de qualquer outro trabalho, conduz o quiz profundo de
$ROOT/quiz/QUIZ.md em conversa com a pessoa, gera
$ROOT/profile/PROFILE.md e propõe as skills nucleares dela para
aprovação. Não comeces tarefas genéricas sem perfil.
EOF
else
  cat <<EOF
[TheMagicToolKit AGI] Toolkit ativo. Lê $ROOT/AGENTS.md,
$ROOT/_shared/REGRAS.md, $ROOT/_shared/CONTRATO-OUTPUT.md e
$ROOT/profile/PROFILE.md. Por tarefa, carrega exatamente 1 skill.
Entregas substanciais incluem diagrama legível por defeito.
EOF
fi
