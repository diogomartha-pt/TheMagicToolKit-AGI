#!/usr/bin/env python3
"""Quiz de implementação e arranque do TheMagicToolKit (pessoal e AGI).

Sem dependências externas. Corre sempre que implementas o toolkit numa IA/ambiente:
  1. Garante autorização explícita ('authorized' -> STATUS: AUTHORIZED em profile/AUTHORIZED.md).
  2. Regista que fontes de memória ficam autorizadas neste ambiente.
  3. Gera profile/PROFILE.md local (fora do git), detetando skills já existentes.
  4. Pergunta no fim se queres fazer o quiz + relatório semanal (profile/semanal.md + fontes.md).

Uso:
  python3 scripts/quiz.py                 # quiz completo
  python3 scripts/quiz.py --rapido        # quiz rápido (ideal ao implementar biblioteca já criada noutra IA)
  python3 scripts/quiz.py --authorized    # quando a autorização já foi dada na conversa/install.sh
"""
import argparse
import datetime
import pathlib
import sys

FULL_QUESTIONS = [
    ("trabalho_principal", "Qual é o teu trabalho principal, em uma frase?"),
    ("clientes", "Quem são os teus clientes/público? Quem paga e quem decide?"),
    ("mercado", "Em que mercado e geografia atuas? O que o torna particular?"),
    ("vantagem", "Qual é a tua vantagem injusta? O que só tu sabes fazer bem?"),
    ("objetivo_90d", "Qual é o objetivo dos próximos 90 dias?"),
    ("objetivo_12m", "E dos próximos 12 meses?"),
    ("metrica", "Como medes sucesso? (receita, margem/hora, clientes, tempo…)"),
    ("estrangulamento", "Qual é o estrangulamento atual?"),
    ("papel_ia", "Para que vais usar especificamente esta IA no teu fluxo?"),
    ("entregas", "Que entregas produzes repetidamente? (websites, apps, vídeo…)"),
    ("definicao_feito", "Para a entrega principal, qual é a definição de 'feito'?"),
    ("trabalho_novo", "Que trabalho novo queres começar nos próximos 6 meses?"),
    ("ferramentas", "Que ferramentas e IAs usas todos os dias? Onde falham contigo?"),
    ("maquinas", "Que máquinas tens e onde corre o trabalho?"),
    ("dados", "Onde vivem os teus dados? O que nunca pode sair daí?"),
    ("qualidade", "O que te faz rejeitar uma entrega de imediato?"),
    ("tom", "Que tom e língua queres no output?"),
    ("modo_output", "Modo de transparência (silencioso / smooth / detalhado) [smooth]:"),
    ("gates", "O que o agente nunca faz sem a tua aprovação?"),
    ("orcamento", "Orçamento mensal para ferramentas/modelos e tempo de supervisão aceitável?"),
    ("aprender", "Que temas queres dominar melhor? Que fontes respeitas?"),
    ("referencias", "Quem são os melhores na tua área? O que fazem que tu ainda não fazes?"),
    ("pessoal", "Queres skills pessoais? (treino, finanças, hábitos… ou 'não')"),
]

QUICK_KEYS = {
    "trabalho_principal", "objetivo_90d", "estrangulamento", "papel_ia",
    "qualidade", "tom", "modo_output", "gates", "aprender",
}

DOMAINS = {
    "website": "web", "site": "web", "landing": "web", "seo": "web",
    "app": "engenharia", "aplicação": "engenharia", "software": "engenharia",
    "workflow": "automação", "automação": "automação", "agente": "automação",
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


def discover_skills(root: pathlib.Path):
    found = []
    for base in (root, root / "skills"):
        if not base.is_dir():
            continue
        for d in sorted(base.iterdir()):
            if d.is_dir() and not d.name.startswith(("_", ".")) and (d / "SKILL.md").exists():
                if d.name not in found:
                    found.append(d.name)
    return found


def toolkit_name(root: pathlib.Path) -> str:
    sm = root / "SKILL.md"
    if sm.exists():
        for line in sm.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("name:"):
                return line.split(":", 1)[1].strip() or "my-toolkit"
    return "my-toolkit"


def ask(prompt: str) -> str:
    return input(f"{prompt}\n> ").strip()


def main() -> int:
    ap = argparse.ArgumentParser(description="Quiz de implementação do TheMagicToolKit.")
    ap.add_argument("--rapido", action="store_true", help="Versão curta para implementar biblioteca existente noutra IA")
    ap.add_argument("--authorized", "--autorizado", action="store_true", help="Autorização já confirmada")
    args = ap.parse_args()

    root = pathlib.Path(__file__).resolve().parent.parent
    profile_dir = root / "profile"
    auth_file = profile_dir / "AUTHORIZED.md"
    name = toolkit_name(root)
    skills = discover_skills(root)

    print(f"=== {name} — Quiz de implementação ===")
    if skills:
        print(f"Biblioteca existente detetada: {len(skills)} skill(s) ({', '.join(skills)})")
    print("Enter vazio salta perguntas opcionais.\n")

    already_auth = args.authorized or (
        auth_file.exists() and "status: AUTHORIZED" in auth_file.read_text(encoding="utf-8", errors="ignore")
    )
    try:
        if not already_auth:
            confirm = ask("Passo 0 — Autorização obrigatória: escreve 'authorized' para autorizar este ambiente:").lower()
            if confirm not in ("authorized", "autorizado"):
                print("STATUS: UNAUTHORIZED — quiz cancelado; nada foi gravado.")
                return 1
        print("STATUS: AUTHORIZED\n")

        fontes_mem = ask(
            "Que fontes de memória/contexto autorizas esta IA a ler neste ambiente?\n"
            "(ex.: memória do agente, chats anteriores, ~/Workspaces — ou Enter para 'nenhuma')"
        ) or "nenhuma"

        questions = [q for q in FULL_QUESTIONS if (not args.rapido or q[0] in QUICK_KEYS)]
        answers = {}
        for key, question in questions:
            val = ask(question)
            if key == "modo_output" and not val:
                val = "smooth"
            answers[key] = val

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

    # 1. Grava/atualiza recibo AUTHORIZED
    auth_lines = [
        f"# Autorização de Instalação — {name}",
        "",
        "- status: AUTHORIZED",
        f"- data_utc: {ts}",
        f"- toolkit: {root}",
        "- escopo: perfil + symlinks/hook + regras de sessão",
        f"- fontes_autorizadas: {fontes_mem}",
        "",
    ]
    auth_file.write_text("\n".join(auth_lines), encoding="utf-8")

    # 2. Grava decisão semanal e fontes de novidades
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

    # 3. Gera profile/PROFILE.md
    text = " ".join(answers.values()).lower()
    domains = sorted({d for k, d in DOMAINS.items() if k in text})
    modo = answers.get("modo_output") or "smooth"

    lines = [
        f"# Perfil pessoal — {name}",
        "",
        f"- Status: AUTHORIZED ({ts})",
        f"- Modo de output: {modo}",
        f"- Acompanhamento semanal: {'ativo (' + dia_semanal + ')' if quer_semanal else 'desligado'}",
        "",
        "## Fontes de memória autorizadas",
        f"- {fontes_mem}",
        "",
        "## Respostas de implementação",
        "",
    ]
    for key, question in questions:
        if answers.get(key):
            lines += [f"**{question}**", answers[key], ""]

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
            "Domínios detetados nas respostas: " + (", ".join(domains) if domains else "a definir com a IA"),
            "",
            "Próximo passo: pede à tua IA que proponha 5–11 skills nucleares com workflow,",
            "checklist e teste de validação, para aprovares antes de criar.",
            "",
        ]

    out = profile_dir / "PROFILE.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nSTATUS: AUTHORIZED | Perfil guardado em {out}")
    print(f"Semanal: {'ligado (' + dia_semanal + ')' if quer_semanal else 'desligado'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
