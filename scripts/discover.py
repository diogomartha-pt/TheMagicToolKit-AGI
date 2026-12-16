#!/usr/bin/env python3
"""Smooth Operator Discovery — leitura integral do ambiente após STATUS: AUTHORIZED.

Corre automaticamente em `bash scripts/install.sh --apply --authorized` (ou isolado via
`python3 scripts/discover.py`). Lê o ambiente local em modo SÓ LEITURA e SEM REDE para
saber o que já existe, o que está ativo, que duplicados/bloat limpar e o que sugerir/entregar:
  1. Memória e instruções dos agentes (~/.claude, ~/.codex, ~/.gemini, ~/.agents, Workspaces/memory, digital-brain)
  2. Projetos e repositórios locais (stack, última atividade git, ativos vs parados)
  3. Sessões e histórico recente (contagem e projetos trabalhados, sem copiar conversas/PII)
  4. Skills instaladas por agente (ligadas ao toolkit vs cópias soltas vs bloat)
  5. Ferramentas/CLIs disponíveis na máquina

Segurança dura:
  - Ignora sempre .env*, *.pem, *.key, *secret*, *credential*, *token*, auth*, ssh, cookies.
  - Redige qualquer email, telefone ou chave antes de gravar.
  - Escreve APENAS em profile/INTEGRATION.md e profile/discovery.json (ignorados pelo git).
"""
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
HOME = pathlib.Path.home()

SKIP_DIRS = {
    ".git", "node_modules", ".next", "dist", "build", "__pycache__", ".venv", "venv",
    "Library", ".Trash", ".cache", ".npm", ".pnpm-store", ".cargo", ".rustup", "Pods",
    "DerivedData", "target", "vendor",
}
SENSITIVE_NAME_RE = re.compile(
    r"(^\.env(\.|$)|\.pem$|\.key$|\.p12$|\.pfx$|secret|credential|token|passwd|password|id_rsa|id_ed25519|auth\.json|\.npmrc|\.netrc)",
    re.I,
)
REDACT_RES = [
    (re.compile(r"\b(?:sk-[A-Za-z0-9_\-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_\-]{30,})\b"), "[REDACTED_KEY]"),
    (re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"), "[REDACTED_EMAIL]"),
    (re.compile(r"(?:\+351[\s\-]?)?9[1236]\d[\s\-]?\d{3}[\s\-]?\d{3}\b"), "[REDACTED_PHONE]"),
]

STACK_MARKERS = [
    ("package.json", "Node/JS"),
    ("tsconfig.json", "TypeScript"),
    ("wrangler.toml", "Cloudflare Workers"),
    ("wrangler.jsonc", "Cloudflare Workers"),
    ("supabase", "Supabase"),
    ("pyproject.toml", "Python"),
    ("requirements.txt", "Python"),
    ("shopify.app.toml", "Shopify"),
    ("Cargo.toml", "Rust"),
    ("go.mod", "Go"),
    ("pubspec.yaml", "Flutter/Dart"),
    ("next.config.js", "Next.js"),
    ("next.config.mjs", "Next.js"),
    ("next.config.ts", "Next.js"),
]

CLIS = [
    "git", "gh", "python3", "node", "npm", "pnpm", "bun",
    "claude", "codex", "gemini", "deskdive", "wrangler", "supabase", "vercel", "netlify",
    "docker", "ollama", "ffmpeg",
]


def redact(text: str) -> str:
    for rx, rep in REDACT_RES:
        text = rx.sub(rep, text)
    return text


def safe_summary_lines(path: pathlib.Path, max_lines: int = 5) -> list:
    if not path.is_file() or SENSITIVE_NAME_RE.search(path.name):
        return []
    try:
        raw = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return []
    out = []
    for ln in raw.splitlines():
        s = ln.strip()
        if not s or s.startswith(("```", "---", "<!--")):
            continue
        if any(k in s.lower() for k in ("api_key", "apikey", "password", "secret", "bearer ", "token=")):
            continue
        s = redact(s)
        if s.startswith("#") or s.startswith("-") or len(s) > 20:
            out.append(s[:140])
        if len(out) >= max_lines:
            break
    return out


def discover_clis() -> list:
    found = [c for c in CLIS if shutil.which(c)]
    if "deskdive" not in found and (HOME / ".local/bin/deskdive").exists():
        found.append("deskdive")
    return found


def discover_deskdive() -> dict:
    bin_path = shutil.which("deskdive") or (
        str(HOME / ".local/bin/deskdive") if (HOME / ".local/bin/deskdive").exists() else ""
    )
    mcp_hosts = []
    for label, p in (
        ("codex", HOME / ".codex/config.toml"),
        ("cursor", HOME / ".cursor/mcp.json"),
        ("claude-desktop", HOME / "Library/Application Support/Claude/claude_desktop_config.json"),
    ):
        if p.is_file():
            try:
                if "deskdive" in p.read_text(encoding="utf-8", errors="ignore"):
                    mcp_hosts.append(label)
            except OSError:
                pass
    return {
        "installed": bool(bin_path),
        "binary": bin_path,
        "env_configured": (HOME / ".config/deskdive/env").is_file(),
        "mcp_wired_in": mcp_hosts,
    }


def discover_toolkit_skills() -> list:
    found = []
    for base in (ROOT, ROOT / "skills"):
        if not base.is_dir():
            continue
        for d in sorted(base.iterdir()):
            if d.is_dir() and not d.name.startswith(("_", ".")) and (d / "SKILL.md").exists():
                if d.name not in found:
                    found.append(d.name)
    return found


def discover_agent_skills(toolkit_skills: list) -> dict:
    toolkit_set = set(toolkit_skills)
    pointer_name = "my-toolkit"
    sm = ROOT / "SKILL.md"
    if sm.exists():
        for ln in sm.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.startswith("name:"):
                pointer_name = ln.split(":", 1)[1].strip() or pointer_name
                break

    dirs = {
        "claude": HOME / ".claude/skills",
        "codex": HOME / ".codex/skills",
        "gemini": HOME / ".gemini/config/skills",
        "agents": HOME / ".agents/skills",
    }
    report = {}
    for label, d in dirs.items():
        if not d.is_dir():
            report[label] = {"exists": False}
            continue
        entries = list(d.iterdir())
        linked_to_root = 0
        unlinked_Shadows = []
        broken = 0
        other_count = 0
        pointer_ok = False
        for e in entries:
            if e.name.startswith("."):
                continue
            if e.is_symlink():
                try:
                    target = e.resolve()
                    if not target.exists():
                        broken += 1
                        continue
                except OSError:
                    broken += 1
                    continue
                raw_target = os.readlink(e)
                if str(ROOT) in raw_target or str(ROOT.resolve()) in str(target):
                    linked_to_root += 1
                    if e.name == pointer_name:
                        pointer_ok = True
                else:
                    other_count += 1
            elif e.is_dir():
                if e.name in toolkit_set or e.name == pointer_name:
                    unlinked_Shadows.append(e.name)
                else:
                    other_count += 1
        report[label] = {
            "exists": True,
            "path": f"~/.{label}/skills" if label != "gemini" else "~/.gemini/config/skills",
            "total": len([e for e in entries if not e.name.startswith(".")]),
            "pointer_linked": pointer_ok,
            "toolkit_links": linked_to_root,
            "shadow_copies": sorted(unlinked_Shadows),
            "other_skills": other_count,
            "broken_symlinks": broken,
        }
    return report


def discover_memories() -> list:
    candidates = [
        HOME / ".claude/CLAUDE.md",
        HOME / ".codex/AGENTS.md",
        HOME / ".gemini/GEMINI.md",
        HOME / "Workspaces/AGENTS.md",
        HOME / "Workspaces/CLAUDE.md",
    ]
    for folder in (
        HOME / "Workspaces/memory",
        HOME / "digital-brain",
        HOME / ".claude/projects",
    ):
        if folder.is_dir():
            count = 0
            for root_dir, dirnames, filenames in os.walk(folder):
                dirnames[:] = [dn for dn in dirnames if dn not in SKIP_DIRS]
                for fn in sorted(filenames):
                    if fn.endswith(".md") and not SENSITIVE_NAME_RE.search(fn):
                        p = pathlib.Path(root_dir) / fn
                        candidates.append(p)
                        count += 1
                        if count >= 25:
                            break
                if count >= 25:
                    break

    seen = set()
    items = []
    for p in candidates:
        try:
            rp = p.resolve()
        except OSError:
            continue
        if rp in seen or not p.is_file():
            continue
        seen.add(rp)
        try:
            rel = "~/" + str(p.relative_to(HOME))
        except ValueError:
            rel = str(p)
        snippets = safe_summary_lines(p, max_lines=3)
        mtime = datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d")
        items.append({"path": rel, "updated": mtime, "highlights": snippets})
    items.sort(key=lambda x: x["updated"], reverse=True)
    return items[:25]


def git_last_commit(repo_dir: pathlib.Path):
    try:
        r = subprocess.run(
            ["git", "-C", str(repo_dir), "log", "-1", "--format=%cs|%s"],
            capture_output=True, text=True, timeout=2,
        )
        if r.returncode == 0 and r.stdout.strip():
            parts = r.stdout.strip().split("|", 1)
            return parts[0], redact(parts[1][:90]) if len(parts) > 1 else ""
    except Exception:
        pass
    return "", ""


def detect_stack(proj_dir: pathlib.Path) -> list:
    tags = []
    for marker, label in STACK_MARKERS:
        if (proj_dir / marker).exists() and label not in tags:
            tags.append(label)
    return tags


def discover_projects() -> list:
    roots = [
        HOME / "Workspaces",
        HOME / "Projects",
        HOME / "Developer",
        HOME / "Code",
        HOME / "AI",
        HOME / "Documents/Projects",
        HOME / "Documents/Codex",
    ]
    candidates = []
    # Also check top-level git repos in HOME (excluding toolkit itself & hidden dirs)
    for d in sorted(HOME.iterdir()):
        if d.is_dir() and not d.name.startswith(".") and d.name not in SKIP_DIRS:
            if (d / ".git").exists() and d.resolve() != ROOT.resolve():
                candidates.append(d)

    for base in roots:
        if not base.is_dir():
            continue
        if (base / ".git").exists():
            candidates.append(base)
        for child in sorted(base.iterdir()):
            if child.is_dir() and not child.name.startswith(".") and child.name not in SKIP_DIRS:
                candidates.append(child)
                # Scan 2nd level (e.g., ~/Workspaces/Coding/<repo>, ~/Workspaces/pipelines/<repo>)
                if not (child / ".git").exists():
                    try:
                        for sub in sorted(child.iterdir()):
                            if sub.is_dir() and not sub.name.startswith(".") and sub.name not in SKIP_DIRS:
                                candidates.append(sub)
                    except OSError:
                        pass

    seen = set()
    projects = []
    today = datetime.date.today()
    for p in candidates:
        try:
            rp = p.resolve()
        except OSError:
            continue
        if rp in seen or rp == ROOT.resolve():
            continue
        seen.add(rp)
        stack = detect_stack(p)
        has_git = (p / ".git").exists()
        has_docs = any((p / f).exists() for f in ("README.md", "AGENTS.md", "CLAUDE.md"))
        if not (has_git or stack or has_docs):
            continue
        last_date, last_subj = git_last_commit(p) if has_git else ("", "")
        if not last_date:
            last_date = datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d")
        try:
            days = abs((today - datetime.date.fromisoformat(last_date)).days)
        except ValueError:
            days = 999
        state = "ativo" if days <= 45 else ("recente" if days <= 120 else "parado")
        try:
            rel = "~/" + str(p.relative_to(HOME))
        except ValueError:
            rel = str(p)
        readme_line = ""
        for doc in ("README.md", "AGENTS.md", "CLAUDE.md"):
            lines = safe_summary_lines(p / doc, max_lines=2)
            if lines:
                readme_line = lines[0].lstrip("# ").strip()
                break
        projects.append({
            "name": p.name,
            "path": rel,
            "stack": stack,
            "last_activity": last_date,
            "state": state,
            "summary": readme_line or last_subj,
        })
    projects.sort(key=lambda x: x["last_activity"], reverse=True)
    return projects[:25]


def discover_sessions() -> dict:
    stats = {}
    claude_proj = HOME / ".claude/projects"
    if claude_proj.is_dir():
        dirs = [d for d in claude_proj.iterdir() if d.is_dir() and not d.name.startswith(".")]
        recent_names = [
            redact(d.name.replace("-Users-" + HOME.name + "-", "").strip("-"))
            for d in sorted(dirs, key=lambda x: x.stat().st_mtime, reverse=True)[:8]
        ]
        stats["claude_project_contexts"] = {"count": len(dirs), "recent": recent_names}

    codex_sess = HOME / ".codex/sessions"
    if codex_sess.is_dir():
        files = list(codex_sess.rglob("*.jsonl"))
        stats["codex_sessions_count"] = len(files)

    agy_brain = HOME / ".gemini/antigravity/brain"
    if agy_brain.is_dir():
        convs = [d for d in agy_brain.iterdir() if d.is_dir() and not d.name.startswith(".")]
        stats["antigravity_conversations_count"] = len(convs)
    return stats


def build_suggestions(projects, agent_skills, memories, clis, toolkit_skills, deskdive) -> list:
    sug = []
    # 0. DeskDive native desktop runtime & MCP
    if not deskdive["installed"]:
        sug.append(
            "**DeskDive nativo disponível (computer-use Rust <6ms + stdio MCP):** ainda não instalado nesta máquina → "
            "para ativar controlo desktop com gate local `Confirm` e qualquer modelo (Gemini Live, DeepSeek, Ollama), "
            "corre `bash scripts/deskdive.sh install --authorized && bash scripts/deskdive.sh mcp --apply --authorized`."
        )
    elif not deskdive["mcp_wired_in"]:
        sug.append(
            "**DeskDive instalado mas sem MCP ligado aos agentes:** corre `bash scripts/deskdive.sh mcp --apply --authorized` "
            "para expor as tools stdio MCP no Codex/Claude/Cursor sem tocar nos teus providers atuais."
        )
    # 1. Bloat / shadow copies in agent skill dirs
    for agent, info in agent_skills.items():
        if not info.get("exists"):
            continue
        if info.get("shadow_copies"):
            sug.append(
                f"**Conflito de cópia local em `{info['path']}`:** {', '.join(info['shadow_copies'])} "
                "são pastas físicas em vez de symlinks para a fonte única → arquivar em `~/.toolkit-archive/` e religar."
            )
        if info.get("other_skills", 0) > 50:
            sug.append(
                f"**Higiene de contexto em `{info['path']}`:** detetadas {info['other_skills']} skills extra fora do toolkit "
                "(risco de bloat/lentidão no routing) → manter apenas Tier-1 ativo e mover packs raros para arquivo sob demanda."
            )
        if info.get("broken_symlinks", 0) > 0:
            sug.append(
                f"**Symlinks partidos em `{info['path']}`:** {info['broken_symlinks']} link(s) quebrado(s) → limpar links órfãos."
            )

    # 1b. Legacy "Always-on skill discovery" anti-pattern in global/workspace CLAUDE.md or AGENTS.md
    for m in memories:
        joined = " ".join(m.get("highlights", [])).lower()
        if "always-on skill discovery" in joined or "find-skills" in joined:
            sug.append(
                f"**Regra antiga detetada em `{m['path']}` (`Always-on skill discovery`):** "
                f"dispara pesquisa pesada em cada mensagem → substituir por apontador leve para `{ROOT}/AGENTS.md`."
            )

    # 2. Active projects without AGENTS.md / CLAUDE.md pointer
    active_projs = [p for p in projects if p["state"] == "ativo"][:6]
    unlinked_projs = []
    for p in active_projs:
        full = HOME / p["path"][2:] if p["path"].startswith("~/") else pathlib.Path(p["path"])
        if full.is_dir() and not ((full / "AGENTS.md").exists() or (full / "CLAUDE.md").exists()):
            unlinked_projs.append(p["path"])
    if unlinked_projs:
        sug.append(
            "**Projetos ativos sem apontador `AGENTS.md`/`CLAUDE.md`:** "
            + ", ".join(f"`{x}`" for x in unlinked_projs[:4])
            + f" → apontar para `{ROOT}/AGENTS.md` garante que qualquer IA aberta nesse projeto usa o toolkit automaticamente."
        )

    # 3. If library is empty (AGI fresh install), suggest core skills from detected stacks/projects
    if not toolkit_skills:
        all_stacks = sorted({s for p in projects for s in p["stack"]})
        sug.append(
            "**Biblioteca inicial recomendada pelo teu rasto real:** criar 5–8 skills nucleares cobrindo "
            + (", ".join(all_stacks) if all_stacks else "os teus projetos principais")
            + " a partir do modelo `_modelo-skill/` ou propostas pela IA."
        )
    else:
        sug.append(
            f"**Biblioteca pronta ({len(toolkit_skills)} skills):** usar `python3 scripts/export.py --bootstrap` "
            "para ativar este mesmo setup em IAs externas (ChatGPT, Hermes remoto, Claude web)."
        )

    if "gh" in clis:
        try:
            r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True, timeout=2)
            if r.returncode != 0:
                sug.append(
                    "**GitHub CLI (`gh`) instalado mas sem sessão ativa:** correr `gh auth login` se quiseres que agentes gerem PRs/issues diretamente."
                )
        except Exception:
            pass

    return sug


def render_markdown(data: dict) -> str:
    ts = data["generated_utc"]
    clis = data["clis"]
    projects = data["projects"]
    memories = data["memories"]
    skills_map = data["agent_skills"]
    sessions = data["sessions"]
    toolkit_skills = data["toolkit_skills"]
    suggestions = data["suggestions"]

    active_p = [p for p in projects if p["state"] == "ativo"]
    stacks = sorted({s for p in projects for s in p["stack"]})

    deskdive = data["deskdive"]
    dd_label = (
        f"instalado (`{deskdive['binary']}` | MCP: {', '.join(deskdive['mcp_wired_in']) or 'por ligar'})"
        if deskdive["installed"]
        else "suporte nativo pronto (`scripts/deskdive.sh`, binário opcional por instalar)"
    )

    lines = [
        "# Relatório de Integração Smooth Operator (`STATUS: AUTHORIZED`)",
        "",
        f"- Gerado automaticamente (só leitura, local, fora do git): `{ts}`",
        f"- Biblioteca neste toolkit: **{len(toolkit_skills)} skill(s)**",
        f"- Projetos detetados: **{len(projects)}** ({len(active_p)} ativos nos últimos 45 dias)",
        f"- Stack detetada nos projetos: {', '.join(stacks) if stacks else '(não detetada)'}",
        f"- Ferramentas/CLIs disponíveis: {', '.join(f'`{c}`' for c in clis) if clis else '(nenhuma)'}",
        f"- DeskDive (computer-use Rust + MCP): {dd_label}",
        "",
        "## Mapa do Sistema Detetado",
        "",
        "```mermaid",
        "flowchart LR",
        f"  MEM[\"Memória & Regras ({len(memories)} ficheiros)\"] --> TK[\"TheMagicToolKit (STATUS: AUTHORIZED)\"]",
        f"  PROJ[\"Projetos Locais ({len(active_p)} ativos / {len(projects)} total)\"] --> TK",
        "  TK --> RT[\"Router (1 skill por tarefa)\"]",
    ]
    for agent, info in skills_map.items():
        if info.get("exists"):
            st = "ligado" if info.get("pointer_linked") else "por ligar"
            lines.append(f"  RT --> AG_{agent.upper()}[\"{info['path']} ({st}, {info['total']} itens)\"]")
    lines += [
        "```",
        "",
        "## 1. Agentes, Sessões e Estado das Skills",
        "",
    ]
    for agent, info in skills_map.items():
        if not info.get("exists"):
            continue
        ptr = "OK (apontador ligado)" if info["pointer_linked"] else "FALTA apontador"
        extra = f", cópias sombra: {info['shadow_copies']}" if info["shadow_copies"] else ""
        lines.append(
            f"- **`{info['path']}`**: {ptr} | links toolkit: {info['toolkit_links']} | "
            f"outras skills: {info['other_skills']} | symlinks partidos: {info['broken_symlinks']}{extra}"
        )
    if sessions:
        if "claude_project_contexts" in sessions:
            cp = sessions["claude_project_contexts"]
            lines.append(f"- **Contextos Claude detetados ({cp['count']}):** {', '.join(f'`{n}`' for n in cp['recent'])}")
        if "codex_sessions_count" in sessions:
            lines.append(f"- **Sessões Codex locais:** {sessions['codex_sessions_count']}")
        if "antigravity_conversations_count" in sessions:
            lines.append(f"- **Conversas Antigravity locais:** {sessions['antigravity_conversations_count']}")

    lines += ["", "## 2. Projetos e Repositórios Detetados (mais recentes primeiro)", ""]
    if not projects:
        lines.append("- (nenhum repositório/projeto detetado nas pastas padrão)")
    else:
        for p in projects[:12]:
            st_tag = ", ".join(p["stack"]) if p["stack"] else "docs/geral"
            desc = f" — {p['summary']}" if p["summary"] else ""
            lines.append(f"- **`{p['path']}`** [{p['state']}, {p['last_activity']}] ({st_tag}){desc}")

    lines += ["", "## 3. Memória e Regras Existentes Lidas (síntese sem segredos)", ""]
    if not memories:
        lines.append("- (nenhum ficheiro de memória/regras anterior detetado)")
    else:
        for m in memories[:12]:
            hl = (" — " + " | ".join(m["highlights"][:2])) if m["highlights"] else ""
            lines.append(f"- **`{m['path']}`** ({m['updated']}){hl}")

    lines += ["", "## 4. O Que Fazer e Sugerir Agora (Smooth Operator)", ""]
    for i, s in enumerate(suggestions, 1):
        lines.append(f"{i}. {s}")

    lines += [
        "",
        "## 5. Pré-preenchimento Automático para o Quiz",
        "",
        f"- **Stack & ferramentas reais:** {', '.join(stacks + clis[:8])}",
        f"- **Projetos vivos principais:** {', '.join(p['name'] for p in active_p[:6]) or '(a confirmar)'}",
        "- **Perguntas que ainda precisam de decisão humana:** foco nº 1 a 90 dias, estrangulamento atual, gates específicos desta IA e **se queres ativar o quiz/relatório semanal**.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    toolkit_skills = discover_toolkit_skills()
    clis = discover_clis()
    deskdive = discover_deskdive()
    agent_skills = discover_agent_skills(toolkit_skills)
    memories = discover_memories()
    projects = discover_projects()
    sessions = discover_sessions()
    suggestions = build_suggestions(projects, agent_skills, memories, clis, toolkit_skills, deskdive)

    data = {
        "generated_utc": ts,
        "toolkit_root": str(ROOT),
        "toolkit_skills": toolkit_skills,
        "clis": clis,
        "deskdive": deskdive,
        "agent_skills": agent_skills,
        "sessions": sessions,
        "projects": projects,
        "memories": memories,
        "suggestions": suggestions,
    }

    (PROFILE_DIR / "discovery.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    md_out = PROFILE_DIR / "INTEGRATION.md"
    md_out.write_text(render_markdown(data), encoding="utf-8")

    active_count = sum(1 for p in projects if p["state"] == "ativo")
    print(
        f"Smooth Operator Discovery concluído: {len(projects)} projetos ({active_count} ativos), "
        f"{len(memories)} ficheiros de memória/regras, {len(suggestions)} sugestões -> {md_out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
