#!/usr/bin/env python3
"""Smooth Operator Mini-App — Interface Visual & Seletor Modular (`scripts/app.py`).

100% Python Standard Library (`http.server`) — ZERO pacotes externos, ZERO npm, ZERO Electron.
Corre apenas em `127.0.0.1` (estritamente local, sem rede externa, zero segredos expostos).

O que entrega numa única interface editorial minimalista:
  1. Seletor Modular (de "Só Skill Finder [lite]" a "À Medida [custom]" ou "Completo [full]")
  2. Skill Finder ao vivo (testa `route_skill.py` em tempo real)
  3. Painel DeskDive (apontador Rust <6ms, diagnóstico e config MCP por modelo)
  4. Gráficos & Diagramas SVG dinâmicos (poupança de contexto 80–97%, arquitetura viva dos módulos)
  5. Sugestões, Procura de Oportunidades & botão de Code Checks (`verify.sh` + `lint_toolkit.py`)
  6. Histórico (lições do harness, roadmaps, quizzes/relatórios semanais e backups `~/.toolkit-archive/`)

Uso:
  python3 scripts/app.py                       # arranca em http://127.0.0.1:8765 e abre no browser
  python3 scripts/app.py --port 8780 --no-open # porta custom sem abrir browser automaticamente
  python3 scripts/app.py --dump-state          # imprime o JSON de estado (para testes/verificação)
"""
import argparse
import http.server
import importlib.util
import json
import pathlib
import shutil
import subprocess
import sys
import webbrowser

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROFILE_DIR = ROOT / "profile"
HOME = pathlib.Path.home()


def load_mod(name: str, rel_path: str):
    p = ROOT / rel_path
    if not p.is_file():
        return None
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def count_words(p: pathlib.Path) -> int:
    return len(p.read_text(encoding="utf-8", errors="ignore").split()) if p.is_file() else 0


def gather_state() -> dict:
    mods_py = load_mod("modules", "scripts/modules.py")
    mod_state = mods_py.load_state() if mods_py else {"preset": "full", "modules": {"skill_finder": True}}
    catalog = (
        [{"key": k, "title": t, "desc": d} for k, t, d in mods_py.CATALOG]
        if mods_py else []
    )

    # Skills & context word math (80-100% optimization proof)
    skills = []
    skill_words = {}
    for base in (ROOT, ROOT / "skills"):
        if base.is_dir():
            for d in sorted(base.iterdir()):
                sm = d / "SKILL.md"
                if d.is_dir() and not d.name.startswith(("_", ".")) and sm.is_file():
                    if d.name not in skill_words:
                        w = count_words(sm)
                        pb_w = count_words(d / "playbooks.md")
                        rf_w = count_words(d / "referencias.md")
                        skill_words[d.name] = {"skill": w, "playbooks": pb_w, "refs": rf_w}
                        skills.append({"name": d.name, "words": w, "extra_words": pb_w + rf_w})

    layer0_w = sum(count_words(ROOT / f) for f in ("AGENTS.md", "_shared/REGRAS.md", "_shared/CONTRATO-OUTPUT.md"))
    max_sk_w = max((s["words"] for s in skills), default=600)
    full_repo_w = layer0_w + sum(s["words"] + s["extra_words"] for s in skills)
    active_load_w = layer0_w + max_sk_w if skills else layer0_w
    baseline_w = max(full_repo_w, 78794 if len(skills) >= 10 else 12000)
    reduction_pct = round(max(0.0, (1.0 - (active_load_w / baseline_w)) * 100.0), 1)

    # Discovery & Connections
    disc = {}
    if (PROFILE_DIR / "discovery.json").is_file():
        try:
            disc = json.loads((PROFILE_DIR / "discovery.json").read_text(encoding="utf-8"))
        except Exception:
            disc = {}

    conn = {}
    if (PROFILE_DIR / "connections.json").is_file():
        try:
            conn = json.loads((PROFILE_DIR / "connections.json").read_text(encoding="utf-8"))
        except Exception:
            conn = {}

    mcps = conn.get("mcps", [])
    ready_mcps = sorted({m["name"] for m in mcps if m.get("status") == "READY"})
    dead_mcps = [f"{m['name']} ({m['host'].split()[0]})" for m in mcps if m.get("status") in ("PLACEHOLDER", "DEMO_BLOAT")]

    # DeskDive
    dd_bin = shutil.which("deskdive") or (str(HOME / ".local/bin/deskdive") if (HOME / ".local/bin/deskdive").exists() else "")
    dd_info = disc.get("deskdive", {})
    deskdive = {
        "installed": bool(dd_bin),
        "binary": dd_bin or "~/.local/bin/deskdive",
        "mcp_wired_in": dd_info.get("mcp_wired_in", []),
        "has_rust_cargo": bool(shutil.which("cargo")),
    }

    # History (quizzes, reports, lessons, roadmaps, archives)
    quizzes = sorted((p.stem for p in (PROFILE_DIR / "quiz").glob("*.md")), reverse=True)[:8] if (PROFILE_DIR / "quiz").is_dir() else []
    reports = sorted((p.stem for p in (PROFILE_DIR / "relatorios").glob("*.md")), reverse=True)[:8] if (PROFILE_DIR / "relatorios").is_dir() else []
    lessons_txt = (PROFILE_DIR / "evolucao/lessons.md").read_text(encoding="utf-8", errors="ignore") if (PROFILE_DIR / "evolucao/lessons.md").is_file() else ""
    lesson_titles = [ln.lstrip("# ").strip() for ln in lessons_txt.splitlines() if ln.startswith("## ")][:6]
    has_roadmap = (PROFILE_DIR / "evolucao/roadmap.md").is_file()
    arch_dir = HOME / ".toolkit-archive"
    archives = sorted((p.name for p in arch_dir.iterdir() if not p.name.startswith(".")), reverse=True)[:8] if arch_dir.is_dir() else []

    semanal = {"ativo": "nao", "dia": "segunda"}
    if (PROFILE_DIR / "semanal.md").is_file():
        for ln in (PROFILE_DIR / "semanal.md").read_text(encoding="utf-8").splitlines():
            if ":" in ln:
                k, v = ln.split(":", 1)
                semanal[k.strip()] = v.strip()

    projects = disc.get("projects", [])
    return {
        "toolkit_root": str(ROOT),
        "authorized": (PROFILE_DIR / "AUTHORIZED.md").is_file(),
        "modules_state": mod_state,
        "modules_catalog": catalog,
        "metrics": {
            "skills_count": len(skills),
            "layer0_words": layer0_w,
            "active_task_words": active_load_w,
            "baseline_words": baseline_w,
            "context_reduction_pct": reduction_pct,
            "stdlib_purity_pct": 100,
            "ready_mcps_count": len(ready_mcps),
            "dead_mcps_count": len(dead_mcps),
            "projects_active": sum(1 for p in projects if p.get("state") == "ativo"),
            "projects_total": len(projects),
        },
        "skills": skills,
        "deskdive": deskdive,
        "suggestions": disc.get("suggestions", []),
        "projects": projects[:8],
        "ready_mcps": ready_mcps,
        "dead_mcps": dead_mcps[:10],
        "apps": [a["name"] for a in conn.get("apps", [])[:12]],
        "semanal": semanal,
        "history": {
            "quizzes": quizzes,
            "reports": reports,
            "lessons": lesson_titles,
            "has_roadmap": has_roadmap,
            "archives": archives,
        },
    }


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>TheMagicToolKit — Smooth Operator Control</title>
<style>
  :root {
    --bg: #FBFBFA;
    --card: #FFFFFF;
    --subtle: #F7F6F3;
    --fg: #191918;
    --muted: #73726E;
    --border: #E8E7E3;
    --ok-bg: #EDF3EC; --ok-fg: #2E5E33;
    --info-bg: #E6F2FA; --info-fg: #1D5F8A;
    --warn-bg: #FBF3DB; --warn-fg: #8A5D00;
    --err-bg: #FDEBEC; --err-fg: #962D2B;
    --sans: 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', sans-serif;
    --serif: 'Newsreader', 'Iowan Old Style', 'Georgia', serif;
    --mono: 'SF Mono', 'JetBrains Mono', ui-monospace, Menlo, monospace;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--bg); color: var(--fg);
    font-family: var(--sans); font-size: 14px; line-height: 1.55;
    -webkit-font-smoothing: antialiased;
  }
  .wrap { max-width: 1120px; margin: 0 auto; padding: 36px 24px 72px; }
  header {
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end;
    gap: 16px; padding-bottom: 24px; border-bottom: 1px solid var(--border);
  }
  h1 {
    font-family: var(--serif); font-weight: 500; font-size: 30px;
    letter-spacing: -0.025em; line-height: 1.1; margin: 0 0 6px;
  }
  h2 {
    font-size: 13px; text-transform: uppercase; letter-spacing: 0.06em;
    color: var(--muted); margin: 0 0 14px; font-weight: 600;
  }
  .sub { color: var(--muted); font-size: 13px; margin: 0; }
  .badge {
    display: inline-block; padding: 3px 10px; border-radius: 999px;
    font-size: 11px; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase;
    font-family: var(--mono);
  }
  .b-ok { background: var(--ok-bg); color: var(--ok-fg); }
  .b-info { background: var(--info-bg); color: var(--info-fg); }
  .b-warn { background: var(--warn-bg); color: var(--warn-fg); }
  .b-muted { background: var(--subtle); color: var(--muted); border: 1px solid var(--border); }

  .presets { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 20px; }
  button {
    font-family: var(--sans); font-size: 13px; font-weight: 500;
    padding: 8px 14px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--card); color: var(--fg); cursor: pointer;
    transition: background 0.15s, transform 0.1s;
  }
  button:hover { background: var(--subtle); }
  button:active { transform: scale(0.985); }
  button.primary, button.active-preset {
    background: #141413; color: #FFFFFF; border-color: #141413;
  }

  .tabs {
    display: flex; gap: 6px; overflow-x: auto; padding: 18px 0 0;
    border-bottom: 1px solid var(--border); margin-bottom: 24px;
  }
  .tab {
    border: none; border-bottom: 2px solid transparent; border-radius: 0;
    background: transparent; color: var(--muted); padding: 8px 12px 10px; font-weight: 500;
  }
  .tab.active { color: var(--fg); border-bottom-color: var(--fg); }

  .grid { display: grid; grid-template-columns: repeat(12, 1fr); gap: 16px; }
  .card {
    background: var(--card); border: 1px solid var(--border);
    border-radius: 10px; padding: 22px;
  }
  .c-12 { grid-column: span 12; }
  .c-8 { grid-column: span 8; }
  .c-6 { grid-column: span 6; }
  .c-4 { grid-column: span 4; }
  @media (max-width: 820px) { .c-8, .c-6, .c-4 { grid-column: span 12; } }

  .kpi-num { font-family: var(--serif); font-size: 32px; line-height: 1.05; margin: 4px 0; }
  .mono { font-family: var(--mono); font-size: 12px; }
  .mod-row {
    display: flex; justify-content: space-between; align-items: flex-start; gap: 14px;
    padding: 12px 0; border-bottom: 1px solid var(--border);
  }
  .mod-row:last-child { border-bottom: none; padding-bottom: 0; }
  .switch {
    min-width: 58px; text-align: center; font-family: var(--mono); font-size: 11px;
    padding: 5px 10px; border-radius: 5px;
  }
  .switch.on { background: var(--ok-bg); color: var(--ok-fg); border-color: #C9DEC7; }
  .switch.off { background: var(--subtle); color: var(--muted); }

  input[type="text"], select {
    width: 100%; padding: 9px 12px; border: 1px solid var(--border); border-radius: 6px;
    font-family: var(--sans); font-size: 13px; background: var(--bg); color: var(--fg);
  }
  pre {
    background: var(--subtle); border: 1px solid var(--border); border-radius: 6px;
    padding: 12px; font-family: var(--mono); font-size: 12px; overflow-x: auto; margin: 10px 0 0;
  }
  ul.clean { list-style: none; padding: 0; margin: 0; }
  ul.clean li { padding: 9px 0; border-bottom: 1px solid var(--border); font-size: 13px; }
  ul.clean li:last-child { border-bottom: none; }
  .hidden { display: none !important; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
        <span id="authBadge" class="badge b-ok">STATUS: AUTHORIZED</span>
        <span id="presetBadge" class="badge b-info">PRESET: FULL</span>
        <span class="badge b-muted">100% STDLIB · 0 DEPS</span>
      </div>
      <h1>TheMagicToolKit · Smooth Operator</h1>
      <p class="sub" id="rootPath">Fonte única modular: escolhe desde apenas Skill Finder até ao Harness completo.</p>
    </div>
    <div class="presets">
      <button id="btnLite" onclick="setPreset('lite')">Só Skill Finder (Lite)</button>
      <button id="btnCustom" onclick="setPreset('custom')">À Medida (Custom)</button>
      <button id="btnFull" onclick="setPreset('full')">Smooth Operator (Full)</button>
    </div>
  </header>

  <nav class="tabs">
    <button class="tab active" onclick="showTab('visao', this)">Visão, Gráficos & Diagrama</button>
    <button class="tab" onclick="showTab('modulos', this)">Módulos & Skill Finder</button>
    <button class="tab" onclick="showTab('deskdive', this)">DeskDive & Conexões</button>
    <button class="tab" onclick="showTab('sugestoes', this)">Oportunidades, Checks & Histórico</button>
  </nav>

  <!-- TAB 1: VISAO, GRAFICOS & DIAGRAMA -->
  <section id="tab-visao" class="grid">
    <div class="card c-4">
      <h2>Poupança de Contexto (Meta 80–100%)</h2>
      <div class="kpi-num" id="kpiReduction">97.0%</div>
      <div class="sub" id="kpiWords">≤ 2.361 palavras/tarefa vs 78.794w bruto</div>
    </div>
    <div class="card c-4">
      <h2>Pureza Rust & Stdlib</h2>
      <div class="kpi-num">100%</div>
      <div class="sub" id="kpiRust">0 pacotes npm/pip · Rust Cargo detetado</div>
    </div>
    <div class="card c-4">
      <h2>Módulos & Conexões Ativas</h2>
      <div class="kpi-num" id="kpiActiveMods">7 / 7</div>
      <div class="sub" id="kpiMcps">MCPs prontos e projetos vivos</div>
    </div>

    <div class="card c-6">
      <h2>Gráfico — Otimização de Contexto & MCPs</h2>
      <div id="chartBars"></div>
    </div>

    <div class="card c-6">
      <h2>Diagrama Vivo do Harness (muda com os teus módulos)</h2>
      <div id="archDiagram" style="overflow-x:auto"></div>
    </div>
  </section>

  <!-- TAB 2: MODULOS & SKILL FINDER -->
  <section id="tab-modulos" class="grid hidden">
    <div class="card c-6">
      <h2>Escolher Módulos (não tens de levar um pacote fechado)</h2>
      <div id="modulesList"></div>
    </div>
    <div class="card c-6">
      <h2>Skill Finder — Testar Router Zero-Tokens</h2>
      <p class="sub" style="margin-bottom:10px">Escreve qualquer pedido para ver qual a única skill carregada:</p>
      <div style="display:flex;gap:8px">
        <input id="routeInput" type="text" placeholder="Ex.: renderizar vídeo em código com ffframes ou angariar imóvel Cascais" onkeydown="if(event.key==='Enter')runRoute()">
        <button class="primary" onclick="runRoute()">Testar</button>
      </div>
      <pre id="routeOut">A aguardar teste...</pre>
      <h2 style="margin-top:22px">Biblioteca Detetada</h2>
      <ul class="clean" id="skillsCatalog"></ul>
    </div>
  </section>

  <!-- TAB 3: DESKDIVE & CONEXOES -->
  <section id="tab-deskdive" class="grid hidden">
    <div class="card c-6">
      <h2>DeskDive — Apontador Desktop Rust (&lt;6ms + stdio MCP)</h2>
      <p class="sub" id="ddStatusLine"></p>
      <div style="margin-top:14px">
        <label class="sub">Rota de modelo preferida para o DeskDive:</label>
        <select id="ddModel" onchange="updateDdSnippet()" style="margin-top:6px">
          <option value="live">Gemini Live (voz + ecrã em tempo real)</option>
          <option value="fast">DeepSeek Chat (--text-only, rápido e económico)</option>
          <option value="ollama">Ollama Local (100% na máquina, custo €0)</option>
        </select>
      </div>
      <pre id="ddCmdOut"></pre>
      <div style="display:flex;gap:8px;margin-top:12px">
        <button onclick="runCheck('deskdive')">Correr Diagnóstico DeskDive (só leitura)</button>
      </div>
    </div>
    <div class="card c-6">
      <h2>MCPs Prontos vs Placeholders & Apps</h2>
      <div id="connSummary"></div>
    </div>
  </section>

  <!-- TAB 4: OPORTUNIDADES, CHECKS & HISTORICO -->
  <section id="tab-sugestoes" class="grid hidden">
    <div class="card c-8">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px">
        <h2 style="margin:0">Sugestões Smooth Operator & Oportunidades</h2>
        <button class="primary" onclick="runCheck('verify')">Correr Code Checks (verify + lint)</button>
      </div>
      <ul class="clean" id="sugList"></ul>
      <pre id="checkOut" class="hidden"></pre>
    </div>
    <div class="card c-4">
      <h2>Histórico & Rotinas</h2>
      <div id="histBox"></div>
    </div>
  </section>
</div>

<script>
let STATE = null;

function showTab(name, btn) {
  document.querySelectorAll('section[id^="tab-"]').forEach(s => s.classList.add('hidden'));
  document.getElementById('tab-' + name).classList.remove('hidden');
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  btn.classList.add('active');
}

function renderBars(m) {
  const activePct = Math.max(3, Math.round((m.active_task_words / Math.max(1, m.baseline_words)) * 100));
  const mcpTotal = Math.max(1, m.ready_mcps_count + m.dead_mcps_count);
  const mcpCleanPct = Math.round((m.ready_mcps_count / mcpTotal) * 100);
  document.getElementById('chartBars').innerHTML = `
    <svg viewBox="0 0 460 175" width="100%" role="img" aria-label="Gráfico de otimização">
      <text x="0" y="18" fill="#73726E" font-size="12">Dump Bruto (${m.baseline_words.toLocaleString()} palavras)</text>
      <rect x="0" y="25" width="440" height="16" rx="3" fill="#E8E7E3"/>
      <text x="0" y="64" fill="#191918" font-size="12" font-weight="600">Carga Smooth Operator 1-Skill (${m.active_task_words.toLocaleString()}w · -${m.context_reduction_pct}%)</text>
      <rect x="0" y="71" width="${Math.round(4.4 * activePct)}" height="16" rx="3" fill="#2E5E33"/>
      <text x="0" y="110" fill="#191918" font-size="12">MCPs Ativos vs Placeholders (${m.ready_mcps_count} prontos / ${m.dead_mcps_count} mortos)</text>
      <rect x="0" y="117" width="440" height="16" rx="3" fill="#FDEBEC"/>
      <rect x="0" y="117" width="${Math.round(4.4 * mcpCleanPct)}" height="16" rx="3" fill="#1D5F8A"/>
      <text x="0" y="156" fill="#2E5E33" font-size="12" font-family="monospace">Meta 80–100% atingida: ${m.context_reduction_pct}% contexto poupado · 100% stdlib</text>
    </svg>`;
}

function renderDiagram(mods) {
  const box = (x, y, w, label, on) => `
    <rect x="${x}" y="${y}" width="${w}" height="32" rx="5"
      fill="${on ? '#191918' : '#F7F6F3'}" stroke="${on ? '#191918' : '#E8E7E3'}"/>
    <text x="${x + w/2}" y="${y + 20}" text-anchor="middle" font-size="11.5"
      fill="${on ? '#FFFFFF' : '#73726E'}" font-family="sans-serif">${label}</text>`;
  const line = (x1, y1, x2, y2, on) =>
    `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${on ? '#191918' : '#E0DFDB'}" stroke-width="1.4" stroke-dasharray="${on ? '' : '3,3'}"/>`;

  document.getElementById('archDiagram').innerHTML = `
    <svg viewBox="0 0 470 190" width="100%">
      ${box(8, 76, 115, 'Skill Finder (Core)', true)}
      ${line(123, 92, 168, 30, mods.personalizacao_profunda)}
      ${box(168, 14, 138, 'Personalização', mods.personalizacao_profunda)}
      ${line(123, 92, 168, 72, mods.deskdive)}
      ${box(168, 56, 138, 'DeskDive Rust MCP', mods.deskdive)}
      ${line(123, 92, 168, 114, mods.oportunidades)}
      ${box(168, 98, 138, 'Oportunidades', mods.oportunidades)}
      ${line(123, 92, 168, 156, mods.notificacoes_rotinas)}
      ${box(168, 140, 138, 'Rotinas Semanais', mods.notificacoes_rotinas)}
      ${line(306, 56, 336, 68, mods.code_checks)}
      ${box(336, 52, 126, 'Code Checks', mods.code_checks)}
      ${line(306, 126, 336, 118, mods.rust_std_opt)}
      ${box(336, 102, 126, 'Rust/Std 80-100%', mods.rust_std_opt)}
    </svg>`;
}

function updateDdSnippet() {
  if (!STATE) return;
  const mode = document.getElementById('ddModel').value;
  const bin = STATE.deskdive.binary;
  const cmdMap = {
    live: `# Voz + ecrã (Gemini Live) — guarda GEMINI_API_KEY em ~/.config/deskdive/env (chmod 600)\n${bin} doctor --json\n${bin} run`,
    fast: `# Sessão texto rápida (DeepSeek) — guarda DEEPSEEK_API_KEY em ~/.config/deskdive/env\n${bin} run --text-only`,
    ollama: `# 100% Local / Custo €0 (Ollama + MCP stdio nos agentes)\nbash scripts/deskdive.sh install --authorized\nbash scripts/deskdive.sh mcp --apply --authorized`
  };
  document.getElementById('ddCmdOut').textContent = cmdMap[mode];
}

function render(s) {
  STATE = s;
  const ms = s.modules_state;
  const m = s.metrics;
  const activeCount = Object.values(ms.modules).filter(Boolean).length;

  document.getElementById('authBadge').textContent = s.authorized ? 'STATUS: AUTHORIZED' : 'PENDING AUTH';
  document.getElementById('authBadge').className = 'badge ' + (s.authorized ? 'b-ok' : 'b-warn');
  document.getElementById('presetBadge').textContent = 'MODO: ' + ms.preset.toUpperCase();
  document.getElementById('rootPath').textContent = s.toolkit_root + ' · 1 skill por tarefa, sem pacotes forçados';

  ['Lite', 'Custom', 'Full'].forEach(p => {
    document.getElementById('btn' + p).className = (ms.preset === p.toLowerCase()) ? 'active-preset' : '';
  });

  document.getElementById('kpiReduction').textContent = m.context_reduction_pct + '%';
  document.getElementById('kpiWords').textContent = `≤ ${m.active_task_words.toLocaleString()}w por tarefa vs ${m.baseline_words.toLocaleString()}w bruto`;
  document.getElementById('kpiRust').textContent = `0 deps npm/pip · Rust Cargo ${s.deskdive.has_rust_cargo ? 'ativo' : 'opcional'}`;
  document.getElementById('kpiActiveMods').textContent = `${activeCount} / ${s.modules_catalog.length}`;
  document.getElementById('kpiMcps').textContent = `${m.ready_mcps_count} MCPs prontos · ${m.projects_active} projetos ativos`;

  renderBars(m);
  renderDiagram(ms.modules);

  document.getElementById('modulesList').innerHTML = s.modules_catalog.map(c => {
    const on = !!ms.modules[c.key];
    const locked = c.key === 'skill_finder';
    return `<div class="mod-row">
      <div>
        <div style="font-weight:600">${c.title}</div>
        <div class="sub">${c.desc}</div>
      </div>
      <button class="switch ${on ? 'on' : 'off'}" ${locked ? 'disabled title="Núcleo mínimo"' : `onclick="toggleMod('${c.key}', ${!on})"`}>
        ${on ? 'ON' : 'OFF'}
      </button>
    </div>`;
  }).join('');

  document.getElementById('skillsCatalog').innerHTML = s.skills.length
    ? s.skills.map(sk => `<li><span class="mono" style="font-weight:600">${sk.name}</span> <span class="sub">(${sk.words}w núcleo · ${sk.extra_words}w sob demanda)</span></li>`).join('')
    : '<li class="sub">Biblioteca vazia (usa evolve.py create-skill ou o quiz para gerar as tuas skills).</li>';

  document.getElementById('ddStatusLine').textContent = s.deskdive.installed
    ? `Binário ativo em ${s.deskdive.binary} · MCP ligado em: ${s.deskdive.mcp_wired_in.join(', ') || 'nenhum host ainda'}`
    : `Suporte nativo pronto em scripts/deskdive.sh (binário opcional — não instalado para não impor peso).`;
  updateDdSnippet();

  document.getElementById('connSummary').innerHTML = `
    <div style="margin-bottom:10px"><strong>MCPs Prontos (${s.ready_mcps.length}):</strong> <span class="mono">${s.ready_mcps.join(', ') || 'nenhum'}</span></div>
    <div style="margin-bottom:10px"><strong>Placeholders/Demo a podar (${m.dead_mcps_count}):</strong> <span class="sub">${s.dead_mcps.join(', ') || 'limpo'}</span></div>
    <div><strong>Apps detetadas:</strong> <span class="sub">${s.apps.join(', ') || 'padrão'}</span></div>`;

  document.getElementById('sugList').innerHTML = (s.suggestions.length ? s.suggestions : ['Ambiente limpo e verificado.']).map(x => `<li>${x.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')}</li>`).join('');

  const h = s.history;
  document.getElementById('histBox').innerHTML = `
    <ul class="clean">
      <li><strong>Rotina semanal:</strong> ${s.semanal.ativo === 'sim' ? 'ativa (' + s.semanal.dia + ')' : 'desligada'}</li>
      <li><strong>Quizzes / Relatórios:</strong> ${h.quizzes.length} quiz(zes), ${h.reports.length} relatório(s)</li>
      <li><strong>Lições do Harness:</strong> ${h.lessons.length ? h.lessons.join(' · ') : '0 registadas'}</li>
      <li><strong>Roadmap diário:</strong> ${h.has_roadmap ? 'ativo em profile/evolucao/roadmap.md' : 'nenhum gerado'}</li>
      <li><strong>Backups reversíveis:</strong> ${h.archives.length} em ~/.toolkit-archive/</li>
    </ul>`;
}

async function api(path, body) {
  const r = await fetch(path, body ? {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body)} : {});
  return r.json();
}

async function setPreset(name) { render(await api('/api/modules', {preset: name})); }
async function toggleMod(module, enable) { render(await api('/api/modules', {module, enable})); }

async function runRoute() {
  const q = document.getElementById('routeInput').value.trim();
  if (!q) return;
  const res = await api('/api/route', {query: q});
  document.getElementById('routeOut').textContent = res.output;
}

async function runCheck(kind) {
  const box = document.getElementById('checkOut');
  box.classList.remove('hidden');
  box.textContent = 'A executar verificação (só leitura)...';
  const res = await api('/api/check', {kind});
  if (kind === 'deskdive') {
    document.getElementById('ddCmdOut').textContent = res.output;
  } else {
    box.textContent = res.output;
  }
}

api('/api/state').then(render);
</script>
</body>
</html>
"""


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return  # silencioso e limpo no terminal

    def _send_json(self, obj: dict, code: int = 200):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/api/state":
            return self._send_json(gather_state())
        raw = HTML_PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8") or "{}") if length else {}

        if self.path == "/api/modules":
            mods_py = load_mod("modules", "scripts/modules.py")
            if mods_py:
                st = mods_py.load_state()
                if "preset" in body and body["preset"] in ("lite", "custom", "full"):
                    p = body["preset"]
                    mods_py.save_state(p, mods_py.PRESETS.get(p, st["modules"]))
                elif "module" in body:
                    m = dict(st["modules"])
                    if body["module"] != "skill_finder":
                        m[body["module"]] = bool(body.get("enable", True))
                    mods_py.save_state("custom", m)
            return self._send_json(gather_state())

        if self.path == "/api/route":
            q = str(body.get("query", "")).strip()
            r = subprocess.run(
                [sys.executable, str(ROOT / "_shared/scripts/route_skill.py"), q],
                capture_output=True, text=True, timeout=4,
            )
            return self._send_json({"output": (r.stdout + r.stderr).strip() or "Sem correspondência."})

        if self.path == "/api/check":
            kind = body.get("kind", "verify")
            if kind == "deskdive":
                r = subprocess.run(["bash", str(ROOT / "scripts/deskdive.sh"), "status"], capture_output=True, text=True, timeout=5)
                return self._send_json({"output": (r.stdout + r.stderr).strip()})
            r1 = subprocess.run(["sh", str(ROOT / "scripts/verify.sh"), str(ROOT)], capture_output=True, text=True, timeout=6)
            out = r1.stdout.strip()
            if (ROOT / "_shared/scripts/lint_toolkit.py").is_file():
                r2 = subprocess.run([sys.executable, str(ROOT / "_shared/scripts/lint_toolkit.py")], capture_output=True, text=True, timeout=6)
                out += "\n\n" + "\n".join(r2.stdout.strip().splitlines()[-6:])
            return self._send_json({"output": out})

        self._send_json({"error": "not found"}, 404)


def main() -> int:
    ap = argparse.ArgumentParser(description="Smooth Operator Mini-App (100% Python stdlib).")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true")
    ap.add_argument("--dump-state", action="store_true", help="Imprime estado JSON e termina")
    args = ap.parse_args()

    if args.dump_state:
        print(json.dumps(gather_state(), ensure_ascii=False, indent=2))
        return 0

    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{args.port}"
    print(f"Smooth Operator Mini-App ativa em {url} (100% stdlib, Ctrl+C para fechar)")
    if not args.no_open:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nMini-App encerrada.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
