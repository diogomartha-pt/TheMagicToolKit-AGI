# Instalar — 3 passos, depois fica sempre ativo

```bash
git clone https://github.com/diogomartha-pt/TheMagicToolKit-AGI.git
cd TheMagicToolKit-AGI
bash scripts/install.sh                                      # 1. dry-run -> STATUS: PENDING_AUTHORIZATION
bash scripts/install.sh --apply --authorized                 # 2. STATUS: AUTHORIZED + leitura Smooth Operator (profile/INTEGRATION.md)
# opcional: --with-deskdive instala também o binário Rust DeskDive (SHA256 verificado) + MCP stdio
python3 scripts/quiz.py --authorized                         # 3. quiz Smooth Operator (já pré-preenchido) + pergunta semanal
sh scripts/verify.sh .                                       # 4. recibo final (só leitura)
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

## Passo final — otimização e verificação do setup

A instalação só termina depois desta passagem. Nada de "está
instalado, confia": verifica-se e mostra-se o recibo.

1. **Corre a verificação** (só leitura, não altera nada):
   `sh scripts/verify.sh .` — confirma ficheiros nucleares, perfil
   gerado, zero `SKILL.md` duplicados exactos, zero symlinks
   partidos, zero ficheiros de segredos no toolkit e `profile/`
   fora do git.
2. **Otimiza o que sobra:** skills duplicadas ou sobrepostas são
   fundidas ou arquivadas (nunca apagadas sem OK), uma fonte única
   de verdade ligada por symlink, carga por tarefa = regras + 1
   skill. Se algo está a mais, propõe o corte com o porquê.
3. **Segurança:** permissões mínimas, scripts legíveis e sem rede
   escondida, dados pessoais só na máquina, nada de credenciais em
   ficheiros do toolkit.
4. **Recibo final à pessoa:** o que ficou instalado, onde, o que a
   verificação deu (OK/avisos), o que foi otimizado e o que ficou
   por decidir. Só com zero avisos — ou avisos aceites pela pessoa
   — é que se diz "pronto".
