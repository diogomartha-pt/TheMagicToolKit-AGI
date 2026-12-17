<p align="center"><img src="assets/banner.svg" alt="TheMagicToolKit AGI" width="100%"></p>

<p align="center">
  <img alt="Licença: MIT" src="https://img.shields.io/badge/licen%C3%A7a-MIT-blue">
  <img alt="Contexto por tarefa: até ~2.300 palavras" src="https://img.shields.io/badge/contexto%2Ftarefa-%E2%89%A4%202.300%20palavras-green">
  <img alt="Dependências: nenhuma" src="https://img.shields.io/badge/depend%C3%AAncias-nenhuma-lightgrey">
  <img alt="Funciona com qualquer IA" src="https://img.shields.io/badge/funciona%20com-qualquer%20IA-purple">
</p>
> 🪄 **Mini-app (abre no browser):** https://diogomartha-pt.github.io/TheMagicToolKit-AGI/ — presets Lite/Custom/Full e módulos opt-in, 1 ficheiro, 0 dependências.


**Não precisas de mais agentes. Precisas de um agente capaz.**

Todos os agentes de IA já sabem fazer quase todo o tipo de trabalho:
websites, aplicações, workflows, lojas, vídeo, pesquisa, estratégia.
O que decide a qualidade do resultado já não é o agente — é o **input**:
que skills ele carrega, que processos segue, que critério de qualidade
aplica, e quanto sabe sobre ti e sobre o teu trabalho.

O TheMagicToolKit AGI é esse input, empacotado como um repositório leve
que qualquer IA lê: um orquestrador que empurra as skills certas e os
processos certos para cada tarefa, personalizado para cada pessoa
através de um quiz profundo de arranque.

## 🚀 Manda este link à tua IA

É assim que se instala a sério: cola este link no teu agente de
código (Claude Code, Codex, Antigravity, Cursor…) com esta frase:

> **Instala o meu toolkit a partir deste repo e faz-me o quiz:**
> https://github.com/diogomartha-pt/TheMagicToolKit-AGI

Só o link já chega: colá-lo é o pedido. A IA recebe, lê o que já
sabe de ti, pergunta só o que falta e instala-se como hook onde a
ferramenta o permite.

A IA lê o [`BOOTSTRAP.md`](BOOTSTRAP.md) e faz a sequência completa
numa sessão: clona, mostra o dry-run da instalação, pede confirmação
**`authorized`** (`STATUS: AUTHORIZED`), liga o **hook de arranque**
(ativo em cada sessão), conduz logo o **quiz de implementação**
(perguntando no fim se queres o **acompanhamento semanal**), gera o teu
perfil local e propõe as tuas skills nucleares para aprovares. Sem
`AUTHORIZED` e perfil, nenhuma tarefa genérica começa.

Nota honesta: agentes com acesso a ficheiros/terminal fazem isto de
ponta a ponta. Chats web sem esse acesso conduzem o quiz em conversa,
mas não instalam o hook — nesse caso o apontador cola-se à mão.

## A origem da ideia

Este projeto nasceu de um problema real: milhares de skills dispersas,
milhões de palavras de contexto duplicado, cada agente a trabalhar à
sua maneira e nenhum output uniforme. A solução não foi arranjar mais
agentes nem mais skills — foi compilar tudo num sistema leve: um
apontador, um router, skills nucleares por domínio, regras partilhadas
uma única vez, e um contrato de output igual para todas as IAs.

A versão pessoal desse sistema fica privada. Esta é a edição pública,
despersonificada: a arquitetura e o método, prontos para cada pessoa
os tornar seus através do quiz.

## Como funciona

```text
instalas o repo
  → quiz profundo (quiz/QUIZ.md ou scripts/quiz.py)
  → perfil pessoal gerado (quem és, o que fazes, foco, critério)
  → o orquestrador escolhe skills e processos à tua medida
  → cada tarefa: 1 skill carregada, workflow, autocrítica, entrega
  → observer: aprende com o teu trabalho e com o mundo lá fora
  → propostas de melhoria aprovadas por ti, nunca automáticas
```

1. **Contexto primeiro, com permissão** — a IA pode ler a memória,
   chats e projetos que já tens no ambiente para perceber como
   trabalhas e direcionar as skills certas, antes de perguntar.
2. **Quiz de arranque** — perguntas profundas sobre o teu trabalho,
   foco, ferramentas, critério de qualidade, riscos e ambição. Não é
   um formulário cosmético: as respostas decidem que skills são
   criadas, que processos são seguidos e que informação é vigiada.
2. **Perfil** — um ficheiro teu, local, que qualquer IA lê em segundos
   para saber como trabalhar contigo. Nunca sai da tua máquina sem
   decidires.
3. **Orquestrador** — `AGENTS.md` + router: para cada tarefa carrega
   só a skill certa (máximo ~2.300 palavras de contexto), nunca a
   biblioteca toda.
4. **Autocrítica dupla** — cada entrega é avaliada do teu ponto de
   vista (serve o teu objetivo?) e do ponto de vista do mundo lá fora
   (está atual, é verdade, aguenta comparação com os melhores?).
5. **Observer** — vigia o que muda na tua área e nas skills públicas,
   deteta padrões, e propõe melhorias como diffs que tu aprovas.
   Auto-melhoramento com gate humano, sempre a par da atualidade sem
   inchar o contexto.

## Começar

```bash
git clone https://github.com/diogomartha-pt/TheMagicToolKit-AGI.git
cd TheMagicToolKit-AGI
bash scripts/install.sh                        # dry-run (STATUS: PENDING_AUTHORIZATION)
bash scripts/install.sh --apply --authorized   # instala com recibo STATUS: AUTHORIZED
python3 scripts/quiz.py --authorized           # quiz + pergunta se queres semanal
```

A partir daí fica **sempre ativo**: o hook de arranque corre em cada
sessão e, na primeira, faz logo o quiz profundo antes de qualquer
trabalho. Detalhes em [INSTALL.md](INSTALL.md).

Depois aponta a tua IA para esta pasta e diz: "usa o meu toolkit como
livro: lê o apontador, carrega 1 skill por tarefa, entrega no meu
formato". Funciona com qualquer agente que leia ficheiros; em chats
sem ficheiros, cola o apontador e a skill da tarefa.

## Mini-App Visual, Módulos à Escolha (de Só Skill Finder a Completo) & Export

- **Não é um pacote forçado (`scripts/modules.py`):** podes usar **apenas o Skill Finder puro (`--preset lite`)** sem DeskDive, sem personalização profunda e sem rotinas — ou ligar à medida (`custom` / `full`) qualquer um dos 7 módulos: *Skill Finder*, *Personalização Profunda*, *DeskDive*, *Procura de Oportunidades*, *Notificações/Rotinas*, *Code Checks* e *Otimização Rust & Stdlib (80–97% poupança de contexto, 0 pacotes externos)*.
- **Mini-App Visual (`python3 scripts/app.py`):** interface local em `http://127.0.0.1:8765` (100% Python stdlib, zero npm/Electron) com seletor modular, apontador DeskDive, gráficos e diagramas SVG dinâmicos, sugestões, code checks e histórico.

- **Smooth Operator (`discover.py` + `organize.py` + `connections.py` + `evolve.py`):** harness adaptativo centrado na pessoa (customiza-se à tua máquina/memória após `authorized`, sem apagar nada): gera `profile/INTEGRATION.md`, `profile/MAPA-FICHEIROS.md` e `profile/CONNECTIONS.md` (MCPs, APIs/CLIs e Apps que já usas + limpeza reversível de MCPs mortos e skills antigas), aprende após cada tarefa e procura/cria skills e roadmaps diários à tua medida.
- **DeskDive integrado nativamente (`scripts/deskdive.sh`):** runtime Rust ~16 MB de controlo desktop (<6ms capture, BYO model Gemini Live/DeepSeek/Ollama) + servidor stdio MCP com gate local `Confirm` (`bash scripts/deskdive.sh install --authorized && bash scripts/deskdive.sh mcp --apply --authorized`).
- `python3 scripts/weekly.py` — quiz semanal de 5 minutos e relatório com prioridades
  e novidades das fontes que escolheres (tudo em `profile/`, local).
- `python3 scripts/export.py --bootstrap` (implementar noutra IA) ou `"<tarefa>"` (regras + 1 skill) para colar
  em IAs sem acesso a ficheiros, como o ChatGPT.
- `_shared/routing.json` guarda palavras-chave do router; skills novas em `skills/<nome>/SKILL.md`
  são descobertas sozinhas (`python3 _shared/scripts/route_skill.py "<tarefa>"`).

## Princípios

- **Um agente capaz > muitos agentes.** O diferenciador é o input.
- **Leve por desenho.** Markdown puro, scripts só com biblioteca
  padrão, contexto por tarefa medido e com teto.
- **Personalizado, não genérico.** O quiz transforma o sistema na
  tua maneira de trabalhar.
- **Nada inventado.** Evidência etiquetada, fontes citadas, autocrítica
  antes da entrega.
- **Segurança com gate.** Skills externas são candidatas não
  confiáveis até auditadas; nada se instala sem aprovação.
- **Privacidade.** O teu perfil e os teus dados ficam contigo.
- **Smooth Operator.** Transparência subtil e opcional: mostra o
  processo e a lógica de como chegou lá, sem ruído — silencioso,
  smooth ou detalhado, à escolha de cada pessoa.
- **Visual por defeito.** Quando um diagrama ajuda a ver o sistema inteiro de uma vez,
  ele vem incluído (Mermaid) — sem forçar onde não acrescenta e
  respeitando sempre as regras da ferramenta onde estás.

## Licença — open source, para toda a gente

**MIT.** Usa, copia, modifica, vende, mete no teu produto — só mantém
o aviso de copyright. Sem gates, sem pedir permissão, sem letra
pequena. Era suposto toda a gente poder usar, e agora pode.

## Contribuir

Issues e propostas são bem-vindas: melhorias ao quiz, ao orquestrador,
à rubrica e aos protocolos. Contribuições entram pelo mesmo funil do
projeto — proposta, auditoria, aprovação — e ficam sob a mesma licença.
