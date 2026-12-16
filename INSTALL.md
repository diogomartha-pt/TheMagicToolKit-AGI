# Instalar — 3 passos, depois fica sempre ativo

```bash
git clone https://github.com/diogomarthapt-dotcom/TheMagicToolKit-AGI.git
cd TheMagicToolKit-AGI
bash scripts/install.sh          # dry-run: mostra o que faria
bash scripts/install.sh --apply  # instala
```

## O que a instalação faz

1. **Liga o apontador** às pastas de skills dos teus agentes
   (Claude Code, Codex, Antigravity/Gemini, `~/.agents/skills`) por
   symlink. Nada é copiado nem sobrescrito; desinstalar é apagar os links.
2. **Regista o hook de arranque** (`hooks/session-start.sh`), que corre
   no início de **cada sessão**:
   - **Sem perfil ainda:** a primeira sessão começa logo pelo quiz
     profundo, antes de qualquer outro trabalho. O agente conduz as
     perguntas em conversa, gera `profile/PROFILE.md` e propõe as tuas
     skills nucleares para aprovares.
   - **Com perfil:** cada sessão arranca com o toolkit ativo — perfil,
     regras e contrato carregados, 1 skill por tarefa, diagrama por
     defeito nas entregas substanciais.
3. **Não envia dados para lado nenhum.** O perfil é local e está no
   `.gitignore`.

## Por ferramenta

| Ferramenta | Arranque automático |
|---|---|
| Claude Code | Hook `SessionStart` em `.claude/settings.json` (o instalador mostra o bloco exato) |
| Codex | Lê `AGENTS.md` do workspace + skills ligadas |
| Antigravity/Gemini | Lê `AGENTS.md` + skills ligadas |
| Cursor | `AGENTS.md`/rules do projeto + skills ligadas |
| Chat web sem ficheiros | Cola o apontador `SKILL.md`; o quiz corre em conversa |

## Verificar que ficou ativo

Abre uma sessão nova e pergunta: "Que toolkit tens ativo e qual é o
meu perfil?" Sem perfil, a resposta certa é começar o quiz. Com
perfil, nomeia o teu foco e a skill que usaria para a tarefa.
