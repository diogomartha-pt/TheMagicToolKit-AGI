# Diagramas — a parte visual, por defeito

Um diagrama legível vale mais do que três parágrafos de explicação.
Mesmo quando a pessoa não pede, entregas substanciais incluem um
diagrama: é assim que se vê o sistema inteiro de uma vez, onde estão
os gates, e onde pode partir.

## Quando diagramar (sem ser pedido)

- Arquitetura ou sistema com mais de 3 componentes.
- Processo/workflow com decisões, gates ou ciclos.
- Plano com fases, dependências ou sequência temporal.
- Comparação de opções com trade-offs estruturais.
- Qualquer entrega em que a pessoa tenha de aprovar um caminho.

Não diagramar o trivial: resposta curta, facto único, tarefa de um
passo. Diagrama a mais também é ruído.

## Que diagrama para quê

| Situação | Tipo | Exemplo |
|---|---|---|
| Processo com decisões | flowchart | funil, workflow com gates |
| Componentes e ligações | architecture/graph | stack, integrações |
| Interação entre atores/sistemas | sequence | pedido → IA → aprovação → entrega |
| Estados e transições | stateDiagram | lead: novo → qualificado → visita |
| Dados e relações | erDiagram | tabelas e chaves |
| Fases no tempo | timeline/gantt | plano de 90 dias |

Formato por defeito: **Mermaid** em bloco de código — renderiza no
GitHub e em quase todo o lado, é texto versionável e qualquer IA o
escreve sem ferramentas. SVG/HTML só quando o destino o exigir
(landing, apresentação) e com verificação visual.

## Regras de legibilidade

1. Um diagrama, uma ideia. Se precisa de legenda longa, divide em dois.
2. Máximo ~12 nós por diagrama; agrupa o resto em subgrafos.
3. Rótulos curtos e na língua da pessoa; verbos nas setas quando a
   relação não é óbvia.
4. Gates e decisões em losango, com saídas etiquetadas (sim/não).
5. Caminho feliz primeiro, exceções depois e mais leves.
6. Sem cores decorativas: cor só para significado (gate, risco, feito),
   e nunca como único portador de informação.
7. Texto alternativo de uma frase a seguir ao diagrama, para quem
   lê sem renderização e para acessibilidade.

## Verificação visual

Antes de entregar: o Mermaid compila (sintaxe válida, sem nós
órfãos), lê-se em 10 segundos, e cada seta corresponde a uma relação
real descrita no texto. Diagrama que contradiz o texto é pior do que
nenhum diagrama. Em entregas visuais (site, app, vídeo), verificar
também o render real: mobile, contraste, zona segura.

## Exemplo

```mermaid
flowchart LR
  pedido[Pedido] --> router{Router}
  router --> skill[1 skill]
  skill --> exec[Execução]
  exec --> critica[Autocrítica dupla]
  critica -->|passa| entrega[Entrega]
  critica -->|falha| exec
  entrega --> licao[Lição → proposta de diff]
```

Texto alternativo: o pedido é encaminhado para uma skill, executado,
autocriticado em ciclo até passar, entregue, e a lição volta como
proposta de melhoria aprovada pela pessoa.

## Visualizar informação (além de diagramas)

Diagramas mostram estrutura; dados pedem outras formas visuais.
Escolhe pela pergunta que a pessoa tem de responder, não pelo gosto:

| Pergunta | Forma visual | Notas |
|---|---|---|
| Como se comparam valores? | barras ordenadas | eixo desde zero, valores etiquetados |
| Como evolui no tempo? | linha / área | datas reais, sem suavizar picos |
| Qual é a composição? | barras empilhadas / treemap | percentagens somam 100 |
| Onde fica / quão longe? | mapa | escala e norte quando relevante |
| Que opções e trade-offs? | matriz 2×2 / tabela comparativa | critérios iguais para todos |
| Em que estado está cada coisa? | kanban / semáforo com texto | cor nunca sozinha |
| Como era vs como ficou? | antes/depois lado a lado | mesma escala e enquadramento |
| Qual é a sequência e os prazos? | timeline / gantt | marcos e dependências |
| Como se usa / onde se clica? | screenshot anotado | setas numeradas, passos curtos |
| Qual é a história em 30 segundos? | infografia / carrossel | 1 ideia por ecrã, fonte citada |

### Honestidade visual

- Eixos e escalas declarados; barras começam em zero salvo aviso claro.
- Sem cherry-picking de período, sem 3D decorativo, sem área a mentir.
- Fonte e data em cada gráfico com dados externos.
- Cor com significado consistente e contraste acessível; padrões ou
  etiquetas quando a cor não chega.
- Tabela de dados por baixo do gráfico quando os números importam:
  o visual convence, a tabela prova.

### Formatos leves

Markdown para tabelas, Mermaid para estrutura e timeline, SVG para
banner/infografia versionável, HTML apenas quando há interação real.
Imagem gerada só quando o conteúdo é imagem — nunca para fingir dados.
