# Economia de tokens — aprender com sessões, podar o que não se usa

Módulo opt-in (liga no preset Custom/Full; desligado no Lite).

Inspirado no TokenEconomizer (Microsoft Research + UC Berkeley,
github.com/microsoft/TokenEconomizer): agentes de código ficam mais
baratos quando o input é leve e aprendido, não quando há mais agentes.

## Princípios

1. **Micro-skills aprendidas.** O que funcionou numa sessão no mesmo
   projeto vira micro-skill reutilizável, proposta à pessoa e só
   activa com OK. Desligadas por defeito até serem aprovadas.
2. **Podar ferramentas mortas.** Ferramentas/MCPs que o agente nunca
   usa deixam de ser carregados: menos schemas, menos contexto,
   arranque mais rápido. Poda reversível, com backup.
3. **Medir antes/depois.** Custo e tokens por tarefa registados;
   poupança só se afirma com medição própria, nunca com números
   de terceiros.
4. **Grátis por defeito.** Ver `_shared/CUSTOS.md`: nada pago sem
   OK explícito.

## Como entra no fluxo

Quiz/perfil → escolher módulos → hook de sessão carrega regras +
1 skill → observer propõe micro-skills e podas → verificação final
confirma zero duplicados, zero extras, seguro.
