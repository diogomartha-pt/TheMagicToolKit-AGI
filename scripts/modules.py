#!/usr/bin/env python3
"""Gestor Modular do TheMagicToolKit (`scripts/modules.py` — 100% Python stdlib).

Garante que o toolkit NUNCA impõe um pacote monolítico: cada pessoa escolhe entre
querer apenas um **Skill Finder puro (`lite`)**, escolher módulos à medida (`custom`),
ou ativar o **Smooth Operator completo (`full`)**.

Os 7 módulos:
  1. skill_finder            — Router zero-tokens (1 skill por tarefa, base leve sempre ativa)
  2. personalizacao_profunda — Leitura de memória, mapa de ficheiros Zero-Delete e conexões MCP/Apps
  3. deskdive                — Controlo desktop nativo em Rust (<6ms) + stdio MCP
  4. oportunidades           — Procura de lacunas, criação de skills e roadmaps diários (evolve.py)
  5. notificacoes_rotinas    — Lembretes de sessão, quiz semanal e relatório de novidades (weekly.py)
  6. code_checks             — Lint anti-slop/PII, auditoria de setup e gates de verificação
  7. rust_std_opt            — Otimização 100% stdlib / Rust e corte de 80–97% de bloat de contexto/MCPs

Uso:
  python3 scripts/modules.py                           # mostra preset e estado dos 7 módulos
  python3 scripts/modules.py preset lite|custom|full   # aplica um preset
  python3 scripts/modules.py enable <modulo>           # ativa 1 módulo (muda para custom)
  python3 scripts/modules.py disable <modulo>          # desativa 1 módulo (exceto skill_finder)
  python3 scripts/modules.py is-enabled <modulo>       # exit 0 se ativo, exit 1 se inativo (p/ scripts sh)
"""
import argparse
import datetime
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
MODULES_FILE = PROFILE_DIR / "modules.json"

CATALOG = [
    ("skill_finder", "Skill Finder (Core)", "Router zero-tokens: escolhe 1 skill por tarefa sem carregar a biblioteca toda."),
    ("personalizacao_profunda", "Personalização Profunda", "Lê memória, projetos, ficheiros (Zero-Delete) e MCPs/Apps locais após AUTHORIZED."),
    ("deskdive", "DeskDive Desktop & MCP", "Apontador e runtime Rust (~16 MB, <6ms) para controlo de ecrã + stdio MCP."),
    ("oportunidades", "Procura de Oportunidades", "Deteta lacunas face aos objetivos, propõe novas skills e gera roadmaps diários."),
    ("notificacoes_rotinas", "Notificações & Rotinas", "Lembrete no arranque de sessão + check-in e relatório semanal com novidades."),
    ("code_checks", "Code Checks & Qualidade", "Lint anti-slop, scan de PII/segredos e verificação estrutural (verify.sh)."),
    ("rust_std_opt", "Otimização Rust & Stdlib (80–100%)", "100% stdlib (0 deps npm/pip) + binários Rust + corte de 80–97% de contexto/MCPs mortos."),
]
VALID_KEYS = [k for k, _, _ in CATALOG]

PRESETS = {
    "lite": {k: (k == "skill_finder") for k in VALID_KEYS},
    "full": {k: True for k in VALID_KEYS},
}


def load_state() -> dict:
    if MODULES_FILE.is_file():
        try:
            d = json.loads(MODULES_FILE.read_text(encoding="utf-8"))
            mods = {k: bool(d.get("modules", {}).get(k, k == "skill_finder")) for k in VALID_KEYS}
            mods["skill_finder"] = True
            return {"preset": d.get("preset", "custom"), "updated_utc": d.get("updated_utc", ""), "modules": mods}
        except Exception:
            pass
    # Default: full if integration/profile already exists, otherwise full as Smooth Operator suggested default
    return {
        "preset": "full",
        "updated_utc": "",
        "modules": dict(PRESETS["full"]),
    }


def save_state(preset: str, mods: dict) -> dict:
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    mods = {k: (True if k == "skill_finder" else bool(mods.get(k, False))) for k in VALID_KEYS}
    if all(mods.values()):
        preset = "full"
    elif mods["skill_finder"] and not any(v for k, v in mods.items() if k != "skill_finder"):
        preset = "lite"
    state = {
        "preset": preset,
        "updated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "modules": mods,
    }
    MODULES_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return state


def print_status(state: dict):
    active_n = sum(1 for v in state["modules"].values() if v)
    print(f"== Perfil Modular: {state['preset'].upper()} ({active_n}/{len(VALID_KEYS)} módulos ativos) ==")
    for key, title, desc in CATALOG:
        mark = "[ON] " if state["modules"].get(key) else "[OFF]"
        lock = " (base obrigatória)" if key == "skill_finder" else ""
        print(f"  {mark} {key:24s} — {title}{lock}\n        {desc}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Gestor Modular do TheMagicToolKit.")
    sub = ap.add_subparsers(dest="cmd")

    sub.add_parser("status")
    sub.add_parser("json")

    p_pre = sub.add_parser("preset")
    p_pre.add_argument("name", choices=["lite", "custom", "full"])

    p_en = sub.add_parser("enable")
    p_en.add_argument("module", choices=VALID_KEYS)

    p_dis = sub.add_parser("disable")
    p_dis.add_argument("module", choices=VALID_KEYS)

    p_chk = sub.add_parser("is-enabled")
    p_chk.add_argument("module", choices=VALID_KEYS)

    args = ap.parse_args()
    state = load_state()

    if args.cmd in (None, "status"):
        print_status(state)
        return 0
    if args.cmd == "json":
        print(json.dumps({"state": state, "catalog": [{"key": k, "title": t, "desc": d} for k, t, d in CATALOG]}, ensure_ascii=False))
        return 0
    if args.cmd == "preset":
        if args.name in PRESETS:
            state = save_state(args.name, PRESETS[args.name])
        else:
            state = save_state("custom", state["modules"])
        print_status(state)
        return 0
    if args.cmd == "enable":
        mods = dict(state["modules"])
        mods[args.module] = True
        state = save_state("custom", mods)
        print_status(state)
        return 0
    if args.cmd == "disable":
        if args.module == "skill_finder":
            sys.exit("`skill_finder` é o núcleo mínimo e permanece sempre ativo.")
        mods = dict(state["modules"])
        mods[args.module] = False
        state = save_state("custom", mods)
        print_status(state)
        return 0
    if args.cmd == "is-enabled":
        return 0 if state["modules"].get(args.module, False) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
