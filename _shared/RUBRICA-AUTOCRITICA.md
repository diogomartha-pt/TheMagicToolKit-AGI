# Rubrica de autocrítica (v3.1)

Correr **antes** de entregar, em papel de crítico separado do executor
(outra sessão/modelo quando possível; senão, reler a entrega contra o
brief e a checklist da skill). Pontuar 0–2 por critério, com evidência:

| Critério | 0 | 1 | 2 |
|---|---|---|---|
| Correção | erro ou invenção | plausível sem prova | provado por teste/fonte |
| Completude | falta parte do brief | cobre o essencial | cobre brief + casos-limite |
| Anti-slop | genérico/repetido | algum enchimento | cada linha muda uma ação |
| Custo/contexto | inchado ou caro | aceitável | mínimo que cumpre, medido |
| Segurança/privacidade | PII/segredo/gate furado | risco assinalado | gates e segregação provados |
| Utilidade | A pessoa não consegue agir | age com esforço | próximo passo óbvio e datado |

Regras:

- Qualquer **0** bloqueia a entrega: corrigir ou declarar `[bloqueado]`
  com o que falta. Média < 1,5 volta para execução.
- Segurança 0 nunca se compensa com os outros critérios.
- Na entrega, mostrar a tabela resumida (critério → nota → prova de uma
  linha) e listar o que a autocrítica fez corrigir. Nota sem prova = 1 no
  máximo.
- Reprovar o próprio trabalho é o objetivo; rubrica sempre 2/2 é sinal de
  crítico frouxo, não de trabalho perfeito.

Verificações rápidas por tipo: website — mobile + performance medidos;
app — testes + export + rollback; loja — margem + confiança + checkout
teste; workflow — idempotência + kill-switch testados; conteúdo — fonte
primária datada; pesquisa — cada afirmação-chave com fonte e data.
