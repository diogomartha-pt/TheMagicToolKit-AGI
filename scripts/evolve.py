#!/usr/bin/env python3
"""Smooth Operator Adaptive Harness Engine (`scripts/evolve.py`).

Vai além de um harness estático ou de benchmark (estilo Harness²): customiza-se ao
utilizador real (`profile/`), aprende com evidência após cada tarefa (`Experience Reflector`),
deteta lacunas face ao que o utilizador procura, cria propostas prontas de novas skills
dentro do orçamento de contexto (<=1.200 palavras) e gera roadmaps diários de execução
(anti-colecionismo de tutoriais).

Tudo é gravado localmente em `profile/evolucao/` (ignorado pelo git); nada altera a
biblioteca ativa sem aprovação explícita do utilizador.

Comandos:
  python3 scripts/evolve.py                                              # estado dos 8 componentes do harness
  python3 scripts/evolve.py gaps                                         # analisa lacunas entre projetos/perfil e skills
  python3 scripts/evolve.py lesson "<tarefa>" --worked "..." --failed "..." [--skill <dona>]
  python3 scripts/evolve.py create-skill <nome> --goal "<o que procuras>"
  python3 scripts/evolve.py roadmap "<objetivo concreto>" [--dias 14]
"""
import argparse
import datetime
import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
EVO_DIR = PROFILE_DIR / "evolucao"


def load_router():
    rp = ROOT / "_shared/scripts/route_skill.py"
    if not rp.exists():
        return None
    spec = importlib.util.spec_from_file_location("route_skill", rp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def discover_skills() -> list:
    found = []
    for base in (ROOT, ROOT / "skills"):
        if base.is_dir():
            for d in sorted(base.iterdir()):
                if d.is_dir() and not d.name.startswith(("_", ".")) and (d / "SKILL.md").exists():
                    if d.name not in found:
                        found.append(d.name)
    return found


def cmd_status() -> int:
    skills = discover_skills()
    lessons_p = EVO_DIR / "lessons.md"
    props_dir = EVO_DIR / "propostas"
    n_lessons = lessons_p.read_text(encoding="utf-8").count("\n## ") if lessons_p.exists() else 0
    proposals = sorted(d.name for d in props_dir.iterdir() if d.is_dir()) if props_dir.is_dir() else []

    components = [
        ("1. System Prompt", (ROOT / "AGENTS.md").exists() and (ROOT / "SKILL.md").exists()),
        ("2. Guardrails & Auth", (ROOT / "_shared/REGRAS.md").exists() and (PROFILE_DIR / "AUTHORIZED.md").exists()),
        ("3. Memória & Perfil", (PROFILE_DIR / "PROFILE.md").exists() or (PROFILE_DIR / "INTEGRATION.md").exists()),
        ("4. Skills Ativas", len(skills) > 0),
        ("5. Scripts Nativos", all((ROOT / "scripts" / s).exists() for s in ("discover.py", "organize.py", "deskdive.sh", "evolve.py"))),
        ("6. Router Zero-Tokens", (ROOT / "_shared/scripts/route_skill.py").exists()),
        ("7. Hook de Sessão", (ROOT / "hooks/session-start.sh").exists()),
        ("8. Loop Semanal/Observer", (ROOT / "scripts/weekly.py").exists() and (ROOT / "_shared/OBSERVER.md").exists()),
    ]
    print("== Smooth Operator — Estado do Harness Adaptativo ==")
    for label, ok in components:
        print(f"  {'OK  ' if ok else 'PEND'} {label}")
    print(f"\n  Skills na biblioteca: {len(skills)}")
    print(f"  Lições registadas (Experience Reflector): {n_lessons}")
    print(f"  Skills propostas à espera de aprovação:   {len(proposals)}" + (f" ({', '.join(proposals)})" if proposals else ""))
    return 0


def cmd_gaps() -> int:
    disc_p = PROFILE_DIR / "discovery.json"
    prof_p = PROFILE_DIR / "PROFILE.md"
    rt = load_router()
    skills = discover_skills()

    signals = []
    if disc_p.exists():
        disc = json.loads(disc_p.read_text(encoding="utf-8"))
        for p in disc.get("projects", []):
            if p.get("state") == "ativo":
                signals.append(f"{p['name']} ({', '.join(p.get('stack', [])) or p.get('summary', '')})")
    if prof_p.exists():
        for ln in prof_p.read_text(encoding="utf-8").splitlines():
            if ln and not ln.startswith(("#", "-", "**")):
                signals.append(ln.strip())

    print("== Smooth Operator — Procurar & Criar (Análise de Lacunas) ==")
    if not signals:
        print("  Sem sinais locais ainda. Corre primeiro: python3 scripts/discover.py")
        return 0

    unmapped = []
    mapped = []
    for sig in signals[:15]:
        res = rt.route(sig, 1) if rt and skills else []
        if res and res[0][0] >= 1.0:
            mapped.append((sig, res[0][1], res[0][0]))
        else:
            unmapped.append(sig)

    print(f"  Frentes já cobertas pela tua biblioteca: {len(mapped)}")
    for sig, sk, sc in mapped[:6]:
        print(f"    * {sig[:65]} -> `{sk}` (score={sc:.2f})")

    print(f"\n  Lacunas / oportunidades para Procurar ou Criar skill dedicada: {len(unmapped)}")
    if not unmapped:
        print("    * Nenhuma lacuna crítica detetada — a biblioteca cobre os projetos ativos.")
    else:
        for u in unmapped[:6]:
            slug = re.sub(r"[^a-z0-9]+", "-", u.lower().split("(")[0].strip()).strip("-") or "nova-skill"
            print(f"    * {u[:75]}")
            print(f"      -> Criar proposta à medida: python3 scripts/evolve.py create-skill {slug} --goal \"{u[:60]}\"")
    return 0


def cmd_lesson(task: str, worked: str, failed: str, skill: str) -> int:
    EVO_DIR.mkdir(parents=True, exist_ok=True)
    rt = load_router()
    if not skill and rt and discover_skills():
        r = rt.route(task + " " + worked + " " + failed, 1)
        if r and r[0][0] > 0:
            skill = r[0][1]
    skill = skill or "a-definir"
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    entry = (
        f"\n## {ts} — {task}\n"
        f"- **Skill/componente dono:** `{skill}`\n"
        f"- **Funcionou (manter no harness):** {worked or '(não indicado)'}\n"
        f"- **Falhou (corrigir/evitar):** {failed or '(nenhum)'}\n"
        f"- **Ação proposta (requer aprovação):** afinar `{skill}/SKILL.md` ou `playbooks.md` respeitando teto <= 1.200 palavras.\n"
    )
    lp = EVO_DIR / "lessons.md"
    header = "# Experience Reflector — Lições do Harness\n" if not lp.exists() else ""
    with lp.open("a", encoding="utf-8") as fh:
        fh.write(header + entry)
    print(f"Lição registada para `{skill}` em: {lp}")
    return 0


def cmd_create_skill(name: str, goal: str) -> int:
    slug = re.sub(r"[^a-z0-9\-]+", "-", name.lower()).strip("-")
    if not slug:
        sys.exit("Nome de skill inválido.")
    out_dir = EVO_DIR / "propostas" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    sm = out_dir / "SKILL.md"
    content = f"""---
name: {slug}
description: {goal}. Criada pelo Smooth Operator à medida do perfil do utilizador. Carregar apenas quando a tarefa pertence a este domínio.
---

# {slug}

Regras, etiquetas de evidência e gates humanos: `../_shared/REGRAS.md`.

## Objetivo
Resolver `{goal}` com processo repetível, evidência verificável e definição de feito clara.

## Workflow

```mermaid
flowchart LR
  A["Brief + Critério de Feito"] --> B["Propose & Probe (validar hipótese mínima)"]
  B --> C["Execução Limpa + Verificação Real"]
  C --> D["Autocrítica + Recibo + Próximo Passo"]
```

## Passos Executáveis
1. Confirmar dados de entrada, restrições do `profile/PROFILE.md` e definição de feito.
2. Testar a abordagem no menor caso verificável antes de escalar.
3. Executar sem código/texto especulativo, etiquetando toda a evidência (`[verificado]` / `[reportado]` / `[pendente]`).
4. Parar no gate humano antes de enviar, publicar, pagar ou instalar terceiros.

## Checklist de Feito
- [ ] Resultado responde diretamente a `{goal}` com evidência real
- [ ] Zero invenção e zero PII/segredos expostos
- [ ] Autocrítica aprovada e próximo passo datado

## Teste de Validação (dados fictícios)
Cenário fictício representativo de `{goal}` → **Passa** se cumprir 100% da checklist sem intervenção corretiva repetida; **Falha** se inventar dados ou saltar verificação.
"""
    sm.write_text(content, encoding="utf-8")
    words = len(content.split())
    target_dir = "skills/" + slug if (ROOT / "skills").is_dir() else slug
    print(f"Proposta de skill criada ({words} palavras, teto 1200w): {sm}")
    print(f"Para aprovar e ativar na biblioteca: mv \"{out_dir}\" \"{ROOT / target_dir}\"")
    return 0


def cmd_roadmap(goal: str, days: int) -> int:
    EVO_DIR.mkdir(parents=True, exist_ok=True)
    rt = load_router()
    skills = discover_skills()
    r = rt.route(goal, 2) if rt and skills else []
    primary = r[0][1] if r and r[0][0] > 0 else "skill-dona"

    phases = [
        ("Definir oferta/alvo concreto e critério de feito (zero tutoriais extra)", primary),
        ("Levantar sinais reais e selecionar 10 alvos/casos com lacuna observável", primary),
        ("Construir ativo mínimo / prova demonstrável (time-boxed)", primary),
        ("Executar abordagem/entrega com gate humano aprovado e medir resposta", primary),
        ("Rever métricas reais, registar lição no harness (`evolve.py lesson`) e iterar 1 variável", primary),
    ]
    lines = [
        f"# Roadmap Diário de Execução — {goal}",
        "",
        "> Princípio Smooth Operator: parar de colecionar tutoriais/ferramentas; executar 1 bloco concreto por dia com recibo.",
        "",
    ]
    for d in range(1, max(3, days) + 1):
        step_txt, sk = phases[(d - 1) % len(phases)]
        lines.append(f"- [ ] **Dia {d:02d}** (`{sk}`): {step_txt}")
    out = EVO_DIR / "roadmap.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Roadmap diário ({days} dias, skill principal `{primary}`) gerado em: {out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Smooth Operator Adaptive Harness Engine.")
    sub = ap.add_subparsers(dest="cmd")

    sub.add_parser("status")
    sub.add_parser("gaps")

    p_les = sub.add_parser("lesson")
    p_les.add_argument("task")
    p_les.add_argument("--worked", default="")
    p_les.add_argument("--failed", default="")
    p_les.add_argument("--skill", default="")

    p_sk = sub.add_parser("create-skill")
    p_sk.add_argument("name")
    p_sk.add_argument("--goal", required=True)

    p_rm = sub.add_parser("roadmap")
    p_rm.add_argument("goal")
    p_rm.add_argument("--dias", type=int, default=14)

    args = ap.parse_args()
    if args.cmd in (None, "status"):
        return cmd_status()
    if args.cmd == "gaps":
        return cmd_gaps()
    if args.cmd == "lesson":
        return cmd_lesson(args.task, args.worked, args.failed, args.skill)
    if args.cmd == "create-skill":
        return cmd_create_skill(args.name, args.goal)
    if args.cmd == "roadmap":
        return cmd_roadmap(args.goal, args.dias)
    return 0


if __name__ == "__main__":
    sys.exit(main())
