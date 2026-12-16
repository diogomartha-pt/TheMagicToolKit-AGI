# Contexto e memória — aprender com o que já existe

O quiz não começa do zero. Antes de perguntar, a IA pode — **com
permissão explícita da pessoa, fonte a fonte** — ler o contexto que
já existe no ambiente dela para perceber como ela trabalha e
direcionar as skills certas. O objetivo é contexto para ajudar
melhor, não vigilância nem cópia de arquivos.

## Fontes possíveis (só as autorizadas)

- Memória do agente: ficheiros de memória, perfil, regras e
  preferências que a ferramenta já guarda.
- Chats e sessões anteriores acessíveis no ambiente: temas
  recorrentes, entregas pedidas, correções que a pessoa fez.
- Projetos e repositórios locais: stack, estrutura, o que está ativo,
  o que está abandonado, padrões de código e de entrega.
- Documentos e notas da pessoa: processos escritos, templates,
  propostas, conteúdo publicado.
- Skills e prompts dispersos que ela já tenha: matéria-prima para
  fundir nas skills nucleares, sem duplicar.

## Protocolo

1. **Pedir permissão por fonte.** "Posso ler a tua memória do agente
   e os projetos desta pasta para pré-preencher o quiz?" Sem OK, não lê.
2. **Ler para padrões, não para copiar.** Extrair: tipos de trabalho
   recorrentes, ferramentas, critério de qualidade demonstrado,
   correções repetidas, foco atual, projetos vivos. Resumir em
   conclusões; não colar conversas nem documentos inteiros no perfil.
3. **Pré-preencher e confirmar.** O quiz apresenta o que já percebeu
   ("parece que fazes sobretudo X para Y, certo?") e a pessoa corrige.
   Contexto lido é hipótese; a pessoa é a fonte de verdade.
4. **Direcionar skills e processos.** O contexto decide que skills
   nucleares propor, que processos formalizar primeiro e que
   vigilância o observer deve fazer.
5. **Atualizar com o trabalho.** Cada sessão pode propor atualizações
   ao perfil a partir do que foi feito e corrigido — sempre como
   proposta aprovada, nunca reescrita silenciosa da memória.

## Limites duros

- Sem permissão, sem leitura. Permissão para uma fonte não cobre outra.
- Segredos, credenciais e dados de clientes nunca entram no perfil
  nem nas skills; projetos/clientes segregados entre si.
- Nada do contexto lido sai da máquina da pessoa nem é publicado.
- Memória antiga pode estar errada ou desatualizada: confirmar antes
  de agir, e registar correções em vez de repetir o erro.
- A pessoa pode pedir para esquecer: apagar do perfil e das skills o
  que ela mandar, e confirmar a remoção.

## Integrar o sistema que a pessoa já tem

Instalar o toolkit não é substituir o sistema da pessoa — é integrá-lo.
Antes de propor skills novas, a IA faz uma **análise de integração**
do que já existe, com permissão:

1. **Inventário** — chats e sessões, processos já formados (mesmo que
   informais), conhecimento adquirido guardado, skills/prompts
   dispersos, templates, automações e projetos ativos.
2. **Mapa do sistema atual** — diagrama do que existe e como se liga:
   entradas, processos, ferramentas, saídas, onde o trabalho bloqueia.
3. **Padrões e conhecimento** — o que a pessoa já sabe e repete com
   sucesso vira skill ou playbook; correções recorrentes viram regra;
   decisões antigas ficam registadas com o porquê.
4. **Duplicados, conflitos e lacunas** — processos repetidos fundem-se
   num dono único; regras contraditórias apresentam-se à pessoa para
   decidir; lacunas viram candidatas a skill nova ou a descoberta
   externa auditada.
5. **Decisão por peça: manter, adaptar ou arquivar.** Nada é apagado
   nem substituído sem aprovação; arquivo é reversível.
6. **Plano de integração** — ordem de migração sem partir o trabalho
   em curso: primeiro o apontador e o hook, depois as skills donas
   dos processos mais usados, por fim o observer a vigiar o conjunto.

O relatório de integração é a primeira entrega: mapa visual do sistema
atual, padrões encontrados, decisões propostas e plano. Só depois o
quiz confirma o que a análise não conseguiu saber — a pessoa responde
ao que falta, não ao que já está no rasto do trabalho dela.
