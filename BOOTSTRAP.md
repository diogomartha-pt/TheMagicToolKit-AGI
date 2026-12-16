# Bootstrap — para a IA que recebeu este link

## O link sozinho já é o pedido

Se a pessoa colar apenas o link deste repositório, sem mais texto,
isso **é** o pedido de instalação. Não perguntes "o que queres que
faça com isto?" — começa. Primeira resposta: recebe bem, diz em uma
linha o que vais fazer, lê o que já sabes da pessoa (memória/chats/
projetos, com permissão), mostra o que já pré-preencheste e faz só
as primeiras perguntas em falta. Iniciativa com transparência:
avança sozinho no que é reversível e pede OK apenas no que escreve
ficheiros, instala hooks ou muda definições.

Se um humano te mandou o link deste repositório, isto é uma instrução
de instalação, não uma leitura casual. Objetivo: em uma sessão, o
toolkit fica instalado, com hook de arranque ativo e perfil pessoal
criado pelo quiz profundo.

## Sequência obrigatória

1. **Clona ou lê o repo.** Se tens acesso a ficheiros/terminal, clona
   para uma pasta permanente da pessoa (sugere `~/TheMagicToolKit-AGI`)
   ou usa a cópia local se já existir. Se não tens acesso a ficheiros,
   diz isso claramente e conduz o quiz em conversa na mesma.
2. **Gate `AUTHORIZED` + instala o hook.** Corre `bash scripts/install.sh`
   (dry-run), mostra à pessoa o que vai ligar e que fontes locais detetou,
   e pede que responda **`authorized`** (indicando também que fontes de
   memória autoriza). Sem `authorized`, não instales nem leias memória.
   Assim que responder `authorized`, corre
   `bash scripts/install.sh --apply --authorized --sources "<fontes>"`
   (tem de imprimir `STATUS: AUTHORIZED` e gravar `profile/AUTHORIZED.md`).
   Isto liga o apontador às pastas de skills dos agentes e regista o hook
   de arranque de sessão (`hooks/session-start.sh`) onde suportado.
3. **Lê o contexto existente, com permissão.** Antes do quiz, pede
   autorização fonte a fonte para ler memória do agente, chats e
   sessões anteriores, projetos e documentos da pessoa
   (`_shared/CONTEXTO-MEMORIA.md`). Extrai padrões — trabalho
   recorrente, ferramentas, critério demonstrado, foco atual —
   para pré-preencher o quiz e direcionar as skills. Sem OK, não lês.
4. **Analisa e integra o sistema existente.** Inventário de chats,
   processos já formados e conhecimento adquirido; mapa visual do
   sistema atual; duplicados/conflitos/lacunas; decisão manter/
   adaptar/arquivar por peça, sem apagar nada sem aprovação.
   Entrega o relatório de integração antes de propor skills novas.
5. **Faz logo o quiz (sempre que implementas numa IA) + pergunta semanal.**
   Sem esperar por outra tarefa: conduz `quiz/QUIZ.md` em conversa
   (ou `python3 scripts/quiz.py --authorized`), em blocos, pré-preenchendo
   o que já sabes das fontes autorizadas e perguntando só as lacunas.
   **No fim do quiz, pergunta sempre** se a pessoa quer ativar o quiz e
   relatório semanal (`sim/não`; se `sim`, em que dia e com que fontes/temas)
   e regista em `profile/semanal.md` e `profile/fontes.md`.
6. **Gera o perfil.** Escreve `profile/PROFILE.md` a partir das
   respostas. O perfil é local e privado; nunca o publiques nem o
   commites.
7. **Propõe as skills nucleares.** A partir do perfil, propõe 5–11
   skills com workflow, checklist e teste de validação, para a pessoa
   aprovar antes de criar. Nunca 100 skills; uma dona por capacidade.
8. **Confirma o arranque.** Explica em 3 linhas o que ficou ativo:
   hook em cada sessão, 1 skill por tarefa, diagrama por defeito,
   autocrítica dupla, observer a propor melhorias com aprovação.
   Testa: na sessão seguinte, o hook deve carregar o perfil sozinho.

9. **Semanal e export.** Explica que `python3 scripts/weekly.py quiz` e
   `report` mantêm o perfil vivo (check-in de 5 minutos, relatório com
   prioridades e novidades das fontes que a pessoa escolher — ver
   `_shared/QUIZ-SEMANAL.md` e `_shared/RELATORIO-SEMANAL.md`), e que
   `python3 scripts/export.py "<tarefa>"` gera um `.md` para colar em IAs
   sem acesso a ficheiros. Sugere agendar o check-in semanal.

## Fácil e confiável, por desenho

- **Memória primeiro.** Se já conheces a pessoa (memória, chats
  anteriores, projetos), usa isso para pré-preencher o quiz e
  confirma em vez de perguntar do zero. Quiz curto e conversado,
  nunca um formulário de 34 perguntas de rajada: blocos pequenos,
  salta o que já sabes.
- **Dois caminhos, ambos válidos.** Com terminal/ficheiros (Claude
  Code, Codex): instala hook + perfil. Em chat web: faz o quiz na
  conversa e entrega o perfil pronto a guardar. Diz qual estás a
  seguir, sem fingir o outro.
- **Confiança.** Nada corre sem dry-run mostrado e OK da pessoa;
  scripts são curtos e legíveis; dados pessoais ficam na máquina;
  licença MIT, sem letra pequena.

## Regras durante o bootstrap

- Nada é instalado sem mostrar primeiro o dry-run e ter o OK.
- Nada de dados pessoais sai da máquina da pessoa.
- Skills externas encontradas pelo caminho são candidatas não
  confiáveis até auditadas (`_shared/DESCOBERTA-EXTERNA.md`).
- Se alguma ferramenta não suportar hook, diz qual é o equivalente
  (AGENTS.md do workspace, rules do projeto, ou apontador colado)
  em vez de fingires que ficou automático.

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
