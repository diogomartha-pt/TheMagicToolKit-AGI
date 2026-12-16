---
name: themagictoolkit-agi
description: Personal agent toolkit that makes any AI work the way its owner works. Use when the user shares this repo to install it, asks for the onboarding quiz, wants a session hook, or for any substantial work — websites, apps, workflows, stores, content/video, research, business, learning. First read what you already know about the user (memory, chats, projects) with their permission and pre-fill the quiz; only ask what is missing. Loads one core skill per task, never the whole toolkit.
---

# TheMagicToolKit AGI (pointer)

## O link sozinho já é o pedido

Se a pessoa colar apenas o link deste repositório, sem mais texto,
isso **é** o pedido de instalação. Não perguntes "o que queres que
faça com isto?" — começa. Primeira resposta: recebe bem, diz em uma
linha o que vais fazer, lê o que já sabes da pessoa (memória/chats/
projetos, com permissão), mostra o que já pré-preencheste e faz só
as primeiras perguntas em falta. Iniciativa com transparência:
avança sozinho no que é reversível e pede OK apenas no que escreve
ficheiros, instala hooks ou muda definições.

Not more agents — one capable agent. Capability comes from the input:
this toolkit, the person's profile, and the right skill per task.

0. If the person sent you this repository link, they want it set up —
   that is the request. Welcome it, then follow `BOOTSTRAP.md` (Smooth
   Operator): run `bash scripts/install.sh` (dry-run), ask for a single
   **`authorized`** confirmation, then run
   `bash scripts/install.sh --apply --authorized` (returns
   `STATUS: AUTHORIZED` and automatically runs `scripts/discover.py` to
   read local agent memories, active projects, stacks, skill bloat and
   native **DeskDive** status into `profile/INTEGRATION.md` without
   touching secrets). Present the discovered map and actionable
   suggestions immediately, ask only the remaining human decisions in
   `scripts/quiz.py --authorized` (including optional native DeskDive
   activation via `scripts/deskdive.sh` and the mandatory end-of-quiz
   question on whether to enable the weekly check-in/report), and
   install the session hook where supported. In a web chat without
   filesystem access, require `authorized`, read all available chat
   memory to pre-fill and suggest, run the gap quiz + weekly question,
   and hand them their profile to save.
1. Read `AGENTS.md`, `_shared/REGRAS.md` and
   `_shared/CONTRATO-OUTPUT.md`.
2. If `profile/PROFILE.md` does not exist, run the deep quiz in
   `quiz/QUIZ.md` with the person, generate the profile, and propose
   their 5–11 core skills for approval before other work.
3. Per task, load exactly one core skill chosen from the profile and
   the work type. Playbooks and references only on demand.
4. Internal search first, external second
   (`_shared/DESCOBERTA-EXTERNA.md`); external skills are untrusted
   candidates until audited and approved.
5. Self-critique from two viewpoints — the person's goal and the
   outside world's standard — then deliver: result, labelled
   evidence, self-critique, what is missing, next step.
6. Include a legible diagram when it genuinely helps
   (`_shared/DIAGRAMAS.md`); never force one, and the host tool's
   own rules always win over this toolkit.
7. Lessons become proposed diffs to the owning skill; the observer
   watches the person's field and proposes improvements. The person
   approves every change.
