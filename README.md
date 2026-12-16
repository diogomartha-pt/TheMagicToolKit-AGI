<p align="center"><img src="assets/banner.svg" alt="TheMagicToolKit AGI" width="100%"></p>

<p align="center">
  <img alt="Licença: PolyForm Noncommercial 1.0.0" src="https://img.shields.io/badge/licen%C3%A7a-PolyForm%20Noncommercial%201.0.0-blue">
  <img alt="Contexto por tarefa: até ~2.300 palavras" src="https://img.shields.io/badge/contexto%2Ftarefa-%E2%89%A4%202.300%20palavras-green">
  <img alt="Dependências: nenhuma" src="https://img.shields.io/badge/depend%C3%AAncias-nenhuma-lightgrey">
  <img alt="Funciona com qualquer IA" src="https://img.shields.io/badge/funciona%20com-qualquer%20IA-purple">
</p>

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
> https://github.com/diogomarthapt-dotcom/TheMagicToolKit-AGI

A IA lê o [`BOOTSTRAP.md`](BOOTSTRAP.md) e faz a sequência completa
numa sessão: clona, mostra o dry-run da instalação, com o teu OK liga
o **hook de arranque** (ativo em cada sessão), conduz logo o **quiz
profundo**, gera o teu perfil local e propõe as tuas skills nucleares
para aprovares. Sem perfil, nenhuma tarefa genérica começa.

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
git clone https://github.com/diogomarthapt-dotcom/TheMagicToolKit-AGI.git
cd TheMagicToolKit-AGI
bash scripts/install.sh --apply   # liga aos teus agentes + hook de sessão
```

A partir daí fica **sempre ativo**: o hook de arranque corre em cada
sessão e, na primeira, faz logo o quiz profundo antes de qualquer
trabalho. Detalhes em [INSTALL.md](INSTALL.md).

Depois aponta a tua IA para esta pasta e diz: "usa o meu toolkit como
livro: lê o apontador, carrega 1 skill por tarefa, entrega no meu
formato". Funciona com qualquer agente que leia ficheiros; em chats
sem ficheiros, cola o apontador e a skill da tarefa.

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
- **Visual por defeito.** Entregas substanciais trazem diagrama
  legível (Mermaid), mesmo sem ser pedido: ver o sistema inteiro
  de uma vez vale mais do que três parágrafos.

## Licença — usa, aprende, partilha. Não vendas.

Este projeto é **source-available** sob a
[PolyForm Noncommercial License 1.0.0](LICENSE): podes usar, estudar,
modificar e partilhar para fins não comerciais, mantendo o aviso de
copyright. **Não podes vender este toolkit, nem versões derivadas
dele, nem usá-lo como produto comercial.** Para uso comercial,
contacta o autor.

Nota honesta de terminologia: por proibir uso comercial, não é
"open source" na definição OSI — é código aberto para uso livre não
comercial. Preferimos dizer isto claramente a usar o rótulo errado.

## Contribuir

Issues e propostas são bem-vindas: melhorias ao quiz, ao orquestrador,
à rubrica e aos protocolos. Contribuições entram pelo mesmo funil do
projeto — proposta, auditoria, aprovação — e ficam sob a mesma licença.
