#!/usr/bin/env python3
"""Router local zero-tokens: escolhe 1 skill da biblioteca para uma tarefa.

A biblioteca é descoberta sozinha (qualquer <pasta>/SKILL.md). Palavras-chave
opcionais por skill vivem em _shared/routing.json (dados da biblioteca, por repo);
skills sem entrada são roteadas pela descrição do frontmatter.
"""
import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]


def skill_paths():
    """nome -> caminho relativo. Suporta skills na raiz e em skills/ (layout da AGI)."""
    found = {}
    for base in (ROOT, ROOT / "skills"):
        if not base.is_dir():
            continue
        for d in sorted(base.iterdir()):
            if d.is_dir() and not d.name.startswith(("_", ".")) and (d / "SKILL.md").exists():
                found.setdefault(d.name, str(d.relative_to(ROOT)))
    return found


def discover():
    return sorted(skill_paths())


def load_keywords():
    p = ROOT / "_shared" / "routing.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def frontmatter_text(skill):
    lines = (ROOT / skill_paths()[skill] / "SKILL.md").read_text(errors="ignore").splitlines()
    end = lines[1:].index("---") + 1 if lines and lines[0].strip() == "---" and "---" in lines[1:] else 8
    return "\n".join(lines[:end]).casefold()


def route(query: str, top_k: int = 2):
    q = query.casefold()
    kws_all = load_keywords()
    toks = re.findall(r"[a-zà-ÿ0-9\-]{4,}", q)
    scores = []
    for skill in discover():
        kws = kws_all.get(skill, [])
        matched = [kw for kw in kws if kw in q]
        score = sum(2 if " " in kw else 1 for kw in matched)
        head = frontmatter_text(skill)
        weight = 0.25 if kws else 1.0  # sem palavras-chave, a descrição manda
        score += weight * sum(1 for t in toks if t in head)
        scores.append((score, skill, matched))
    scores.sort(key=lambda x: (-x[0], x[1]))
    return scores[:top_k]


def main():
    p = argparse.ArgumentParser(description="Escolhe a skill certa para a tarefa.")
    p.add_argument("query", nargs="+", help="Descrição da tarefa (PT ou EN)")
    p.add_argument("--top", type=int, default=2)
    args = p.parse_args()
    results = route(" ".join(args.query), args.top)
    if not results or results[0][0] == 0:
        print("Sem correspondência forte. Consultar AGENTS.md ou especificar domínio.")
        return 1
    best_score, best_skill, matched = results[0]
    print(f"PRIMARY: {best_skill} (score={best_score:.2f}, hits={matched})")
    print("  Load Layer 0: AGENTS.md + _shared/REGRAS.md + _shared/CONTRATO-OUTPUT.md")
    rel = skill_paths()[best_skill]
    print(f"  Load Layer 1: {rel}/SKILL.md")
    print(f"  Load Layer 2 (on-demand): {rel}/playbooks.md")
    if len(results) > 1 and results[1][0] > 0:
        print(f"SECONDARY (only if needed): {results[1][1]} (score={results[1][0]:.2f}, hits={results[1][2]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
