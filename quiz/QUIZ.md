# Quiz de implementação e arranque

Corre sempre que implementas o toolkit numa nova IA ou máquina.
**Regra:** nunca despejar todas as perguntas de rajada. Primeiro obter
`authorized` e saber que fontes de memória a pessoa autoriza; depois
pré-preencher tudo o que já se sabe (memória autorizada + skills já
existentes no repositório), mostrar o resumo pré-preenchido para a
pessoa confirmar/corrigir e perguntar **apenas as lacunas**. No fim do
quiz, perguntar sempre se quer ativar o acompanhamento semanal.

Podes correr `python3 scripts/quiz.py` no terminal (ou `--rapido` quando
a biblioteca de skills já está criada e só estás a implementar noutra IA)
ou conduzir este quiz em conversa.

## 0. Autorização deste ambiente (`STATUS: AUTHORIZED`)

0a. Confirmas a autorização para ativar o toolkit nesta IA/ambiente?
    (tem de responder `authorized` / `autorizado` antes de gravar perfil ou instalar)
0b. Que fontes de memória/contexto autorizas esta IA a ler para pré-preencher?
    (memória do agente, chats anteriores, projetos locais — ou `nenhuma`;
    permissão por fonte, nunca implícita)

## 1. Quem és e o que fazes

1. Qual é o teu trabalho principal, em uma frase? E o secundário?
2. Quem são os teus clientes/empregador/público? Quem paga, quem decide?
3. Em que mercado e geografia atuas? O que o torna particular?
4. Há quantos anos fazes isto e qual é a tua vantagem injusta?
5. Que parte do trabalho só tu sabes fazer bem? Que parte delegarias já?

## 2. Foco e objetivo nesta IA

6. Qual é o objetivo dos próximos 90 dias? E dos próximos 12 meses?
7. Como medes sucesso: receita, margem/hora, clientes, audiência, tempo livre?
8. Que trabalho queres fazer mais? Que trabalho queres eliminar?
9. Qual é o estrangulamento atual: procura, capacidade, qualidade, tempo?
10. Para que vais usar especificamente **esta IA** no teu fluxo?

## 3. Tipos de trabalho

11. Que entregas produzes repetidamente? (websites, apps, workflows,
    lojas, vídeo, relatórios, propostas, conteúdo, pesquisa…)
12. Para cada entrega: quem aprova, qual é a definição de "feito",
    e o que costuma correr mal?
13. Que trabalho novo queres começar a fazer nos próximos 6 meses?
14. Que tarefas são sensíveis: dinheiro, clientes, dados, reputação?

## 4. Ferramentas e stack

15. Que ferramentas usas todos os dias? Quais pagas e quais são grátis?
16. Que máquinas tens (sistema, RAM, GPU) e onde corre o trabalho?
17. Que outras IAs usas e para quê? Onde é que cada uma falha contigo?
18. Onde vivem os teus dados e documentos? O que nunca pode sair daí?
19. Que skills/prompts/processos já tens dispersos? Onde estão?

## 5. Critério de qualidade

20. Mostra um exemplo de output excelente na tua área. Porquê excelente?
21. O que te faz rejeitar uma entrega de imediato? (erros, tom, slop…)
22. Preferes velocidade ou perfeição? Em que tarefas muda a resposta?
23. Que formato de entrega queres sempre? (resultado primeiro? tabelas?)
24. Que tom é o teu: direto, formal, humor, técnico? Em que língua?
24b. Transparência (Smooth Operator, opcional): `silencioso`, `smooth`
     (uma linha de lógica + diagrama) ou `detalhado`?

## 6. Risco, gates e autonomia

25. O que o agente nunca faz sem a tua aprovação? (enviar, publicar,
    pagar, instalar, contactar…)
26. Que dados são confidenciais e como estão segregados por cliente/projeto?
27. Qual é o teu orçamento mensal para ferramentas e modelos?
28. Quanto tempo de supervisão aceitas por tarefa antes de não compensar?

## 7. Aprendizagem e atualidade

29. Que temas precisas de dominar melhor? Que fontes respeitas?
30. Quem são os melhores na tua área, nacional e globalmente? O que
    fazem que tu ainda não fazes?
31. Como queres aprender: síntese, exercício prático, projeto real?

## 8. Vida pessoal (opcional)

32. Queres skills pessoais no mesmo sistema? (treino, nutrição,
    finanças, casa, viagens, hábitos)
33. Que rotina queres proteger e que hábito queres construir?

## 9. Acompanhamento semanal (perguntar sempre no fim do quiz)

34. **Queres fazer o quiz e relatório semanal** (5 min/semana: o que
    fizeste, prioridades com skill sugerida + novidades/notícias da tua
    área baseadas na tua memória e fontes)? (`sim` / `não`)
35. Se `sim`: em que dia da semana preferes (ex.: `segunda`) e que
    fontes, sites ou temas queres acompanhar nas novidades semanais?

## O que acontece com as respostas

1. Grava `profile/AUTHORIZED.md` (`STATUS: AUTHORIZED` + fontes autorizadas).
2. Gera `profile/PROFILE.md` (local, fora do git).
3. Regista a decisão semanal em `profile/semanal.md` (`ativo: sim/nao` e `dia`)
   e as fontes/temas em `profile/fontes.md` (equivalente a `scripts/weekly.py optin/optout`).
4. Se a biblioteca ainda estiver vazia (ex.: AGI), propõe 5–11 skills nucleares
   para aprovação; se já tiver skills (ex.: toolkit pessoal implementado numa
   nova IA), liga o perfil às skills existentes sem duplicar.
