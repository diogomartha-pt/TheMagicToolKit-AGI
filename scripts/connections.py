#!/usr/bin/env python3
"""Gestor Nativo de Conexões Smooth Operator — MCPs, APIs/CLIs e Apps (`scripts/connections.py`).

Inventaria em modo 100% SÓ LEITURA (e SEM NUNCA LER OU IMPRIMIR VALORES DE SEGREDOS) todos os:
  1. Servidores MCP configurados nos agentes (Claude Code, Claude Desktop, Codex, Cursor, Antigravity),
     classificando cada um em:
     - `READY` (pronto a usar: credenciais preenchidas ou sem necessidade de chave),
     - `PLACEHOLDER` / `EMPTY` (configurado com chave de exemplo/vazia — falha no arranque e gasta contexto),
     - `DEMO` (servidor de teste como `everything` que polui o contexto),
     - `DISABLED` (desativado na config);
  2. Plugins e CLIs/APIs instalados na máquina (`gh`, `wrangler`, `supabase`, `ollama`, `deskdive`, `tailscale`, etc.);
  3. Aplicações desktop instaladas (`/Applications` e `~/Applications`) relevantes para fluxos de trabalho.

Gera `profile/CONNECTIONS.md` e `profile/connections.json` (locais, ignorados pelo git).
Oferece ainda `--prune-placeholders` (DRY-RUN por defeito; com `--apply --authorized` faz backup
reversível em `~/.toolkit-archive/` e remove apenas MCPs com chaves `PLACEHOLDER`/`EMPTY`/`everything`
para acelerar os chats e poupar tokens de contexto — zero ficheiros apagados).

Uso:
  python3 scripts/connections.py                                         # inventário completo -> profile/CONNECTIONS.md
  python3 scripts/connections.py --prune-placeholders                    # dry-run dos MCPs mortos/placeholder
  python3 scripts/connections.py --prune-placeholders --apply --authorized
"""
import argparse
import datetime
import json
import pathlib
import re
import shlex
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
HOME = pathlib.Path.home()

PLACEHOLDER_TOKENS = (
    "your_", "placeholder", "changeme", "xxx", "<your", "todo", "replace", "example", "insert_",
)

WORKFLOW_APPS = {
    "Antigravity": "IDE & agente principal",
    "Antigravity IDE": "IDE & agente principal",
    "ChatGPT": "App desktop IA / Codex node_repl",
    "Claude": "App desktop Claude / MCP host",
    "Cursor": "Editor IA / MCP host",
    "Grok Bot": "Operador / computer-use local",
    "CuaDriver": "Driver local de computer-use",
    "WhatsApp": "Comunicação clientes & leads",
    "Slack": "Comunicação equipa",
    "Microsoft Outlook": "Email profissional & calendário",
    "Calendar for Google Calendar": "Agenda & marcações",
    "GCalendar": "Agenda Google Calendar",
    "Canva": "Design, criativos & apresentações",
    "Figma": "UI/UX & sistemas de design",
    "Brave Browser": "Browser principal / pesquisa & QA",
    "Google Chrome": "Browser / DevTools MCP",
    "Cloudflare WARP": "Rede segura & edge Cloudflare",
    "Tailscale": "Rede mesh privada entre máquinas (ex.: Mac <-> servidor/PC)",
    "TailRemote": "Controlo remoto sobre Tailscale",
    "Multipass": "VMs Linux isoladas / sandboxes",
    "Docker": "Containers & serviços locais",
    "Obsidian": "Segundo cérebro / notas Markdown",
    "Notion": "Docs & bases de dados",
    "OneDrive": "Cloud storage & sync Office",
    "Numbers Creator Studio": "Folhas de cálculo",
    "Pages Creator Studio": "Documentos",
}

API_CLIS = [
    ("gh", "GitHub CLI (substitui MCP github com 0 tokens de schema)", ["gh", "auth", "status"]),
    ("wrangler", "Cloudflare Workers / Pages / D1 / R2", None),
    ("supabase", "Supabase Postgres / Auth / RLS / Edge Functions", None),
    ("vercel", "Deploy frontend / Next.js", None),
    ("netlify", "Deploy web / jamstack", None),
    ("stripe", "Pagamentos & webhooks Stripe CLI", None),
    ("ollama", "Modelos LLM locais (custo zero / offline)", None),
    ("deskdive", "Computer-use Rust <6ms + stdio MCP nativo", None),
    ("tailscale", "Rede privada entre máquinas", None),
    ("ffmpeg", "Processamento nativo de vídeo/áudio e fframes", None),
    ("cargo", "Toolchain Rust (fframes, DeskDive, binários locais)", None),
    ("docker", "Containers isolados", None),
]


def classify_secret_value(val) -> str:
    """Devolve apenas o ESTADO booleano da variável, NUNCA o seu valor."""
    s = str(val or "").strip()
    if not s:
        return "EMPTY"
    sl = s.lower()
    if any(tok in sl for tok in PLACEHOLDER_TOKENS):
        return "PLACEHOLDER"
    return "SET"


def classify_mcp_entry(name: str, cmd: str, env_states: dict, enabled: bool = True) -> str:
    if not enabled:
        return "DISABLED"
    if name.lower() == "everything" or "server-everything" in cmd:
        return "DEMO_BLOAT"
    if any(st in ("EMPTY", "PLACEHOLDER") for st in env_states.values()):
        return "PLACEHOLDER"
    return "READY"


def scan_json_mcp_file(label: str, path: pathlib.Path) -> list:
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return []
    servers = data.get("mcpServers")
    if not isinstance(servers, dict):
        return []
    out = []
    for name, cfg in sorted(servers.items()):
        if not isinstance(cfg, dict):
            continue
        cmd = str(cfg.get("command", ""))
        args = " ".join(str(a) for a in (cfg.get("args") or [])[:2])
        env_dict = cfg.get("env") if isinstance(cfg.get("env"), dict) else {}
        env_states = {k: classify_secret_value(v) for k, v in env_dict.items()}
        status = classify_mcp_entry(name, f"{cmd} {args}", env_states, True)
        out.append({
            "host": label,
            "name": name,
            "command": cmd,
            "env_keys": list(env_states.keys()),
            "env_states": env_states,
            "status": status,
        })
    return out


def scan_codex_toml(path: pathlib.Path) -> list:
    if not path.is_file():
        return []
    txt = path.read_text(encoding="utf-8", errors="ignore")
    out = []
    for m in re.finditer(r"^\[mcp_servers\.([A-Za-z0-9_\-]+)\]\n(.*?)(?=^\[|\Z)", txt, re.M | re.S):
        name = m.group(1)
        body = m.group(2)
        cmd_m = re.search(r'^command\s*=\s*"([^"]*)"', body, re.M)
        url_m = re.search(r'^url\s*=\s*"([^"]*)"', body, re.M)
        en_m = re.search(r"^enabled\s*=\s*(true|false)", body, re.M)
        args_m = re.search(r"^args\s*=\s*\[([^\]]*)\]", body, re.M)
        enabled = (en_m.group(1) == "true") if en_m else True
        cmd = cmd_m.group(1) if cmd_m else (url_m.group(1) if url_m else "")
        args_str = args_m.group(1) if args_m else ""

        env_sec = re.search(rf"^\[mcp_servers\.{re.escape(name)}\.env\]\n(.*?)(?=^\[|\Z)", txt, re.M | re.S)
        env_states = {}
        if env_sec:
            for ek, ev in re.findall(r'^([A-Za-z0-9_]+)\s*=\s*"([^"]*)"', env_sec.group(1), re.M):
                env_states[ek] = classify_secret_value(ev)
        status = classify_mcp_entry(name, f"{cmd} {args_str}", env_states, enabled)
        out.append({
            "host": "codex (~/.codex/config.toml)",
            "name": name,
            "command": cmd,
            "env_keys": list(env_states.keys()),
            "env_states": env_states,
            "status": status,
        })
    return out


def scan_antigravity_plugins() -> list:
    pdir = HOME / ".gemini/config/plugins"
    if not pdir.is_dir():
        return []
    return sorted(p.name for p in pdir.iterdir() if p.is_dir() and not p.name.startswith("."))


def scan_clis() -> list:
    res = []
    for binary, role, auth_cmd in API_CLIS:
        path = shutil.which(binary)
        if not path and binary == "deskdive" and (HOME / ".local/bin/deskdive").exists():
            path = str(HOME / ".local/bin/deskdive")
        if not path and binary == "tailscale" and pathlib.Path("/Applications/Tailscale.app").exists():
            path = "/Applications/Tailscale.app"
        if not path:
            continue
        state = "INSTALADO"
        if auth_cmd:
            try:
                r = subprocess.run(auth_cmd, capture_output=True, text=True, timeout=2)
                state = "AUTENTICADO" if r.returncode == 0 else "FALTA_LOGIN"
            except Exception:
                pass
        res.append({"name": binary, "path": path, "role": role, "state": state})
    return res


def scan_apps() -> list:
    found = []
    seen = set()
    for base in (pathlib.Path("/Applications"), HOME / "Applications"):
        if not base.is_dir():
            continue
        for app in sorted(base.iterdir(), key=lambda x: x.name.lower()):
            if app.suffix == ".app" and app.stem not in seen:
                seen.add(app.stem)
                if app.stem in WORKFLOW_APPS:
                    found.append({"name": app.stem, "role": WORKFLOW_APPS[app.stem]})
    return found


def collect_all() -> dict:
    mcps = []
    mcps += scan_json_mcp_file("claude-code (~/.claude.json)", HOME / ".claude.json")
    mcps += scan_json_mcp_file("claude-desktop", HOME / "Library/Application Support/Claude/claude_desktop_config.json")
    mcps += scan_json_mcp_file("cursor (~/.cursor/mcp.json)", HOME / ".cursor/mcp.json")
    mcps += scan_json_mcp_file("antigravity (mcp_config.json)", HOME / ".gemini/antigravity/mcp_config.json")
    mcps += scan_codex_toml(HOME / ".codex/config.toml")

    return {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mcps": mcps,
        "antigravity_plugins": scan_antigravity_plugins(),
        "clis": scan_clis(),
        "apps": scan_apps(),
    }


def render_md(data: dict) -> str:
    mcps = data["mcps"]
    ready = [m for m in mcps if m["status"] == "READY"]
    dead = [m for m in mcps if m["status"] in ("PLACEHOLDER", "DEMO_BLOAT")]
    disabled = [m for m in mcps if m["status"] == "DISABLED"]

    lines = [
        "# Conexões Smooth Operator — MCPs, APIs/CLIs e Apps (`profile/CONNECTIONS.md`)",
        "",
        f"- Gerado em modo **100% só leitura e zero segredos expostos**: `{data['generated_utc']}`",
        f"- **MCPs prontos (`READY`):** {len(ready)} | **Com placeholder/demo a gastar contexto:** {len(dead)} | **Desativados:** {len(disabled)}",
        f"- **CLIs/APIs detetados:** {len(data['clis'])} | **Plugins Antigravity:** {len(data['antigravity_plugins'])} | **Apps de workflow:** {len(data['apps'])}",
        "",
        "## 1. Servidores MCP Ativos e Prontos (`READY`)",
        "",
    ]
    if not ready:
        lines.append("- (nenhum MCP pronto detetado)")
    else:
        for m in ready:
            ek = f" (vars: {', '.join(m['env_keys'])})" if m["env_keys"] else ""
            lines.append(f"- **`{m['name']}`** em `{m['host']}` — comando `{m['command']}`{ek}")

    lines += ["", "## 2. MCPs com Placeholder / Demo (Recomendado Arquivar para Poupar Contexto)", ""]
    if not dead:
        lines.append("- **100% limpo!** Nenhum MCP com chave placeholder ou servidor demo `everything` ativo.")
    else:
        for m in dead:
            bad_vars = [k for k, v in m["env_states"].items() if v in ("EMPTY", "PLACEHOLDER")]
            reason = "servidor demo de teste" if m["status"] == "DEMO_BLOAT" else f"chave por preencher ({', '.join(bad_vars)})"
            lines.append(f"- **`{m['name']}`** em `{m['host']}` → `{m['status']}` ({reason})")
        lines += [
            "",
            "> Para remover estes MCPs mortos com backup reversível em `~/.toolkit-archive/` (acelera arranque e poupa tokens):",
            "> `python3 scripts/connections.py --prune-placeholders --apply --authorized`",
        ]

    lines += ["", "## 3. Plugins Instalados (Antigravity / Gemini)", ""]
    if data["antigravity_plugins"]:
        lines.append("- " + ", ".join(f"`{p}`" for p in data["antigravity_plugins"]))
    else:
        lines.append("- (nenhum plugin detetado)")

    lines += ["", "## 4. CLIs & APIs Locais Disponíveis", ""]
    for c in data["clis"]:
        lines.append(f"- **`{c['name']}`** [{c['state']}] — {c['role']}")

    lines += ["", "## 5. Apps Desktop Relevantes Detetadas", ""]
    for a in data["apps"]:
        lines.append(f"- **{a['name']}** — {a['role']}")

    lines.append("")
    return "\n".join(lines)


def prune_placeholders(apply: bool, authorized: bool) -> int:
    data = collect_all()
    dead = [m for m in data["mcps"] if m["status"] in ("PLACEHOLDER", "DEMO_BLOAT")]
    print("== Poda Reversível de MCPs Placeholder / Demo (Zero Delete — Backup Completo) ==")
    if not dead:
        print("  OK   Nenhum MCP placeholder/demo encontrado. Tudo limpo!")
        return 0

    for m in dead:
        print(f"  - [{m['status']}] {m['name']} em {m['host']}")

    if not apply:
        print(f"\nModo DRY-RUN: {len(dead)} entrada(s) MCP morta(s) detetada(s). Nada foi alterado.")
        print("Para limpar com backup + restore.sh em ~/.toolkit-archive/:")
        print("  python3 scripts/connections.py --prune-placeholders --apply --authorized")
        return 0

    if not authorized:
        if sys.stdin.isatty():
            ans = input("Escreve 'authorized' para arquivar estes MCPs placeholder/demo: ").strip().lower()
            authorized = ans in ("authorized", "autorizado")
        if not authorized:
            print("STATUS: UNAUTHORIZED — operação cancelada.")
            return 1

    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    bkp = HOME / ".toolkit-archive" / f"mcp-prune-{stamp}"
    bkp.mkdir(parents=True, exist_ok=True)
    restore_lines = ["#!/bin/sh", "set -eu"]

    # 1. Clean JSON MCP files
    for fname, p in (
        ("claude.json", HOME / ".claude.json"),
        ("claude_desktop_config.json", HOME / "Library/Application Support/Claude/claude_desktop_config.json"),
        ("cursor_mcp.json", HOME / ".cursor/mcp.json"),
    ):
        if not p.is_file():
            continue
        raw = json.loads(p.read_text(encoding="utf-8"))
        servers = raw.get("mcpServers")
        if not isinstance(servers, dict):
            continue
        to_drop = []
        for name, cfg in servers.items():
            if not isinstance(cfg, dict):
                continue
            cmd = str(cfg.get("command", "")) + " " + " ".join(str(a) for a in (cfg.get("args") or [])[:2])
            env_states = {k: classify_secret_value(v) for k, v in (cfg.get("env") or {}).items()} if isinstance(cfg.get("env"), dict) else {}
            if classify_mcp_entry(name, cmd, env_states, True) in ("PLACEHOLDER", "DEMO_BLOAT"):
                to_drop.append(name)
        if to_drop:
            shutil.copy2(p, bkp / fname)
            restore_lines.append(f"cp -p {shlex.quote(str(bkp / fname))} {shlex.quote(str(p))}")
            for k in to_drop:
                del servers[k]
            p.write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"  OK   {p}: removidos {len(to_drop)} MCPs placeholder/demo ({', '.join(to_drop)})")

    # 2. Clean Codex ~/.codex/config.toml
    codex_p = HOME / ".codex/config.toml"
    if codex_p.is_file():
        codex_dead = {m["name"] for m in dead if m["host"].startswith("codex")}
        if codex_dead:
            shutil.copy2(codex_p, bkp / "codex_config.toml")
            restore_lines.append(f"cp -p {shlex.quote(str(bkp / 'codex_config.toml'))} {shlex.quote(str(codex_p))}")
            txt = codex_p.read_text(encoding="utf-8")
            for name in codex_dead:
                txt = re.sub(rf"^\[mcp_servers\.{re.escape(name)}(?:\.env)?\]\n.*?(?=^\[|\Z)", "", txt, flags=re.M | re.S)
            txt = re.sub(r"\n{3,}", "\n\n", txt).rstrip() + "\n"
            codex_p.write_text(txt, encoding="utf-8")
            print(f"  OK   {codex_p}: removidos {len(codex_dead)} MCPs placeholder/demo ({', '.join(sorted(codex_dead))})")

    restore_sh = bkp / "restore.sh"
    restore_sh.write_text("\n".join(restore_lines) + "\necho 'Configs MCP originais restauradas.'\n", encoding="utf-8")
    restore_sh.chmod(0o755)
    print(f"\nSTATUS: AUTHORIZED | Backup completo guardado em: {bkp}")
    print(f"Rollback em 1 comando: sh {restore_sh}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Gestor Nativo de Conexões Smooth Operator (MCPs, APIs e Apps).")
    ap.add_argument("--prune-placeholders", action="store_true", help="Lista/arquiva MCPs mortos (placeholder/demo)")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--authorized", "--autorizado", action="store_true")
    args = ap.parse_args()

    if args.prune_placeholders:
        rc = prune_placeholders(args.apply, args.authorized)
        if args.apply and rc == 0:
            pass
        else:
            return rc

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    data = collect_all()
    (PROFILE_DIR / "connections.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_out = PROFILE_DIR / "CONNECTIONS.md"
    md_out.write_text(render_md(data), encoding="utf-8")
    ready_n = sum(1 for m in data["mcps"] if m["status"] == "READY")
    dead_n = sum(1 for m in data["mcps"] if m["status"] in ("PLACEHOLDER", "DEMO_BLOAT"))
    print(
        f"Conexões mapeadas (zero segredos lidos): {ready_n} MCPs prontos, {dead_n} placeholders/demo, "
        f"{len(data['clis'])} CLIs, {len(data['apps'])} apps -> {md_out}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
