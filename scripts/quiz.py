#!/usr/bin/env python3
"""Quiz Smooth Operator de implementação do TheMagicToolKit (pessoal e AGI).

Filosofia Smooth Operator:
  1. Exige autorização explícita ('authorized' -> STATUS: AUTHORIZED em profile/AUTHORIZED.md).
  2. Lê tudo primeiro via `scripts/discover.py` (memória, projetos ativos, stack, sessões,
     skills/bloat e DeskDive) para já saber o que tens, o que sugerir e pré-preencher o perfil.
  3. Por defeito pergunta APENAS as decisões humanas que os ficheiros não adivinham
     (usa `--completo` se quiseres responder às 23 perguntas de raiz).
  4. Pergunta se queres ativar DeskDive (se ainda não estiver instalado) e fecha SEMPRE
     perguntando se queres fazer o acompanhamento semanal (quiz + relatório + novidades).

Uso:
  python3 scripts/quiz.py                 # modo Smooth Operator (lê tudo + pergunta só lacunas)
  python3 scripts/quiz.py --authorized    # quando 'authorized' já foi dado na conversa/install.sh
  python3 scripts/quiz.py --completo      # faz todas as 23 perguntas
"""
import argparse
import datetime
import json
import pathlib
import subprocess
import sys

FULL_QUESTIONS = [
    ("trabalho_principal", "Qual é o teu trabalho principal, em uma frase?"),
    ("clientes", "Quem são os teus clientes/público? Quem paga e quem decide?"),
    ("mercado", "Em que mercado e geografia atuas? O que o torna particular?"),
    ("vantagem", "Qual é a tua vantagem injusta? O que só tu sabes fazer bem?"),
    ("objetivo_90d", "Qual é o objetivo nº 1 dos próximos 90 dias?"),
    ("objetivo_12m", "E dos próximos 12 meses?"),
    ("metrica", "Como medes sucesso? (receita, margem/hora, clientes, tempo…)"),
    ("estrangulamento", "Qual é o maior estrangulamento atual?"),
    ("papel_ia", "Para que vais usar especificamente esta IA no teu fluxo?"),
    ("entregas", "Que entregas produzes repetidamente? (websites, apps, vídeo…)"),
    ("definicao_feito", "Para a entrega principal, qual é a definição de 'feito'?"),
    ("trabalho_novo", "Que trabalho novo queres começar nos próximos 6 meses?"),
    ("ferramentas", "Que ferramentas e IAs usas todos os dias? Onde falham contigo?"),
    ("maquinas", "Que máquinas tens e onde corre o trabalho?"),
    ("dados", "Onde vivem os teus dados? O que nunca pode sair daí?"),
    ("qualidade", "O que te faz rejeitar uma entrega de imediato?"),
    ("tom", "Que tom e língua queres no output?"),
    ("modo_output", "Modo Smooth Operator (silencioso / smooth / detalhado) [smooth]:"),
    ("gates", "O que o agente nunca faz sem a tua aprovação?"),
    ("orcamento", "Orçamento mensal para ferramentas/modelos e tempo de supervisão aceitável?"),
    ("aprender", "Que temas queres dominar melhor? Que fontes respeitas?"),
    ("referencias", "Quem são os melhores na tua área? O que fazem que tu ainda não fazes?"),
    ("pessoal", "Queres skills pessoais? (treino, finanças, hábitos… ou 'não')"),
]

SMOOTH_KEYS = {
    "trabalho_principal", "objetivo_90d", "estrangulamento",
    "papel_ia", "qualidade", "modo_output", "gates",
}

DOMAINS = {
    "website": "web", "site": "web", "landing": "web", "seo": "web", "next.js": "web",
    "app": "engenharia", "aplicação": "engenharia", "software": "engenharia",
    "typescript": "engenharia", "python": "engenharia", "cloudflare": "engenharia", "supabase": "engenharia",
    "workflow": "automação", "automação": "automação", "agente": "automação", "deskdive": "automação",
    "loja": "ecommerce", "shopify": "ecommerce", "ecommerce": "ecommerce",
    "vídeo": "conteúdo", "video": "conteúdo", "reel": "conteúdo",
    "conteúdo": "conteúdo", "social": "conteúdo", "design": "conteúdo",
    "vendas": "negócio", "clientes": "negócio", "proposta": "negócio",
    "pesquisa": "pesquisa", "dados": "pesquisa", "relatório": "pesquisa",
}

DIAS_MAP = {
    "segunda": "segunda", "seg": "segunda",
    "terça": "terça", "terca": "terça", "ter": "terça",
    "quarta": "quarta", "qua": "quarta",
    "quinta": "quinta", "qui": "quinta",
    "sexta": "sexta", "sex": "sexta",
    "sábado": "sábado", "sabado": "sábado", "sab": "sábado",
    "domingo": "domingo", "dom": "domingo",
}


def toolkit_name(root: pathlib.Path) -> str:
    sm = root / "SKILL.md"
    if sm.exists():
        for line in sm.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("name:"):
                return line.split(":", 1)[1].strip() or "my-toolkit"
    return "my-toolkit"


def ask(prompt: str) -> str:
    return input(f"{prompt}\n> ").strip()


def ensure_discovery(root: pathlib.Path) -> dict:
    disc_json = root / "profile/discovery.json"
    disc_py = root / "scripts/discover.py"
    if not disc_json.exists() and disc_py.exists():
        subprocess.run([sys.executable, str(disc_py)], check=False)
    if disc_json.exists():
        try:
            return json.loads(disc_json.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def main() -> int:
    ap = argparse.ArgumentParser(description="Quiz Smooth Operator do TheMagicToolKit.")
    ap.add_argument("--rapido", action="store_true", help="Alias compatível (modo Smooth Operator é já o defeito)")
    ap.add_argument("--completo", action="store_true", help="Faz todas as 23 perguntas sem saltar o pré-preenchido")
    ap.add_argument("--authorized", "--autorizado", action="store_true", help="Autorização já confirmada")
    args = ap.parse_args()

    root = pathlib.Path(__file__).resolve().parent.parent
    profile_dir = root / "profile"
    auth_file = profile_dir / "AUTHORIZED.md"
    name = toolkit_name(root)

    print(f"=== {name} — Smooth Operator Setup & Quiz ===")
    already_auth = args.authorized or (
        auth_file.exists() and "status: AUTHORIZED" in auth_file.read_text(encoding="utf-8", errors="ignore")
    )
    try:
        if not already_auth:
            confirm = ask(
                "Passo 0 — Escreve 'authorized' para autorizar instalação + leitura Smooth Operator do teu ambiente:"
            ).lower()
            if confirm not in ("authorized", "autorizado"):
                print("STATUS: UNAUTHORIZED — quiz cancelado; nada foi lido nem gravado.")
                return 1
        print("STATUS: AUTHORIZED")

        # Passo Modular: ninguém é obrigado a levar um pacote monolítico
        mod_py = root / "scripts/modules.py"
        chosen_preset = "full"
        if mod_py.exists() and not (root / "profile/modules.json").exists():
            mode_ans = ask(
                "\nEscolhe o teu modo (não precisas de levar tudo):\n"
                "  1 = Só Skill Finder (lite — sem DeskDive, sem scans profundos, sem rotinas)\n"
                "  2 = Escolher módulos à medida (custom)\n"
                "  3 = Smooth Operator Completo (full — recomendado) [3]:"
            ).strip().lower()
            if mode_ans in ("1", "lite"):
                chosen_preset = "lite"
                subprocess.run([sys.executable, str(mod_py), "preset", "lite"], check=False)
                profile_dir.mkdir(exist_ok=True)
                ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                auth_file.write_text(f"# Autorização — {name}\n\n- status: AUTHORIZED\n- data_utc: {ts}\n- preset: lite\n", encoding="utf-8")
                (profile_dir / "semanal.md").write_text("ativo: nao\ndia: segunda\n", encoding="utf-8")
                out = profile_dir / "PROFILE.md"
                out.write_text(
                    f"# Perfil Modular — {name} (Modo Lite: Só Skill Finder)\n\n"
                    f"- Status: AUTHORIZED ({ts})\n- Preset: lite (apenas router 1-skill por tarefa ativo)\n",
                    encoding="utf-8",
                )
                print(f"\nSTATUS: AUTHORIZED | Modo Lite (Só Skill Finder) ativo em {out}")
                return 0
            elif mode_ans in ("2", "custom"):
                chosen_preset = "custom"
                mods_cfg = {"skill_finder": True}
                for mkey, mlabel in [
                    ("personalizacao_profunda", "Personalização profunda (memória, ficheiros Zero-Delete e MCPs/Apps)"),
                    ("deskdive", "DeskDive (controlo desktop Rust + MCP)"),
                    ("oportunidades", "Procura de oportunidades, novas skills e roadmaps"),
                    ("notificacoes_rotinas", "Notificações e check-in/relatório semanal"),
                    ("code_checks", "Code checks (lint anti-slop, PII e verify)"),
                    ("rust_std_opt", "Otimização Rust & Stdlib 80–100%"),
                ]:
                    yn = ask(f"  Ativar módulo '{mlabel}'? (sim/não) [sim]:").lower()
                    mods_cfg[mkey] = yn not in ("nao", "não", "n", "no")
                    subprocess.run([sys.executable, str(mod_py), "enable" if mods_cfg[mkey] else "disable", mkey], check=False)
            else:
                subprocess.run([sys.executable, str(mod_py), "preset", "full"], check=False)

        disc = ensure_discovery(root)
        skills = disc.get("toolkit_skills", [])
        projects = disc.get("projects", [])
        active_projs = [p for p in projects if p.get("state") == "ativo"]
        stacks = sorted({s for p in projects for s in p.get("stack", [])})
        clis = disc.get("clis", [])
        memories = disc.get("memories", [])
        suggestions = disc.get("suggestions", [])
        deskdive = disc.get("deskdive", {})

        if disc:
            print("\n--- Leitura Smooth Operator concluída (pré-preenchido automaticamente) ---")
            print(f"  Biblioteca: {len(skills)} skill(s) | Memórias lidas: {len(memories)} ficheiro(s)")
            print(f"  Projetos:   {len(active_projs)} ativos de {len(projects)} ({', '.join(p['name'] for p in active_projs[:5]) or 'nenhum recente'})")
            print(f"  Stack/CLIs: {', '.join(stacks + clis[:8]) or 'padrão'}")
            print(f"  DeskDive:   {'instalado' if deskdive.get('installed') else 'disponível em scripts/deskdive.sh'}")
            if suggestions:
                print(f"  Sugestões:  {len(suggestions)} pronta(s) em profile/INTEGRATION.md")
            print("Responde só às decisões humanas abaixo (Enter aceita o defeito).\n")

        use_smooth = bool(disc) and not args.completo
        questions = [q for q in FULL_QUESTIONS if (not use_smooth or q[0] in SMOOTH_KEYS)]
        answers = {}
        for key, question in questions:
            val = ask(question)
            if key == "modo_output" and not val:
                val = "smooth"
            answers[key] = val

        # Pergunta opcional Organização / Limpeza reversível de skills antigas
        limpar_antigas = False
        if (root / "scripts/organize.py").exists():
            if not (root / "profile/MAPA-FICHEIROS.md").exists():
                subprocess.run([sys.executable, str(root / "scripts/organize.py")], check=False)
            org_ans = ask(
                "\nMapa dos teus ficheiros gerado em profile/MAPA-FICHEIROS.md (zero ficheiros apagados).\n"
                "Queres arquivar já as skills antigas fora do toolkit em ~/.toolkit-archive/ (100% reversível, sem apagar nada)? (sim/não) [não]:"
            ).lower()
            limpar_antigas = org_ans in ("sim", "s", "yes", "y")

        # Pergunta opcional Conexões (MCPs / APIs / Apps que já usa + poda de placeholders)
        podar_mcps = False
        if (root / "scripts/connections.py").exists():
            if not (root / "profile/connections.json").exists():
                subprocess.run([sys.executable, str(root / "scripts/connections.py")], check=False)
            conn_p = root / "profile/connections.json"
            if conn_p.exists():
                cdata = json.loads(conn_p.read_text(encoding="utf-8"))
                ready_mcps = sorted({m["name"] for m in cdata.get("mcps", []) if m.get("status") == "READY"})
                dead_mcps = [m for m in cdata.get("mcps", []) if m.get("status") in ("PLACEHOLDER", "DEMO_BLOAT")]
                apps_names = [a["name"] for a in cdata.get("apps", [])[:8]]
                print(f"\n--- Conexões detetadas (MCPs, APIs e Apps que já usas) ---")
                print(f"  MCPs prontos: {', '.join(ready_mcps) or 'nenhum'}")
                print(f"  Apps úteis:   {', '.join(apps_names) or 'padrão'}")
                if dead_mcps:
                    mcp_ans = ask(
                        f"Detetei {len(dead_mcps)} entrada(s) MCP com chave placeholder/demo a gastar contexto.\n"
                        "Queres limpá-las com backup reversível em ~/.toolkit-archive/? (sim/não) [não]:"
                    ).lower()
                    podar_mcps = mcp_ans in ("sim", "s", "yes", "y")

        # Pergunta opcional DeskDive quando ainda não está instalado
        instalar_dd = False
        if not deskdive.get("installed") and (root / "scripts/deskdive.sh").exists():
            dd_ans = ask(
                "\nQueres instalar e ligar já o DeskDive nativo (controlo desktop Rust <6ms + MCP stdio)? (sim/não) [não]:"
            ).lower()
            instalar_dd = dd_ans in ("sim", "s", "yes", "y")

        print("\n--- Acompanhamento semanal ---")
        semanal_raw = ask(
            "Queres fazer o quiz e relatório semanal (prioridades + novidades/notícias com base na memória)? (sim/não)"
        ).lower()
        quer_semanal = semanal_raw in ("sim", "s", "yes", "y")
        dia_semanal = "segunda"
        fontes_novidades = []
        if quer_semanal:
            dia_in = ask("Em que dia da semana preferes fazer o check-in semanal? [segunda]:").lower()
            dia_semanal = DIAS_MAP.get(dia_in, "segunda")
            temas_in = ask("Que fontes, sites ou temas queres acompanhar nas novidades semanais? (separa por vírgula):")
            fontes_novidades = [x.strip() for x in temas_in.split(",") if x.strip()]
    except (EOFError, KeyboardInterrupt):
        print("\nQuiz interrompido; nada foi guardado.")
        return 1

    profile_dir.mkdir(exist_ok=True)
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if limpar_antigas:
        subprocess.run(
            [sys.executable, str(root / "scripts/organize.py"), "--limpar-skills-antigas", "--apply", "--authorized"],
            check=False,
        )

    if podar_mcps:
        subprocess.run(
            [sys.executable, str(root / "scripts/connections.py"), "--prune-placeholders", "--apply", "--authorized"],
            check=False,
        )

    if instalar_dd:
        subprocess.run(["bash", str(root / "scripts/deskdive.sh"), "install", "--authorized"], check=False)
        subprocess.run(["bash", str(root / "scripts/deskdive.sh"), "mcp", "--apply", "--authorized"], check=False)
        disc = ensure_discovery(root)
        deskdive = disc.get("deskdive", deskdive)

    auth_file.write_text(
        "\n".join([
            f"# Autorização Smooth Operator — {name}",
            "",
            "- status: AUTHORIZED",
            f"- data_utc: {ts}",
            f"- toolkit: {root}",
            "- escopo: symlinks + hook + leitura integral local Smooth Operator (só leitura, sem segredos/rede)",
            "",
        ]),
        encoding="utf-8",
    )

    (profile_dir / "semanal.md").write_text(
        f"ativo: {'sim' if quer_semanal else 'nao'}\ndia: {dia_semanal}\n",
        encoding="utf-8",
    )
    fontes_file = profile_dir / "fontes.md"
    if fontes_novidades or not fontes_file.exists():
        flines = [
            "# Fontes de novidades",
            "<!-- Sites, feeds, newsletters ou temas que queres acompanhar. Uma por linha. -->",
        ] + [f"- {f}" for f in fontes_novidades]
        fontes_file.write_text("\n".join(flines) + "\n", encoding="utf-8")

    combined_text = (" ".join(answers.values()) + " " + " ".join(stacks)).lower()
    domains = sorted({d for k, d in DOMAINS.items() if k in combined_text})
    modo = answers.get("modo_output") or "smooth"

    lines = [
        f"# Perfil pessoal Smooth Operator — {name}",
        "",
        f"- Status: AUTHORIZED ({ts})",
        f"- Modo de output: {modo}",
        f"- Acompanhamento semanal: {'ativo (' + dia_semanal + ')' if quer_semanal else 'desligado'}",
        f"- DeskDive nativo: {'ativo (' + deskdive.get('binary', '') + ')' if deskdive.get('installed') else 'pronto sob demanda (scripts/deskdive.sh)'}",
        "",
        "## Contexto lido automaticamente do ambiente (`profile/INTEGRATION.md`)",
        f"- Projetos ativos detetados: {', '.join(p['path'] for p in active_projs[:8]) or '(nenhum recente)'}",
        f"- Stack & ferramentas detetadas: {', '.join(stacks + clis[:10]) or '(padrão)'}",
        f"- Ficheiros de memória/regras integrados: {len(memories)}",
        "",
        "## Decisões de implementação",
        "",
    ]
    for key, question in questions:
        if answers.get(key):
            lines += [f"**{question}**", answers[key], ""]

    if suggestions:
        lines += ["## Próximas sugestões Smooth Operator", ""]
        for s in suggestions[:5]:
            lines.append(f"- {s}")
        lines.append("")

    if skills:
        lines += [
            "## Biblioteca ativa neste toolkit",
            "",
            f"{len(skills)} skills prontas a usar (carregar 1 por tarefa): " + ", ".join(f"`{s}`" for s in skills),
            "",
        ]
    else:
        lines += [
            "## Skills nucleares sugeridas",
            "",
            "Domínios detetados (respostas + projetos reais): " + (", ".join(domains) if domains else "a definir com a IA"),
            "",
            "Próximo passo: a IA propõe 5–11 skills nucleares com base neste perfil e em `profile/INTEGRATION.md`,",
            "para aprovares antes de criar.",
            "",
        ]

    out = profile_dir / "PROFILE.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSTATUS: AUTHORIZED | Perfil Smooth Operator guardado em {out}")
    print(f"Semanal: {'ligado (' + dia_semanal + ')' if quer_semanal else 'desligado'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
