#!/usr/bin/env python3
"""Exporta o toolkit para IAs sem acesso a ficheiros (ChatGPT, Hermes, Grok...).

Uso:
  python3 scripts/export.py                  # camada 0 + todas as SKILL.md -> dist/toolkit-completo.md
  python3 scripts/export.py "<tarefa>"       # camada 0 + 1 skill escolhida pelo router -> dist/toolkit-tarefa.md
  python3 scripts/export.py --skill web-seo-visibilidade [--playbooks]
  --com-perfil  junta profile/PROFILE.md (só para IAs em que confias com o teu perfil)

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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task", nargs="?")
    ap.add_argument("--skill")
    ap.add_argument("--playbooks", action="store_true")
    ap.add_argument("--com-perfil", action="store_true")
    a = ap.parse_args()

    skill = a.skill or (route(a.task) if a.task else None)
    if skill and skill not in SKILLS:
        sys.exit("Skill desconhecida: %s (válidas: %s)" % (skill, ", ".join(SKILLS)))

    parts = [STARTER] + [read(f) for f in LAYER0]
    if a.com_perfil:
        if not (ROOT / "profile/PROFILE.md").exists():
            sys.exit("Sem profile/PROFILE.md. Corre: python3 scripts/weekly.py init")
        parts.append(read("profile/PROFILE.md"))
    for s in ([skill] if skill else SKILLS):
        d = SKILL_DIRS[s]
        parts.append(read("%s/SKILL.md" % d))
        if a.playbooks and (ROOT / d / "playbooks.md").exists():
            parts.append(read("%s/playbooks.md" % d))

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    out = dist / ("toolkit-%s.md" % ("tarefa" if skill else "completo"))
    text = "".join(parts)
    out.write_text(text, encoding="utf-8")
    print("OK %s | skill=%s | %d palavras" % (out, skill or "todas", len(text.split())))


if __name__ == "__main__":
    main()
