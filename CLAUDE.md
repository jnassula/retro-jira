# Retro Jira: guia para o Claude Code

Este repositório faz um vídeo de retrospetiva do ano a partir do export do Jira. Cada ramo é uma história (cenário);
o README do ramo diz o que se vê em cada mês e o que é cada um dos seis lugares. Leia-o antes de mexer no roteiro.

O fluxo de quem usa o projeto é: exportar o Jira → `retro.config.ts` → `npm run data` → roteiro → `npm run narracao`
→ render. A maior parte dos pedidos é ajudar num destes passos.

## Configurar (`retro.config.ts`)

- Antes de mexer nas regras, corra `npm run data` e leia o relatório: entregas por grupo e por mês, e as issues que
  nenhuma regra apanhou. Ajuste regras (projetos, épicos, etiquetas, componentes, palavras) até a divisão fazer sentido
  e confirme os grupos com a pessoa: são escolhas dela.
- Cada grupo vive num lugar de 1 a 6, sem repetir. O lugar 6 é a obra que começa em junho em todas as histórias:
  sugira para ele um projeto que nasceu durante o ano.
- Não ponha dados reais da pessoa no exemplo nem em ficheiros versionados que não sejam dela.

## Escrever o roteiro (`src/roteiro.ts`)

1. `npm run resumo` e leia `out/resumo-jira.md` (tudo o que foi entregue, mês a mês e por grupo).
2. Leia a secção "Esta história" do README do ramo: as falas devem casar com o que se vê no ecrã em cada mês
   (no parque, a roda gigante; no porto, as gruas; na cidade, os andares).
3. Para cada mês, escolha 2 a 4 destaques: frases curtas (até ~70 caracteres) com as chaves do Jira que resumem.
   Prefira marcos (algo que entrou em produção, um projeto que começou, uma migração terminada) a tarefas soltas.
4. Escreva 2 ou 3 falas por mês. Cada fala é uma frase com uma ideia; conte o que mudou e porque importa, não liste
   tickets. Não invente factos: tudo tem de estar nos dados ou ter sido dito pela pessoa.
5. Durações: a soma das cenas deve dar a duração da música (`ffprobe public/audio/trilha.mp3`), com meses de 14 a 24 s.
   A voz lê ~14 caracteres por segundo; cada fala ocupa a voz + ~1,3 s. `npm run narracao` avisa se não couber.

Regras do roteiro:

- A estrutura é fixa: `abertura`, `m01` … `m12` (com `month` 0 … 11) e `fecho`. `src/timeline.ts` recusa outra.
- `texto` é a legenda; `fala` é o que a voz diz quando difere: números por extenso ("catorze de setembro"),
  anos ("dois mil e vinte e seis"), siglas que a voz lê mal, nomes com a pronúncia escrita.
- Escreva na língua e na variante que a pessoa usar (o projeto vem em português de Portugal: "equipa", "ecrã").
- `{total}` e `{ano}` nos cartões são trocados pelos números.
- `tom` (como `[excited]`) só funciona com ElevenLabs v3 e Higgsfield; com `say` e ElevenLabs v2 é removido.
- `marca` dá nome a uma fala para a cena reagir a ela (`momentoDaFala` em `src/narracao.ts`); só use as que o README
  da história pede.
- Depois de escrever: `npm run typecheck` e veja com `npm run dev`.

## Narração e render

- `npm run narracao` gera só as falas novas ou alteradas. Com ElevenLabs precisa de `ELEVENLABS_API_KEY`.
  Não gere narração paga sem a pessoa pedir.
- Render: `npm run render` na cidade three.js; `npm run blender` nas histórias em Blender (horas; a pessoa corre-o).
  Para ver um ponto exato: `npm run still -- 1234` (three.js) ou os comandos de fotogramas do README do ramo.

## Código

- Tudo é função do número do frame. Os tempos vivem no TypeScript (`src/timeline.ts`, `src/narracao.ts`); o Blender
  recebe-os já calculados num JSON.
- Ids internos dos lugares: `lugar1` … `lugar6` (`src/config.ts`). Nome e cor vêm sempre da configuração.
- Comentários e nomes em português, como no resto do código.

## Esta história

O porto da equipa, renderizado no Blender. Cada entrega é um contentor que uma grua pousa no pátio do seu lugar.
Lugares: 1 armazém e pátio, 2 doca automática (robôs; oficina em maio), 3 grua principal (trocada em outubro),
4 torre de controlo (março), 5 torre de rádio e tapete rolante (abril), 6 o terminal novo (obra em junho, regata em
julho, pórtico em agosto, painel de partidas em setembro, noite de chuva em novembro, Natal e festa em dezembro).
O que se vê em cada cena está em "O que se vê em cada mês", no README.

- Os tempos da coreografia estão em segundos de desenho (`DESENHO` em `blender/porto/layout.py`) e esticam com as
  durações do roteiro (`ctx.F(cena, s)`). Se mudar muito uma duração, confira os planos com
  `npm run blender:fotogramas -- <frames> --escala 30 --amostras 8` (os frames de cada cena estão em
  `out/blender/cena.json`).
- A câmara é a de `blender/porto/camara.py`; esta história ignora o `cam` do roteiro.
- Esta história não usa marcas de narração (`marca`).
