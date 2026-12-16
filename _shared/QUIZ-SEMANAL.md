# Quiz semanal

Cinco minutos por semana para a biblioteca acompanhar o teu uso real.
É opcional; sem quiz o toolkit funciona na mesma, só deixa de se ajustar a ti.

## Como correr
1. `python3 scripts/weekly.py quiz` cria `profile/quiz/AAAA-Www.md` (ou `-i` para responder no terminal).
2. Responde às 7 perguntas, uma ou duas linhas cada.
3. A IA pode propor respostas a partir da memória, **só das fontes listadas em
   `profile/PROFILE.md`** (permissão por fonte, ver `CONTEXTO-MEMORIA.md`).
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
- 1–3 e 4 alimentam o relatório (`RELATORIO-SEMANAL.md`).
- 5 e 6 viram **propostas de diff** a uma skill, pelo funil do `OBSERVER.md`.
  Nada entra na biblioteca sem aprovação.
- 7 define o que o relatório procura nas novidades.
- Segredos, dados de clientes e terceiros nunca entram nas respostas nem no perfil.
- Pedir "esquece X" apaga X de `profile/` e confirma a remoção.
