# Quiz semanal (opcional — escolhido no quiz de implementação)

Cinco minutos por semana para a biblioteca acompanhar o teu uso real e
entregar prioridades + novidades relevantes. É opcional: no fim do quiz
de implementação (`quiz/QUIZ.md` / `scripts/quiz.py`) escolhes se queres
ativar, e podes ligar/desligar a qualquer momento:
- Ligar: `python3 scripts/weekly.py optin --dia segunda`
- Desligar: `python3 scripts/weekly.py optout`

## Como correr
1. `python3 scripts/weekly.py quiz` cria `profile/quiz/AAAA-Www.md` (ou `-i` para responder no terminal).
2. Responde às 7 perguntas, uma ou duas linhas cada.
3. A IA pode propor respostas a partir da memória, **só das fontes listadas em
   `profile/PROFILE.md` / `profile/AUTHORIZED.md`** (ver `CONTEXTO-MEMORIA.md`).
   Tu corriges; a tua resposta vale mais do que o contexto lido.

## Perguntas
1. O que fizeste esta semana com IA?
2. O que correu bem e queres repetir?
3. O que falhou ou te fez perder tempo?
4. Foco da próxima semana (máx. 3).
5. Que skill ou método sentiste falta?
6. Que correção repetiste à IA? (vira regra)
7. Que notícias ou temas queres acompanhar?

## O que acontece com as respostas
- 1–4 alimentam o relatório (`RELATORIO-SEMANAL.md` via `python3 scripts/weekly.py report`).
- 5 e 6 viram **propostas de diff** a uma skill, pelo funil do `OBSERVER.md`
  (nada entra na biblioteca sem aprovação).
- 7 junta-se a `profile/fontes.md` para a secção de novidades do relatório.
- Segredos, dados de clientes e terceiros nunca entram nas respostas nem no perfil.
