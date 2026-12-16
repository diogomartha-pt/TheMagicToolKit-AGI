# Contexto e memória — Smooth Operator (ler tudo após `AUTHORIZED`)

Quando alguém instala o toolkit e confirma **`authorized`**, o objetivo é
**Smooth Operator**: a IA lê logo todo o contexto local disponível para
saber quem é a pessoa, o que já está montado, o que limpar, o que sugerir
e o que entregar — sem obrigar a pessoa a listar pastas nem a responder
a um interrogatório em branco.

## O que um único `authorized` autoriza (só leitura e 100% local)

Ao correr `bash scripts/install.sh --apply --authorized`, o motor
`scripts/discover.py` lê automaticamente:

- **Memória e regras dos agentes:** `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`,
  pastas de memória local e bases de conhecimento (ex.: `Workspaces/memory`,
  `digital-brain`).
- **Projetos e repositórios locais:** stack real, última atividade git
  (projetos vivos vs parados) e apontadores em falta.
- **Sessões e histórico recente:** temas e contextos ativos para perceber
  trabalho recorrente e ferramentas usadas.
- **Skills, MCPs e ferramentas nativas:** skills ligadas vs cópias sombra
  vs bloat de centenas de skills, CLIs disponíveis e estado nativo do
  **DeskDive** (`scripts/deskdive.sh` — controlo desktop Rust + stdio MCP).

## Protocolo Smooth Operator

1. **Dry-run + `authorized` único.** `bash scripts/install.sh` mostra o que
   vai ligar e o âmbito da leitura local. A pessoa responde `authorized`
   uma vez (ou usa `--no-scan` se não quiser leitura automática).
2. **Ler tudo → Mapa e Relatório de Integração (`profile/INTEGRATION.md`).**
   Extrair projetos vivos, stack, memória existente, duplicados/bloat e
   oportunidades imediatas (com decisão proposta: manter / adaptar / arquivar,
   sem nunca apagar nada sozinho).
3. **Saber o que sugerir e pré-preencher o quiz (`scripts/quiz.py`).**
   A IA apresenta o resumo já lido ("detetei estes projetos ativos, esta
   stack e estas otimizações") e faz **apenas as perguntas humanas em falta**
   (objetivo a 90 dias, estrangulamento, gates desta IA, ativação opcional do
   DeskDive e **se quer fazer o quiz + relatório semanal**).
4. **Atualizar continuamente.** Cada sessão e cada check-in semanal propõem
   melhorias ao perfil e às skills com aprovação explícita.

## Limites duros de segurança e privacidade

- Sem `authorized`, zero escrita e zero leitura (`STATUS: UNAUTHORIZED`).
- **Segredos intocáveis:** `.env*`, `*.pem`, `*.key`, `*secret*`, `*token*`,
  `*credential*`, chaves SSH e cookies são ignorados na origem; emails,
  telefones e chaves são redigidos antes de gravar.
- **100% local:** `profile/INTEGRATION.md`, `profile/discovery.json` e
  `profile/PROFILE.md` ficam no `.gitignore` e nunca saem da máquina.
- Contexto lido é hipótese confirmada pela pessoa; pedir "esquece X" remove
  X do perfil e confirma a remoção.
