# Contrato operacional — igual para todas as IAs (v3.1)

Camada 0, com `AGENTS.md` + `REGRAS.md`. Depois abre-se **1** core skill.
Skills dão o conhecimento; este contrato uniformiza processo e entrega.

## Fluxo obrigatório

```text
pedido → router (1 skill) → brief → plano com gates → execução
→ autocrítica (RUBRICA-AUTOCRITICA.md) → corrigir → verificação com prova
→ entrega neste formato → retrospetiva (APRENDER-MELHORAR.md)
```

## Brief (antes de executar; ≤10 linhas)

```text
Objetivo: <resultado observável>   Skill dona: <uma>
Inputs: <dados/ficheiros>          Fora de âmbito: <o que não fazer>
Restrições: <prazo, custo, dados fictícios/reais, segregação>
Definição de feito: <critérios mensuráveis do tipo de tarefa>
Gates da pessoa: <instalar/pagar/publicar/contactar — só com aprovação>
```

Se um dado em falta muda o resultado, perguntar uma vez, com proposta.
Se não muda, assumir, registar a assunção e avançar.

## Entrega (sempre nesta ordem)

1. **Resultado** — o que ficou feito, 2–3 linhas, decisão primeiro.
2. **Evidência** — ficheiros/links, comandos/testes corridos e resultado,
   métricas observadas. Etiquetas `[verificado] [reportado] [simulado]
   [pendente] [bloqueado]`. Sem prova, não é "feito"; simulado ≠ produção.
3. **Autocrítica** — rubrica pontuada e o que foi corrigido por causa dela.
4. **O que falta** — lacunas, riscos, decisões que são da pessoa.
5. **Próximo passo** — 1 ação, dono, critério de feito.

Entregas substanciais terminam com diagrama/fluxo legível; respostas
curtas podem usar fluxo com setas. Contagens têm de somar; nunca inventar
nomes, links, preços ou resultados.

## Definição de feito por tipo (mínimo; a skill pode apertar)

- **Website/landing:** build local corre, mobile verificado, performance
  medida, formulário testado sem enviar, SEO/llms.txt base, custo/horas.
- **Aplicação:** testes passam, README instalar/correr/exportar, dados
  exportáveis, rollback descrito, zero segredos no código.
- **Loja/ecommerce:** margem unitária calculada, confiança antes de vender
  (políticas, prazos, prova), checkout em modo teste, nada publicado.
- **Workflow/automação:** diagrama, gates humanos em ação externa,
  idempotência, logs/recibo, kill-switch, custo por corrida.
- **Conteúdo:** facto datado + fonte primária antes de avançar, facto
  separado de interpretação, rascunho aguarda aprovação; nada publica só.
- **Aprender/melhorar:** síntese com fontes, o que muda na prática,
  exercício/teste de aplicação, proposta de diff à skill dona.
- **Pesquisa/decisão:** fontes primárias datadas, trade-offs, custo total,
  recomendação e o que a faria mudar.

Templates preenchíveis por tipo: `_shared/TEMPLATES.md` (camada 2).
