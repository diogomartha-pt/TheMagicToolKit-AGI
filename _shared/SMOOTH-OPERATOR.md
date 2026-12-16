# Smooth Operator — Harness Adaptativo Centrado na Pessoa + Transparência Subtil

Um **harness** é tudo o que envolve o modelo para o tornar um agente capaz sem
mexer nos pesos: prompt, guardrails, memória, skills, scripts, orientação de
ferramentas, subagentes e MCP. Enquanto um harness clássico (como o `Harness²`
de investigação) otimiza instruções genéricas em benchmarks, o **Smooth Operator**
vai mais longe em três pontos:

1. **Customiza-se à pessoa real logo na instalação (`AUTHORIZED`):** lê a máquina,
   a memória, os projetos ativos e os ficheiros (`discover.py` + `organize.py`)
   para configurar o harness à medida de quem o usa, sem apagar nada.
2. **Aprende por dupla recursão económica (`Propose → Probe → Compose` + `Reflector`):**
   - *Na tarefa:* em pedidos ambíguos ou críticos, contrasta 2 abordagens curtas
     contra o `PROFILE.md`, testa o caso mínimo (probe) e entrega a composição vencedora.
   - *Entre tarefas:* extrai a lição com evidência (`scripts/evolve.py lesson`)
     e propõe afinações cirúrgicas à skill dona sem inchar o contexto.
3. **Procura e cria o que falta para o objetivo do utilizador (zero colecionismo):**
   quando o objetivo da pessoa esbarra numa lacuna, procura solução auditada
   (`DESCOBERTA-EXTERNA.md`) ou gera uma proposta pronta de skill/script e um
   **roadmap diário de execução** (`scripts/evolve.py gaps | create-skill | roadmap`)
   — parar de acumular tutoriais/ferramentas soltas e avançar todos os dias para o resultado.

```mermaid
flowchart LR
  U["Objetivo + Memória Real do Utilizador"] --> C["1. Customizar (discover + organize + PROFILE)"]
  C --> T["2. Executar na Tarefa (Propose → Probe → Compose, 1 skill)"]
  T --> R["3. Aprender (Experience Reflector: evolve.py lesson)"]
  R --> G{"Lacuna face ao que o user procura?"}
  G -- "Sim" --> S["4. Procurar (auditado) ou Criar (evolve.py create-skill / roadmap)"]
  S -- "Aprovação humana" --> C
  G -- "Não" --> D["Entrega Smooth + Próximo Passo Diário"]
```

## Transparência Subtil (os três níveis, à escolha da pessoa)

O agente mostra a lógica sem despejar raciocínio cru nem travar o trabalho.
Escolhe-se no quiz e muda-se a qualquer momento ("modo smooth", "silencioso", "detalhado"):

| Nível | O que a pessoa vê | Para quem |
|---|---|---|
| **Silencioso** | Só resultado, evidência e próximo passo | Quem só quer a entrega |
| **Smooth** (defeito) | 1 linha de "porquê", diagrama quando ajuda, fontes e decisões assinaladas | Quase toda a gente |
| **Detalhado** | Opções contrastadas (`Propose/Probe`), trade-offs, gates e custos | Quem está a aprender ou a auditar |

## Como o modo Smooth entrega

- **Uma linha de lógica antes da entrega:** "Escolhi X porque Y; descartei Z por W."
- **Diagrama como mapa** em entregas substanciais (`DIAGRAMAS.md`).
- **Evidência etiquetada (`[verificado]`, `[reportado]`, `[simulado]`, `[pendente]`)** e
  **gates humanos intocáveis** (aprovação antes de instalar, pagar, publicar ou contactar).
- **O que nunca mostrar:** cadeia de pensamento crua, segredos, PII de clientes
  ou teatro de processo.
