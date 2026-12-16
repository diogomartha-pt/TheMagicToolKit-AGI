#!/usr/bin/env python3
"""Organizador Nativo Smooth Operator — Zero Delete (`scripts/organize.py`).

REGRA INVIOLÁVEL: Este script NUNCA apaga nada (zero `remove`, `unlink` ou `rmtree`).
Serve dois objetivos complementares:
  1. `mapa` (defeito, 100% só leitura): inventaria as pastas, projetos, memórias, backups
     e skills da máquina e gera `profile/MAPA-FICHEIROS.md` explicando de forma clara:
     **o que é o quê · o que faz o quê · para que serve o quê · estado atual**.
  2. `--limpar-skills-antigas`: arquiva de forma 100% reversível (move para
     `~/.toolkit-archive/skills-<timestamp>/` + gera `MANIFEST.md` e `restore.sh`) as
     skills/wrappers antigos fora do toolkit para eliminar conflitos e bloat.
     Por defeito é DRY-RUN; só move com `--apply --authorized`.

Uso:
  python3 scripts/organize.py                                            # gera profile/MAPA-FICHEIROS.md (só leitura)
  python3 scripts/organize.py --limpar-skills-antigas                    # dry-run das skills antigas por agente
  python3 scripts/organize.py --limpar-skills-antigas --apply --authorized [--agent codex|claude|gemini|agents|all]
"""
import argparse
import datetime
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
HOME = pathlib.Path.home()

SYSTEM_MAC_DIRS = {
    "Applications", "Library", "Movies", "Music", "Pictures", "Public", "System",
}
SKIP_DIRS = {
    ".git", "node_modules", ".next", "dist", "build", "__pycache__", ".venv", "venv",
    "Library", ".Trash", ".cache", "target", "vendor",
}
SENSITIVE_RE = re.compile(
    r"(^\.env(\.|$)|\.pem$|\.key$|secret|credential|token|passwd|password|id_rsa|id_ed25519)",
    re.I,
)
REDACT_RES = [
    (re.compile(r"\b(?:sk-[A-Za-z0-9_\-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_\-]{30,})\b"), "[REDACTED_KEY]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"(?:\+351[\s\-]?)?9[1236]\d[\s\-]?\d{3}[\s\-]?\d{3}\b"), "[REDACTED_PHONE]"),
    (re.compile(r"\b\d{9,14}\b"), "[REDACTED_ID]"),
]

STACK_MARKERS = [
    ("Cargo.toml", "Rust"),
    ("wrangler.toml", "Cloudflare Workers"),
    ("wrangler.jsonc", "Cloudflare Workers"),
    ("next.config.js", "Next.js"),
    ("next.config.mjs", "Next.js"),
    ("next.config.ts", "Next.js"),
    ("supabase", "Supabase"),
    ("tsconfig.json", "TypeScript"),
    ("package.json", "Node/JS"),
    ("pyproject.toml", "Python"),
    ("requirements.txt", "Python"),
    ("shopify.app.toml", "Shopify"),
    ("pubspec.yaml", "Flutter/Dart"),
]


def redact(text: str) -> str:
    for rx, rep in REDACT_RES:
        text = rx.sub(rep, text)
    return text


def toolkit_pointer_and_skills():
    pointer = "my-toolkit"
    sm = ROOT / "SKILL.md"
    if sm.exists():
        for ln in sm.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.startswith("name:"):
                pointer = ln.split(":", 1)[1].strip() or pointer
                break
    skills = set()
    for base in (ROOT, ROOT / "skills"):
        if base.is_dir():
            for d in base.iterdir():
                if d.is_dir() and not d.name.startswith(("_", ".")) and (d / "SKILL.md").exists():
                    skills.add(d.name)
    return pointer, skills


def first_doc_summary(folder: pathlib.Path) -> str:
    for fn in ("README.md", "SKILL.md", "AGENTS.md", "CLAUDE.md"):
        p = folder / fn
        if p.is_file() and not SENSITIVE_RE.search(p.name):
            try:
                for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
                    s = ln.strip()
                    if not s or s.startswith(("---", "```", "<!--", "<p", "<img", "<div", "![")):
                        continue
                    s = redact(s.lstrip("#>-* ").strip())
                    if len(s) >= 8:
                        return s[:110]
            except OSError:
                pass
    if (folder / ".git").exists():
        try:
            r = subprocess.run(
                ["git", "-C", str(folder), "log", "-1", "--format=%s"],
                capture_output=True, text=True, timeout=2,
            )
            if r.returncode == 0 and r.stdout.strip():
                return redact(r.stdout.strip()[:110])
        except Exception:
            pass
    return ""


def detect_stack(folder: pathlib.Path) -> list:
    out = []
    for marker, label in STACK_MARKERS:
        if (folder / marker).exists() and label not in out:
            out.append(label)
    return out


def folder_stats(folder: pathlib.Path):
    try:
        items = [x for x in folder.iterdir() if x.name != ".DS_Store"]
        mtime = datetime.datetime.fromtimestamp(folder.stat().st_mtime).strftime("%Y-%m-%d")
        return len(items), mtime
    except OSError:
        return 0, "?"


def classify_purpose(rel_path: str, stack: list, has_git: bool, summary: str) -> tuple:
    rl = rel_path.lower()
    if "themagictoolkit-agi" in rl:
        return ("Toolkit público (open-source)", "Motor limpo e despersonificado para partilhar com outras pessoas", "Ativo — fonte pública")
    if "themagictoolkit" in rl:
        return ("Toolkit pessoal (SSOT)", "Fonte única de verdade das tuas skills, regras, router, quiz e integrações", "Ativo — fonte mestre")
    if "digital-brain" in rl or "/memory" in rl:
        return ("Memória & Cérebro Digital", "Notas estruturadas de identidade, agentes, orquestração e histórico de projetos", "Ativo — memória local")
    if "comms-bridge" in rl or "whatsapp" in rl or "wa_analise" in rl:
        return ("Ponte & Análise de Comunicações", "Pipeline/MCP local de mensagens, triagem de leads e filas de contacto", "Operacional local (dados sensíveis — manter privado)")
    if "pipelines" in rl:
        return ("Pipelines & Experiências", "Fluxos de execução delegada, checkpoints e testes de negócio/e-commerce", "Operacional / arquivo de execuções")
    if "/default" in rl:
        return ("Workspace inicial legado", "Estrutura anterior (anythingllm, research, tools, pipelines) parcialmente duplicada com Workspaces/", "Legado — rever antes de consolidar (não apagado)")
    if "toolkits-v3" in rl or ".toolkit-archive" in rl:
        return ("Arquivo / Rascunho de compilação", "Versão intermédia ou backup reversível de skills antigas substituídas pelo SSOT", "Arquivo reversível (seguro manter ou arquivar)")
    if "codex/" in rl or "chatgpt" in rl or "cline" in rl or "antigravity" in rl:
        return ("Histórico de Sessões IA", "Pastas de trabalho e outputs exportados de sessões com agentes", "Histórico / referência")
    if "downloads" in rl or "desktop" in rl:
        return ("Área de Trabalho / Transferências", "Ficheiros temporários, PDFs operacionais, capturas e projetos soltos à espera de arrumação", "Triagem manual sugerida (nada tocado)")
    if has_git or stack:
        st = ", ".join(stack) if stack else "Repositório Git"
        return (f"Projeto de Código ({st})", summary or "Aplicação/repositório local de desenvolvimento", "Projeto técnico")
    return ("Pasta Operacional / Documentos", summary or "Documentos, entregas ou recursos de trabalho", "Organização local")


def scan_agent_skill_dirs():
    pointer, tk_skills = toolkit_pointer_and_skills()
    keep_names = tk_skills | {pointer, "themagictoolkit-agi"}
    agent_dirs = {
        "claude": HOME / ".claude/skills",
        "codex": HOME / ".codex/skills",
        "gemini": HOME / ".gemini/config/skills",
        "agents": HOME / ".agents/skills",
    }
    res = {}
    for agent, d in agent_dirs.items():
        if not d.is_dir():
            continue
        active_tk = []
        legacy_items = []
        for entry in sorted(d.iterdir(), key=lambda x: x.name):
            if entry.name.startswith("."):
                continue
            is_tk_link = False
            if entry.is_symlink():
                raw_t = os.readlink(entry)
                if "TheMagicToolKit" in raw_t or str(ROOT) in raw_t:
                    is_tk_link = True
            if is_tk_link and entry.name in keep_names:
                active_tk.append(entry.name)
            else:
                legacy_items.append(entry)
        res[agent] = {
            "dir": d,
            "display": f"~/.{agent}/skills" if agent != "gemini" else "~/.gemini/config/skills",
            "active_toolkit": active_tk,
            "legacy": legacy_items,
        }
    return res


def generate_map() -> pathlib.Path:
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Gather key folders to explain clearly
    targets = []
    for d in sorted(HOME.iterdir(), key=lambda x: x.name.lower()):
        if d.name.startswith(".") or d.name in SYSTEM_MAC_DIRS:
            continue
        if d.is_dir():
            targets.append(d)
        elif d.suffix.lower() in (".zip", ".tar", ".gz") and d.stat().st_size > 10 * 1024 * 1024:
            targets.append(d)

    for sub_base in (HOME / "Workspaces", HOME / "Workspaces/Coding", HOME / "Workspaces/pipelines", HOME / "Documents"):
        if sub_base.is_dir():
            for child in sorted(sub_base.iterdir(), key=lambda x: x.name.lower()):
                if child.is_dir() and not child.name.startswith(".") and child.name not in SKIP_DIRS and child.name != "OneDrive":
                    # Avoid listing 35 dated Codex folders individually; group them via Documents/Codex
                    if sub_base.name == "Documents" and child.name == "Codex":
                        targets.append(child)
                        continue
                    targets.append(child)

    seen = set()
    rows = []
    for t in targets:
        try:
            rp = t.resolve()
        except OSError:
            continue
        if rp in seen:
            continue
        seen.add(rp)
        rel = "~/" + str(t.relative_to(HOME))
        if t.is_file():
            mb = t.stat().st_size / (1024 * 1024)
            mtime = datetime.datetime.fromtimestamp(t.stat().st_mtime).strftime("%Y-%m-%d")
            rows.append({
                "path": rel,
                "what": f"Arquivo comprimido ({mb:.0f} MB, {mtime})",
                "does": "Snapshot/backup comprimido guardado na raiz do utilizador",
                "serves": "Backup estático — verificar se já está redundante com Git/pastas atuais (não apagado)",
            })
            continue
        count, mtime = folder_stats(t)
        stack = detect_stack(t)
        has_git = (t / ".git").exists()
        summary = first_doc_summary(t)
        what_kind, what_does, what_serves = classify_purpose(rel, stack, has_git, summary)
        rows.append({
            "path": rel,
            "what": f"{what_kind} ({count} itens, últ. mod. {mtime})",
            "does": summary or what_does,
            "serves": what_serves,
        })

    skill_audit = scan_agent_skill_dirs()

    lines = [
        "# Mapa de Organização de Ficheiros e Skills (Zero Delete)",
        "",
        f"- Gerado em modo **100% só leitura** (nada foi apagado nem movido): `{ts}`",
        "- Objetivo: perceberes exatamente **o que é o quê**, **o que faz o quê** e **para que serve o quê**.",
        "",
        "## Visão Geral da Tua Máquina",
        "",
        "```mermaid",
        "flowchart TD",
        "  SSOT[\"Toolkits SSOT (~/TheMagicToolKit + AGI)\"] --> AG[\"Skills dos Agentes (.claude / .codex / .gemini / .agents)\"]",
        "  MEM[\"Memória & Contexto (~/Workspaces/memory + ~/digital-brain)\"] --> SSOT",
        "  WS[\"~/Workspaces (Coding + pipelines + comms-bridge + áreas de negócio)\"] --> PROJ[\"Projetos & Operações Ativas\"]",
        "  DOCS[\"~/Documents + ~/Desktop + ~/Downloads\"] --> OP[\"Documentos Operacionais & Sessões\"]",
        "  LEG[\"Skills Antigas / Rascunhos (.toolkit-archive + packs extra)\"] -. \"arquivável sem apagar\" .-> ARCH[\"~/.toolkit-archive/\"]",
        "```",
        "",
        "## 1. Pastas, Projetos e Ficheiros Principais",
        "",
        "| Caminho | O que é | O que faz | Para que serve / Estado |",
        "|---|---|---|---|",
    ]
    for r in rows:
        p_clean = redact(r["path"]).replace("|", "/")
        w_clean = redact(r["what"]).replace("|", "/")
        d_clean = redact(r["does"]).replace("|", "/")
        s_clean = redact(r["serves"]).replace("|", "/")
        lines.append(f"| `{p_clean}` | {w_clean} | {d_clean} | {s_clean} |")

    lines += [
        "",
        "## 2. Estado das Skills nos Agentes (Novas vs Antigas)",
        "",
    ]
    for agent, info in skill_audit.items():
        leg_names = [e.name for e in info["legacy"]]
        preview = ", ".join(f"`{n}`" for n in leg_names[:10])
        if len(leg_names) > 10:
            preview += f" (+{len(leg_names) - 10} outras)"
        lines.append(
            f"- **`{info['display']}`**: **{len(info['active_toolkit'])}** ligadas ao toolkit atual | "
            f"**{len(leg_names)}** antigas/externas fora do toolkit"
            + (f" → {preview}" if leg_names else " → 100% limpo!")
        )

    lines += [
        "",
        "## 3. Como Limpar Skills Antigas Sem Apagar Nada (100% Reversível)",
        "",
        "- Ver dry-run do que seria arquivado: `python3 scripts/organize.py --limpar-skills-antigas`",
        "- Arquivar wrappers antigos de um agente específico (ex.: Codex) em `~/.toolkit-archive/` com script `restore.sh`:",
        "  `python3 scripts/organize.py --limpar-skills-antigas --agent codex --apply --authorized`",
        "- Arquivar de todos os agentes: `python3 scripts/organize.py --limpar-skills-antigas --agent all --apply --authorized`",
        "",
    ]

    out = PROFILE_DIR / "MAPA-FICHEIROS.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Mapa de organização gerado (0 ficheiros apagados/movidos): {out} ({len(rows)} entradas mapeadas)")
    return out


def archive_legacy_skills(target_agent: str, apply: bool, authorized: bool) -> int:
    skill_audit = scan_agent_skill_dirs()
    selected = (
        list(skill_audit.keys()) if target_agent == "all"
        else ([target_agent] if target_agent in skill_audit else [])
    )
    if not selected:
        sys.exit(f"Agente inválido: {target_agent}. Usa: codex | claude | gemini | agents | all")

    to_move = []
    for ag in selected:
        for entry in skill_audit[ag]["legacy"]:
            to_move.append((ag, entry))

    print(f"== Limpeza Reversível de Skills Antigas (alvo: {target_agent}, zero delete) ==")
    if not to_move:
        print("  OK   Nenhuma skill antiga/externa encontrada fora do toolkit no alvo escolhido.")
        return 0

    for ag in selected:
        items = [e.name for a, e in to_move if a == ag]
        if items:
            sample = ", ".join(items[:8]) + (f" ... (+{len(items) - 8})" if len(items) > 8 else "")
            print(f"  - {skill_audit[ag]['display']}: {len(items)} item(ns) -> {sample}")

    if not apply:
        print("\nModo DRY-RUN: nada foi movido nem apagado.")
        print("Para arquivar em ~/.toolkit-archive/ (com restore.sh automático), corre:")
        print(f"  python3 scripts/organize.py --limpar-skills-antigas --agent {target_agent} --apply --authorized")
        return 0

    if not authorized:
        if sys.stdin.isatty():
            ans = input("Escreve 'authorized' para mover estas skills antigas para ~/.toolkit-archive/: ").strip().lower()
            authorized = ans in ("authorized", "autorizado")
        if not authorized:
            print("STATUS: UNAUTHORIZED — operação cancelada; nada foi movido.")
            return 1

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest_root = HOME / ".toolkit-archive" / f"skills-{stamp}"
    dest_root.mkdir(parents=True, exist_ok=True)

    manifest = [f"# Arquivo Reversível de Skills Antigas ({stamp})\n", "Nada foi apagado. Para restaurar tudo: `sh restore.sh`.\n"]
    restore_cmds = ["#!/bin/sh", "set -eu"]

    for ag, entry in to_move:
        ag_dest = dest_root / ag
        ag_dest.mkdir(parents=True, exist_ok=True)
        target_path = ag_dest / entry.name
        orig_str = str(entry)
        shutil.move(orig_str, str(target_path))
        manifest.append(f"- `{orig_str}` -> `{target_path}`")
        restore_cmds.append(f"mv {shlex.quote(str(target_path))} {shlex.quote(orig_str)}")

    (dest_root / "MANIFEST.md").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    restore_sh = dest_root / "restore.sh"
    restore_sh.write_text("\n".join(restore_cmds) + "\necho 'Restaurado com sucesso.'\n", encoding="utf-8")
    restore_sh.chmod(0o755)

    print(f"\nSTATUS: AUTHORIZED | {len(to_move)} skill(s) antiga(s) arquivadas em: {dest_root}")
    print(f"Rollback instantâneo disponível em: sh {restore_sh}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Organizador Smooth Operator (Zero Delete).")
    ap.add_argument("--limpar-skills-antigas", action="store_true", help="Lista/arquiva skills antigas fora do toolkit")
    ap.add_argument("--agent", default="all", help="Agente alvo: codex | claude | gemini | agents | all")
    ap.add_argument("--apply", action="store_true", help="Executa a movimentação reversível para ~/.toolkit-archive/")
    ap.add_argument("--authorized", "--autorizado", action="store_true", help="Autorização explícita confirmada")
    args = ap.parse_args()

    if args.limpar_skills_antigas:
        return archive_legacy_skills(args.agent, args.apply, args.authorized)
    generate_map()
    return 0


if __name__ == "__main__":
    sys.exit(main())
