#!/usr/bin/env python3
"""Exporta o toolkit para implementar ou usar noutras IAs (ChatGPT, Hermes, Claude web, Grok...).

Uso:
  python3 scripts/export.py --bootstrap      # pacote para IMPLEMENTAR o toolkit noutra IA (authorized + quiz + semanal? + camada 0) -> dist/toolkit-bootstrap.md
  python3 scripts/export.py "<tarefa>"       # camada 0 + 1 skill escolhida pelo router -> dist/toolkit-tarefa.md
  python3 scripts/export.py --skill web-seo-visibilidade [--playbooks]
  python3 scripts/export.py                  # camada 0 + todas as SKILL.md -> dist/toolkit-completo.md
  --com-perfil                               # junta profile/PROFILE.md (só para IAs em que confias com o teu perfil)

Só leitura sobre o repo; escreve apenas em dist/ (ignorado pelo git).
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAYER0 = ["AGENTS.md", "_shared/REGRAS.md", "_shared/CONTRATO-OUTPUT.md"]


def _skills():
    found = {}
    for pattern in ("*/SKILL.md", "skills/*/SKILL.md"):
        for p in sorted(ROOT.glob(pattern)):
            if not p.parent.name.startswith(("_", ".")):
                found.setdefault(p.parent.name, str(p.parent.relative_to(ROOT)))
    return found


SKILL_DIRS = _skills()
SKILLS = sorted(SKILL_DIRS)

STARTER = (
    "Trabalha com o meu toolkit v3. Regras: resultado primeiro, evidência etiquetada "
    "[verificado/reportado/simulado/pendente/bloqueado], nada inventado, aprovação minha "
    "antes de enviar/publicar/pagar/instalar. Segue o workflow e a checklist da skill abaixo. "
    "No fim, autocrítica contra a checklist e entrega: resultado → evidência → o que falta → próximo passo.\n"
)

BOOTSTRAP_HEADER = """# Implementação Smooth Operator do TheMagicToolKit nesta IA

Recebeste este pacote para **implementar o meu toolkit nesta IA**. Segue esta sequência obrigatória:

1. **Passo 1 — Gate único `AUTHORIZED`:**
   - Explica em 3 linhas que vais ativar o toolkit (1 skill por tarefa), ler toda a memória e histórico acessíveis nesta IA para saber o que já faço, o que sugerir e pré-preencher o meu perfil, e conduzir o quiz rápido.
   - Pede-me uma única confirmação: **`authorized`**.
   - **Não avances sem `authorized`.** Assim que eu responder `authorized`, imprime `STATUS: AUTHORIZED`.
2. **Passo 2 — Ler tudo e sugerir (Smooth Operator):**
   - Lê tudo o que já tens na tua memória/contexto sobre os meus projetos, stack, preferências e bloqueios.
   - Apresenta logo uma síntese curta + diagrama Mermaid do que detetaste e do que sugeres fazer/entregar primeiro.
3. **Passo 3 — Quiz Smooth Operator (só as lacunas + pergunta semanal):**
   - Não perguntes o que já leste: confirma apenas o foco nº 1 dos próximos 90 dias, o maior estrangulamento atual, o papel específico desta IA e os gates de aprovação.
   - **Pergunta obrigatória no fim do quiz:** *"Queres ativar o quiz e relatório semanal (prioridades + novidades/notícias importantes com base na memória)? Se sim, em que dia da semana e com que fontes/temas?"*
4. **Passo 4 — Gravar Perfil e Operar:**
   - Entrega e guarda na tua memória o bloco `PROFILE.md` (`STATUS: AUTHORIZED` + decisão semanal) e trabalha sempre pela Camada 0 abaixo (1 skill por tarefa; controlo desktop nativo via DeskDive quando aplicável).
"""


def read(rel):
    return "\n\n<!-- %s -->\n%s" % (rel, (ROOT / rel).read_text(encoding="utf-8"))


def route(task):
    out = subprocess.run(
        [sys.executable, str(ROOT / "_shared/scripts/route_skill.py"), task],
        capture_output=True, text=True, check=True,
    ).stdout
    m = re.search(r"PRIMARY:\s*([\w-]+)", out)
    if not m or m.group(1) not in SKILLS:
        sys.exit("Router não devolveu skill válida:\n" + out)
    return m.group(1)


def skill_catalog_summary():
    if not SKILLS:
        return "\n\n## Biblioteca atual\n(Biblioteca vazia — após o quiz, propõe 5–11 skills nucleares para aprovação.)\n"
    rows = ["\n\n## Biblioteca ativa (%d skills — carregar 1 por tarefa)\n" % len(SKILLS)]
    for s in SKILLS:
        txt = (ROOT / SKILL_DIRS[s] / "SKILL.md").read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"^description:\s*(.+)$", txt, re.M)
        desc = m.group(1).strip() if m else ""
        rows.append("- `%s`: %s" % (s, desc))
    return "\n".join(rows) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task", nargs="?")
    ap.add_argument("--skill")
    ap.add_argument("--playbooks", action="store_true")
    ap.add_argument("--com-perfil", action="store_true")
    ap.add_argument("--bootstrap", action="store_true", help="Gera pacote de implementação noutra IA (authorized + quiz + semanal?)")
    a = ap.parse_args()

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)

    if a.bootstrap:
        parts = [BOOTSTRAP_HEADER] + [read(f) for f in LAYER0 if (ROOT / f).exists()] + [skill_catalog_summary()]
        if (ROOT / "quiz/QUIZ.md").exists():
            parts.append(read("quiz/QUIZ.md"))
        if a.com_perfil and (ROOT / "profile/PROFILE.md").exists():
            parts.append(read("profile/PROFILE.md"))
        out = dist / "toolkit-bootstrap.md"
        text = "".join(parts)
        out.write_text(text, encoding="utf-8")
        print("OK %s | modo=bootstrap | %d palavras" % (out, len(text.split())))
        return

    skill = a.skill or (route(a.task) if a.task else None)
    if skill and skill not in SKILLS:
        sys.exit("Skill desconhecida: %s (válidas: %s)" % (skill, ", ".join(SKILLS)))

    parts = [STARTER] + [read(f) for f in LAYER0]
    if a.com_perfil:
        if not (ROOT / "profile/PROFILE.md").exists():
            sys.exit("Sem profile/PROFILE.md. Corre: python3 scripts/quiz.py")
        parts.append(read("profile/PROFILE.md"))
    for s in ([skill] if skill else SKILLS):
        d = SKILL_DIRS[s]
        parts.append(read("%s/SKILL.md" % d))
        if a.playbooks and (ROOT / d / "playbooks.md").exists():
            parts.append(read("%s/playbooks.md" % d))

    out = dist / ("toolkit-%s.md" % ("tarefa" if skill else "completo"))
    text = "".join(parts)
    out.write_text(text, encoding="utf-8")
    print("OK %s | skill=%s | %d palavras" % (out, skill or "todas", len(text.split())))


if __name__ == "__main__":
    main()
