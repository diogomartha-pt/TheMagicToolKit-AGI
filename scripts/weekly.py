#!/usr/bin/env python3
"""Quiz semanal + relatório semanal, por utilizador (dados em profile/, fora do git).

  python3 scripts/weekly.py              # estado da semana
  python3 scripts/weekly.py init         # cria profile/ (nunca sobrescreve)
  python3 scripts/weekly.py optin [--dia segunda]   # liga o check-in semanal (pergunta no quiz)
  python3 scripts/weekly.py optout       # desliga-o
  python3 scripts/weekly.py lembrete     # imprime lembrete só se ligado e quiz da semana por fazer (usado pelo hook)
  python3 scripts/weekly.py quiz [-i]    # cria o quiz da semana (-i responde no terminal)
  python3 scripts/weekly.py report       # gera o relatório da semana a partir do quiz

Offline e determinístico: só lê o repo e profile/, só escreve em profile/.
As novidades/notícias são preenchidas pela IA (com fontes citadas) a seguir
ao `report`, seguindo _shared/RELATORIO-SEMANAL.md.
"""
import argparse
import datetime
import importlib.util
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE = ROOT / "profile"
QUESTIONS = [
    "O que fizeste esta semana com IA? (tarefas/projetos)",
    "O que correu bem e queres repetir?",
    "O que falhou ou te fez perder tempo?",
    "Foco da próxima semana (máx. 3, uma linha cada)",
    "Que skill ou método sentiste falta?",
    "Que correção repetiste à IA? (vira regra)",
    "Que notícias/temas queres acompanhar esta semana?",
]
FONTES_MD = """# Fontes de novidades
<!-- Sites, feeds, newsletters ou temas que queres acompanhar. Uma por linha.
     Sem linhas, o relatório não procura novidades. -->
"""


def week_id(d=None):
    y, w, _ = (d or datetime.date.today()).isocalendar()
    return "%d-W%02d" % (y, w)


def write_new(path, text):
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def init():
    made = [write_new(PROFILE / "fontes.md", FONTES_MD)]
    (PROFILE / "quiz").mkdir(parents=True, exist_ok=True)
    (PROFILE / "relatorios").mkdir(parents=True, exist_ok=True)
    print("profile/ pronto (%d ficheiro(s) novo(s)). Perfil: python3 scripts/quiz.py. Novidades: edita fontes.md." % sum(made))


def quiz(interactive):
    init()
    path = PROFILE / "quiz" / ("%s.md" % week_id())
    if path.exists():
        print("Quiz desta semana já existe: %s" % path)
        return
    answers = []
    for q in QUESTIONS:
        a = ""
        if interactive:
            print("\n" + q)
            a = sys.stdin.readline().strip()
        answers.append((q, a))
    body = "# Quiz %s\n" % week_id()
    for i, (q, a) in enumerate(answers, 1):
        body += "\n## %d. %s\n%s\n" % (i, q, a or "<!-- resposta -->")
    path.write_text(body, encoding="utf-8")
    print("Quiz criado: %s" % path)


def parse_quiz(path):
    out = {}
    for m in re.finditer(r"^## (\d+)\. .*?\n(.*?)(?=^## |\Z)", path.read_text(encoding="utf-8"), re.S | re.M):
        txt = re.sub(r"<!--.*?-->", "", m.group(2), flags=re.S).strip()
        out[int(m.group(1))] = [l.strip("-• \t") for l in txt.splitlines() if l.strip("-• \t")]
    return out


def router():
    spec = importlib.util.spec_from_file_location("route_skill", ROOT / "_shared/scripts/route_skill.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def report():
    qpath = PROFILE / "quiz" / ("%s.md" % week_id())
    if not qpath.exists():
        sys.exit("Sem quiz desta semana. Corre: python3 scripts/weekly.py quiz")
    ans = parse_quiz(qpath)
    if not any(ans.values()):
        sys.exit("O quiz está por responder: %s" % qpath)
    rt = router()
    lines = ["# Relatório %s\n" % week_id(), "## Resumo da semana"]
    for k, label in ((1, "Feito"), (2, "Funcionou"), (3, "Falhou")):
        for a in ans.get(k, []):
            lines.append("- %s: %s" % (label, a))
    lines.append("\n## O que fazer (por prioridade)")
    for n, item in enumerate(ans.get(4, []), 1):
        r = rt.route(item, 1)
        hint = " → skill sugerida: `%s`" % r[0][1] if r and r[0][0] > 0 else " → sem skill clara (ver _shared/DESCOBERTA-EXTERNA.md)"
        lines.append("%d. %s%s" % (n, item, hint))
    gaps = ans.get(5, []) + ans.get(6, [])
    lines.append("\n## Propostas ao toolkit (precisam de aprovação)")
    lines += ["- %s" % g for g in gaps] or ["- (nenhuma)"]
    ftxt = re.sub(r"<!--.*?-->", "", (PROFILE / "fontes.md").read_text(encoding="utf-8"), flags=re.S) \
        if (PROFILE / "fontes.md").exists() else ""
    fontes = [l.strip("-• \t") for l in ftxt.splitlines() if l.strip() and not l.startswith("#")]
    temas = ans.get(7, [])
    lines.append("\n## Novidades (a preencher pela IA com fonte e etiqueta de evidência)")
    lines += ["- Fonte a verificar: %s" % f for f in fontes + temas] or ["- (sem fontes nem temas definidos)"]
    lines.append("\n## Decisões pendentes\n- (a preencher)")
    out = PROFILE / "relatorios" / ("%s.md" % week_id())
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Relatório criado: %s" % out)


DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def read_semanal():
    p = PROFILE / "semanal.md"
    cfg = {"ativo": "nao", "dia": "segunda"}
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                cfg[k.strip().lower()] = v.strip().lower()
    return cfg


def write_semanal(ativo, dia):
    PROFILE.mkdir(parents=True, exist_ok=True)
    (PROFILE / "semanal.md").write_text("ativo: %s\ndia: %s\n" % (ativo, dia), encoding="utf-8")


def optin(dia):
    dia = (dia or "segunda").lower()
    if dia not in DIAS:
        sys.exit("Dia inválido. Usa um de: %s" % ", ".join(DIAS))
    write_semanal("sim", dia)
    print("Check-in semanal ligado (%s). O hook lembra no início de sessão; "
          "para lembrete fora das sessões, agenda na tua ferramenta (ex.: /schedule)." % dia)


def optout():
    write_semanal("nao", read_semanal()["dia"])
    print("Check-in semanal desligado.")


def lembrete():
    cfg = read_semanal()
    if cfg["ativo"] != "sim":
        return
    if (PROFILE / "quiz" / ("%s.md" % week_id())).exists():
        return
    hoje = datetime.date.today().weekday()
    alvo = DIAS.index(cfg["dia"]) if cfg["dia"] in DIAS else 0
    if hoje >= alvo:
        print("[TheMagicToolKit] Check-in semanal por fazer (%s). Pergunta à pessoa se quer fazê-lo agora: "
              "python3 scripts/weekly.py quiz -i" % week_id())


def status():
    w = week_id()
    print("Semana %s" % w)
    cfg = read_semanal()
    print("  semanal    %s%s" % ("ligado (%s)" % cfg["dia"] if cfg["ativo"] == "sim" else "desligado",
                                 "" if (PROFILE / "semanal.md").exists() else " [por perguntar]"))
    for label, p in (("perfil", PROFILE / "PROFILE.md"), ("quiz", PROFILE / "quiz" / (w + ".md")),
                     ("relatório", PROFILE / "relatorios" / (w + ".md"))):
        print("  %-10s %s" % (label, "OK" if p.exists() else "por fazer"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["init", "quiz", "report", "optin", "optout", "lembrete"])
    ap.add_argument("-i", "--interativo", action="store_true")
    ap.add_argument("--dia")
    a = ap.parse_args()
    {"init": init, "quiz": lambda: quiz(a.interativo), "report": report, "optin": lambda: optin(a.dia),
     "optout": optout, "lembrete": lembrete, None: status}[a.cmd]()


if __name__ == "__main__":
    main()
