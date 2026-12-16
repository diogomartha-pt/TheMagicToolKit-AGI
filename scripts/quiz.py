#!/usr/bin/env python3
"""Quiz profundo de arranque do TheMagicToolKit AGI.

Sem dependências. Gera profile/PROFILE.md local a partir das respostas.
O perfil é teu: fica na tua máquina e não é enviado para lado nenhum.
"""
import pathlib
import sys

QUESTIONS = [
    ("trabalho_principal", "Qual é o teu trabalho principal, em uma frase?"),
    ("clientes", "Quem são os teus clientes/público? Quem paga e quem decide?"),
    ("mercado", "Em que mercado e geografia atuas? O que o torna particular?"),
    ("vantagem", "Qual é a tua vantagem injusta? O que só tu sabes fazer bem?"),
    ("objetivo_90d", "Qual é o objetivo dos próximos 90 dias?"),
    ("objetivo_12m", "E dos próximos 12 meses?"),
    ("metrica", "Como medes sucesso? (receita, margem/hora, clientes, tempo…)"),
    ("estrangulamento", "Qual é o estrangulamento atual?"),
    ("entregas", "Que entregas produzes repetidamente? (websites, apps, vídeo…)"),
    ("definicao_feito", "Para a entrega principal, qual é a definição de 'feito'?"),
    ("trabalho_novo", "Que trabalho novo queres começar nos próximos 6 meses?"),
    ("ferramentas", "Que ferramentas e IAs usas todos os dias? Onde falham contigo?"),
    ("maquinas", "Que máquinas tens e onde corre o trabalho?"),
    ("dados", "Onde vivem os teus dados? O que nunca pode sair daí?"),
    ("qualidade", "O que te faz rejeitar uma entrega de imediato?"),
    ("tom", "Que tom e língua queres no output?"),
    ("gates", "O que o agente nunca faz sem a tua aprovação?"),
    ("orcamento", "Orçamento mensal para ferramentas/modelos e tempo de supervisão aceitável?"),
    ("aprender", "Que temas queres dominar melhor? Que fontes respeitas?"),
    ("referencias", "Quem são os melhores na tua área? O que fazem que tu ainda não fazes?"),
    ("observer", "Com que frequência vigiar novidades da tua área?"),
    ("pessoal", "Queres skills pessoais? (treino, finanças, hábitos… ou 'não')"),
]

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


def main() -> int:
    print("TheMagicToolKit AGI — quiz profundo de arranque")
    print("Responde com detalhe. Enter vazio salta a pergunta.\n")
    answers = {}
    for key, question in QUESTIONS:
        try:
            answers[key] = input(f"{question}\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nQuiz interrompido; nada foi guardado.")
            return 1
    text = " ".join(answers.values()).lower()
    domains = sorted({d for k, d in DOMAINS.items() if k in text})
    root = pathlib.Path(__file__).resolve().parent.parent
    profile_dir = root / "profile"
    profile_dir.mkdir(exist_ok=True)
    lines = [
        "# Perfil pessoal — TheMagicToolKit AGI",
        "",
        "Gerado pelo quiz de arranque. Edita à mão quando quiseres;",
        "este ficheiro é local e não deve ser publicado.",
        "",
        "## Respostas",
        "",
    ]
    for key, question in QUESTIONS:
        if answers.get(key):
            lines += [f"**{question}**", answers[key], ""]
    lines += [
        "## Skills nucleares sugeridas",
        "",
        "Domínios detetados nas respostas: "
        + (", ".join(domains) if domains else "a definir com a IA"),
        "",
        "Próximo passo: entrega este perfil à tua IA e pede-lhe que",
        "proponha 5–11 skills nucleares com workflow, checklist e",
        "teste de validação, para aprovares antes de usar.",
        "",
    ]
    out = profile_dir / "PROFILE.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"\nPerfil guardado em {out}")
    print("Domínios sugeridos:", ", ".join(domains) or "a definir")
    return 0


if __name__ == "__main__":
    sys.exit(main())
