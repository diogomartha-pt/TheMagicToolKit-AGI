# Recomendador de automações — analisar primeiro, recomendar pouco

Padrões destilados do plugin oficial claude-code-setup da Anthropic
(skill claude-automation-recommender), adaptados ao Smooth Operator.
Não é cópia: é o método, com os gates deste toolkit.

## Regra de ouro

**Só leitura.** Analisa o projecto/sistema da pessoa e recomenda.
Não cria nem altera ficheiros. Implementar é passo separado, com OK.

## Método em 3 fases

1. **Análise de sinais.** Tipo de projecto, ferramentas, dependências,
   config existente, estrutura, testes, CI, docs. Sinais, não palpites.
2. **Recomendações por categoria.** Máximo **1–2 por categoria** —
   as mais valiosas para aquele sistema. Categoria sem sinal, salta.
   Se a pessoa pedir uma categoria específica, aí sim 3–5 opções.
3. **Relatório curto.** Perfil detectado → recomendações com porquê
   ligado ao sinal → onde ficaria → custo (grátis/pago, ver CUSTOS.md)
   → "queres mais desta categoria? queres que implemente alguma?"

## Categorias e quando recomendar

| Categoria | Recomendar quando |
|---|---|
| Hooks | Acção repetitiva pós-edição (formatar, lint), protecção (bloquear segredos), validação (testes/tipos) |
| Skills | Prompt/workflow repetido, tarefa com argumentos, templates/scripts empacotados, acção rápida |
| Subagents | Revisão especializada, trabalho paralelo, verificação de fundo |
| MCPs/APIs | Serviço externo real (BD, API, browser, docs vivas), nunca por moda |
| Plugins/pacotes | Várias skills relacionadas, padronização de equipa |

## Controlo de invocação

- **Só a pessoa invoca:** acções com efeitos (deploy, commit, enviar).
- **Só o agente usa:** conhecimento de fundo.
- **Ambos:** o resto. Declarar isto em cada skill recomendada.

## O que NÃO fazemos

- Não instalar por popularidade: descoberta sim, instalação só com
  auditoria e OK (ver DESCOBERTA-EXTERNA.md).
- Não recomendar pacote pesado: 1–2 por categoria, resto a pedido.
- Não fingir análise: sem sinal no projecto, sem recomendação.
