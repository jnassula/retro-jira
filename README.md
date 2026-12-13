# Retro Jira · o ano da sua equipa em vídeo

Exporte o Jira, escreva o roteiro, gere a narração e faça o render: sai um vídeo de retrospetiva de 4 a 5 minutos,
em que cada entrega do ano (cada issue resolvida) aparece no ecrã no momento certo, com contador, destaques,
legendas, narração, música e créditos.

Cada **ramo** deste repositório é uma **história**: o mesmo ano contado num cenário diferente. Os dados, a configuração,
o roteiro e a narração funcionam da mesma forma em todas.

| Ramo | História | Precisa de |
| --- | --- | --- |
| `main` (= `threejs`) | **A cidade que a equipa construiu**: cada entrega é um andar que cai no bairro do seu grupo; em junho começa uma obra nova | Node |
| `blender` | A mesma cidade, renderizada no Blender (mais realista) | Node, Blender |
| `universo` | **Viagem aos confins do universo**: uma nave atravessa o espaço e cada entrega acende uma estrela | Node, Blender |
| `porto` | **O porto da equipa**: cada entrega é um contentor que uma grua pousa no pátio do seu grupo | Node, Blender |
| `parque` | **O parque de diversões**: um descampado que se enche de diversões; cada entrega acende uma lâmpada | Node, Blender |
| `marte` | **A colónia em Marte**: uma base que cresce na planície marciana, módulo a módulo | Node, Blender |

Para mudar de história: `git checkout parque` (por exemplo). O README de cada ramo diz o que se vê em cada mês e o que é
cada um dos seis lugares dessa história.

O repositório traz um exemplo completo com dados **fictícios** (a empresa "Acme", em `data/exemplo-jira.csv`):
`npm install && npm run dev` mostra o vídeo de exemplo no browser.

## Passo a passo

### 1. Instalar

```bash
npm install
```

Precisa de Node 20 ou mais recente e do `ffmpeg` (`brew install ffmpeg`). As histórias em Blender precisam do
Blender 5 (ver o README do ramo).

### 2. Exportar o Jira

No Jira: **Filtros → Pesquisa avançada**, com um JQL como este (troque os projetos e o ano):

```
project in (ACME, LOJA) AND resolved >= 2026-01-01 AND resolved < 2027-01-01 ORDER BY resolved ASC
```

Depois **Exportar → Exportar CSV (todos os campos)** e grave o ficheiro em `data/jira.csv`.
Serve o CSV do Jira Cloud ou do Data Center, com cabeçalhos em inglês, português ou espanhol. As colunas que contam
são a chave, o resumo, o tipo, a data de resolução, o projeto, o responsável, o épico-pai, as etiquetas e os componentes.

> **Os seus dados ficam consigo.** Tudo o que está em `data/` fica fora do git (menos o exemplo). Mas
> `src/data/entregas.json`, o roteiro e a narração são versionados: se fizer um fork público, não publique o vídeo
> da sua empresa sem querer. O mais seguro é trabalhar numa cópia privada.

### 3. Configurar

Tudo o que é da sua equipa está em [`retro.config.ts`](retro.config.ts): o ano, o nome da equipa, a voz, os créditos
e os **grupos**. Cada história tem seis **lugares** (na colónia em Marte: armazém, estufas, reator, observatório, torre
de comunicações e a cúpula nova); cada grupo vive num lugar e tem um nome e uma cor. As regras dizem que issues vão para cada grupo: por projeto,
por épico (chave ou nome), por etiqueta, por componente ou por palavras no título.

```ts
{ lugar: 6, nome: 'Loja Online', curto: 'LOJA', cor: '#2FBF71', projetos: ['LOJA'] },
{ lugar: 2, nome: 'Assistente IA', curto: 'IA', cor: '#7C6CF2', epicos: [/assistente/i], palavras: [/\bIA\b|agente/i] },
```

O lugar 6 é especial em todas as histórias: é uma obra que se constrói de raiz a partir de junho (na cidade, um bairro
novo; no parque, a roda gigante; em Marte, uma cúpula). Fica bem a um projeto que nasceu durante o ano.

Depois, aponte `dados` para o seu CSV e corra:

```bash
npm run data
```

Mostra quantas entregas foram para cada grupo, por mês, e as issues que nenhuma regra apanhou (essas vão para
`grupoPorOmissao`). Afine as regras até a divisão fazer sentido.

### 4. Escrever o roteiro

O roteiro ([`src/roteiro.ts`](src/roteiro.ts)) é a história do ano: uma abertura, uma cena por mês e um fecho. Cada cena
tem uma duração, os destaques (frases curtas com as chaves do Jira), as falas da narração e, opcionalmente, cartões
centrais.

```bash
npm run resumo             # out/resumo-jira.md: todas as entregas, mês a mês e por grupo, com os números do ano
npm run roteiro:rascunho   # um primeiro roteiro gerado dos dados, para afinar
npm run dev                # pré-visualização em http://localhost:5273, com os tempos reais
```

O rascunho já dá um vídeo completo, mas as falas são genéricas ("Março fechou 32 entregas…"). O que faz o vídeo
é contar o que mudou em cada mês, com as palavras da equipa. Com o [Claude Code](https://claude.com/claude-code)
neste repositório, basta pedir "escreve o roteiro a partir do resumo do Jira": o [`CLAUDE.md`](CLAUDE.md) explica-lhe
as regras (o que se vê em cada mês da história, o tamanho das falas, os números por extenso para a voz).

A pré-visualização guarda o frame no URL (`?frame=1234`); espaço = play/pausa, ← → = um frame (com Shift, um segundo).

### 5. Gerar a narração

```bash
npm run narracao
```

Gera um áudio por fala (só as novas ou alteradas), corta os silêncios, normaliza o volume e mostra uma tabela com os
tempos de cada legenda, com um aviso se alguma fala não couber na cena. Sem narração o vídeo também funciona:
fica com a música e as legendas.

A voz escolhe-se em `voz`, em `retro.config.ts`:

| Motor | Configuração | Notas |
| --- | --- | --- |
| macOS | `{ motor: 'say', voz: 'Joana' }` | Grátis, sem conta, para rascunhos. `say -v '?'` lista as vozes (Joana = pt-PT, Luciana = pt-BR) |
| ElevenLabs | `{ motor: 'elevenlabs', voz: '<voice_id>', modelo: 'eleven_multilingual_v2' }` | Chave em `ELEVENLABS_API_KEY`. Com `modelo: 'eleven_v3'`, as etiquetas de tom (`tom: '[excited]'`) e o `prefixo` também funcionam |
| Higgsfield | `{ motor: 'higgsfield', voz: '<id>', prefixo: '[European Portuguese accent]' }` | CLI `higgsfield` autenticado; modelo por omissão `elevenlabs_v4` |

Dicas: escreva os números por extenso em `fala` (a legenda mostra `texto`); se a voz pronunciar mal um nome, escreva-o
como se diz em `fala`; para português de Portugal, um `prefixo` como `[European Portuguese accent]` ajuda as vozes
da ElevenLabs a não escorregarem para o sotaque do Brasil.

### 6. Render

Esta história é renderizada no Blender (EEVEE); os cartões, legendas e créditos saem da página, por cima.
Precisa do Blender 5 (testado no 5.3) em `/Applications/Blender.app`, ou do caminho na variável `BLENDER`.

```bash
npm run blender:assets                       # uma vez: os céus do Poly Haven (CC0) → blender/assets/
npm run blender:fotogramas -- 1790,3776      # fotogramas soltos → out/blender/testes/ (rápido)
npm run blender:rascunho -- --cena m07       # rascunho de um mês, a meia resolução
npm run blender                              # vídeo completo → out/retro-marte.mp4 (horas; retomável)
```

Mais opções e quanto tempo demora em [Esta história](#esta-história-a-colónia-em-marte).

## Como funciona

Tudo é função do número do frame (30 fps, 1920×1080):

1. `npm run data` lê o CSV e a configuração e grava `src/data/entregas.json`: cada entrega com a data, o grupo e o lugar.
2. `src/timeline.ts` converte as durações do roteiro em frames; `src/data.ts` agenda cada entrega dentro da cena do seu mês.
3. `src/narracao.ts` põe cada legenda por cima da sua voz e agenda o som para o render.
4. A página (React + three.js) desenha o cenário e, por cima, a camada de texto (`src/overlay/`): mês, contador,
   destaques, legendas, cartões, barra do ano e créditos. Nesta história o cenário sai do Blender: `npm run cena`
   grava `out/blender/cena.json`, `blender/construir.py` monta a colónia, o Blender renderiza os frames e a página
   só desenha o texto, com fundo transparente.
5. O render abre a página no Puppeteer, captura frame a frame e o ffmpeg junta a imagem, a música e a narração
   (a música baixa ~10 dB enquanto a voz fala e desvanece no fim).

| Ficheiro | O quê |
| --- | --- |
| `retro.config.ts` | Ano, equipa, grupos e regras, créditos, voz |
| `src/roteiro.ts` | Cenas, durações, destaques, narração, cartões (e a câmara, na cidade) |
| `scripts/build-data.mjs` | Importa o CSV do Jira |
| `scripts/resumo.mjs`, `scripts/roteiro-rascunho.mjs` | Resumo do ano e primeiro roteiro |
| `scripts/narracao.mjs` | Narração (say, ElevenLabs, Higgsfield) |
| `scripts/render.mjs`, `scripts/video-comum.mjs` | Render e mistura do som |
| `src/city/` | A cidade three.js, que `npm run dev` mostra por trás do texto (o vídeo desta história usa o Blender): planta (`layout.ts`), edifícios (`Landmarks.tsx`), andares (`Floors.tsx`), estações (`look.ts`), câmara (`camera.ts`), eventos do ano (`eventos.ts`) |
| `src/overlay/` | A camada de texto |
| `src/blender/exportar.ts`, `scripts/exportar-cena.mjs` | `npm run cena`: o que o Blender recebe (`out/blender/cena.json`): cenas, entregas com o frame em que o contador as conta, lugares com nome e cor |
| `scripts/render-blender.mjs` | Monta a cena no Blender, renderiza, junta a camada de texto e o som |
| `blender/construir.py` | Monta a colónia a partir do `cena.json` e grava `out/blender/retro.blend` |
| `blender/marte/layout.py` | Planta da colónia: cada edifício, os lotes de cada lugar, trilhos e circuitos; onde pousa cada módulo (`distribuir`) e os anéis de painéis da cúpula |
| `blender/marte/ceu.py` | Céu de cada mês em tons de Marte (pôr do sol azul em setembro, tempestade em novembro, noites estreladas), a Terra a crescer, Fobos e Deimos |
| `blender/marte/terreno.py` | Fundo da cratera, borda, planalto e o planeta por baixo; trilhos, pedras, painéis solares, holofotes |
| `blender/marte/base.py` | Nave da equipa, quartos, armazém e pista (lugar 1), estufas e oficina (lugar 2), reator (lugar 3), observatório (lugar 4), torre e antena (lugar 5) |
| `blender/marte/cupula.py` | A cúpula do lugar 6 (chão, letreiro, estrutura, gomos), bancas e painéis luminosos, dados dos lugares, placar do ano, Natal |
| `blender/marte/modulos.py` | Um módulo por entrega na zona do seu lugar; as do lugar 6 são painéis da cúpula |
| `blender/marte/vida.py` | Tripulação, astronautas, rovers, naves de carga, robôs |
| `blender/marte/eventos.py` | Pó da aterragem, remoinhos, tempestade, drones do fecho, luzes da noite |
| `blender/marte/camara.py` | Planos de câmara de cada cena e as durações para que foram desenhados (`DESENHO`) |
| `blender/marte/efeitos.py` | Animações pequenas (surgir, crescer, oscilar), letreiros com o nome do grupo, luzes que seguem a noite |
| `blender/comum/base.py` | Contexto da construção (cenas, lugares, entregas, `F(cena, s)` que estica os tempos) e definições do render |
| `blender/comum/geo.py`, `mover.py`, `gente.py` | Malhas procedimentais e materiais; trajetos, circuitos e visibilidade; pessoas simples |
| `blender/comum/ceu.py`, `camara.py` | Céu real (HDRI) por cena e composição; câmara por planos, com cortes |
| `blender/comum/entregas.py` | Geometry nodes: uma peça por entrega que desce e pousa no seu frame |
| `blender/rc/util.py`, `mundo.py` | Utilitários do Blender (materiais, animação, texto) e o mundo com os céus |

## Esta história: a colónia em Marte

A nave da equipa pousa numa cratera vazia de Marte e, ao longo do ano, a cratera enche-se de edifícios, módulos,
rovers, robôs e astronautas. Cada entrega é um módulo que desce, pousa e acende a faixa de luz na cor do seu grupo,
à volta do edifício do seu lugar, no frame em que o contador a conta. As entregas do lugar 6 são painéis hexagonais
que se encaixam, um a um, na cúpula que se constrói na borda da cratera a partir de junho. Tudo é procedimental
(sem modelos 3D); do Poly Haven só vêm os céus.

| Lugar | Na colónia | Fica bem a |
| --- | --- | --- |
| 1 | Armazém com o nome do grupo na fachada e a pista das naves de carga (pousa uma por mês) | logística, operações, encomendas |
| 2 | Estufas com robôs e, a partir de maio, a oficina dos robôs com o nome do grupo | IA, automação, um produto que cresce |
| 3 | Reator, o coração da colónia | ERP, sistema central, faturação |
| 4 | Observatório com ecrãs de gráficos | infraestrutura, observabilidade, dados |
| 5 | Torre de comunicações e, em abril, uma antena grande | integrações, APIs, parceiros |
| 6 | A cúpula na borda norte da cratera: obra nova a partir de junho, com letreiro com o nome do grupo e um painel por entrega | um projeto que nasceu durante o ano |

- Os módulos crescem à volta do edifício do seu lugar; quando o lote enche, continuam pelo chão livre mais perto,
  sem nunca se sobreporem (cabem cerca de 2000). Com mais de 161 entregas no lugar 6, a cúpula ganha mais anéis de
  painéis, mais pequenos.
- As entregas do lugar 6 anteriores a junho encaixam-se na cúpula logo que a estrutura fica de pé.
- Um lugar sem grupo fica com o edifício (a colónia precisa dele), sem letreiro e sem módulos.
- Os letreiros usam o nome curto do grupo (`curto` em `retro.config.ts`), em maiúsculas; os nomes compridos encolhem.

### O que se vê em cada mês

Para casar as falas com a imagem. Os tempos esticam com as durações do roteiro (a coreografia foi desenhada para as
durações de `DESENHO` em `blender/marte/camara.py`).

| Cena | O que acontece |
| --- | --- |
| Abertura | Madrugada: a nave desce do céu e pousa numa nuvem de pó; nasce o sol; a rampa baixa e seis astronautas descem; aparece o módulo dos quartos |
| Janeiro | A base monta-se: painéis solares, observatório, estufa, reator e torre; o armazém (lugar 1) e a pista; pousa a primeira nave de carga; o primeiro rover carregado sai do armazém |
| Fevereiro | À frente da estufa, um robô divide-se em seis; um cabo de dados liga o armazém (lugar 1) ao reator (lugar 3), com pulsos de luz nas cores dos dois |
| Março | O observatório abre a cúpula, o telescópio sobe e acendem-se três ecrãs de gráficos; caixas por lote à porta do armazém; a segunda estufa |
| Abril | As estufas; ao pé da torre aparece a antena grande, que vira o prato para a Terra e se liga num feixe de luz que atravessa o céu |
| Maio | A oficina do lugar 2 abre e os robôs saem pela passadeira; a nave de carga do mês levanta voo; a colónia vista de trás dos quartos |
| Junho | A obra do lugar 6: o chão da cúpula e o letreiro; a estrutura sobe; os rovers da obra começam a ir e vir e os primeiros painéis encaixam-se |
| Julho | Ao pôr do sol, a cúpula enche-se de painéis; a colónia vista do alto; cai a noite e a cúpula acende-se por dentro |
| Agosto | À noite: bancas dentro da cúpula e painéis luminosos a flutuar à volta |
| Setembro | Pôr do sol azul; os sete gomos da cúpula acendem-se um a um; pulsos de luz de cada lugar com grupo chegam à cúpula |
| Outubro | Troca do núcleo do reator: a grua tira o velho e uma nave de carga baixa o novo, sem a luz se apagar; um anel de sete silos ao lado do armazém; a cúpula cada vez mais cheia |
| Novembro | Tempestade de poeira; os gomos ganham as cores dos grupos; a tempestade passa pela nave e pelas estufas; a colónia cheia, vista do alto |
| Dezembro | À noite: o placar do ano (o ano e uma barra por mês, da altura das entregas desse mês); a árvore de Natal à frente da cúpula, com a tripulação à volta |
| Fecho | A colónia à noite; drones sobem e desenham o ano seguinte por cima da cúpula; a câmara sobe |

Ao longo do ano: mais astronautas todos os meses, rovers nos circuitos, uma nave de carga por mês, remoinhos de poeira
ao longe e a Terra, um ponto azul no céu, a crescer até dezembro. A história não usa marcas de narração (`marca`).

### Blender

```bash
npm run blender:assets                                    # uma vez: os céus do Poly Haven (CC0) → blender/assets/
npm run blender:construir -- --rascunho                   # só monta out/blender/retro.blend
npm run blender:fotogramas -- 1790,3776,6381 --escala 40 --amostras 8   # fotogramas soltos → out/blender/testes/
npm run blender:rascunho -- --cena m07                    # um mês, a meia resolução → out/rascunho-marte-m07.mp4
npm run blender:rascunho -- --escala 40 --amostras 8      # o vídeo todo, em rascunho
npm run blender                                           # vídeo completo, 1080p → out/retro-marte.mp4
```

Os frames de cada cena estão em `out/blender/cena.json` (`cenas[].inicio` e `fim`), depois de `npm run cena`.
Esta história não usa árvores: `npm run blender:vegetacao` não é preciso.

Quanto demora (num M1 Pro): montar a cena, uns 5 s; o rascunho, ~0,5 s por frame a 40 % com 8 amostras
(o vídeo de 4,5 min tem 8100 frames: pouco mais de uma hora) e 1 a 2 s por frame a 50 % com 16; o render final,
1080p, entre 3 e 5 s por frame (7 a 11 horas). O render final é retomável: os frames ficam em
`out/blender/frames-marte` e nunca são reescritos (para refazer, apague a pasta).

## Música

Cada história traz a sua música em `public/audio/trilha.mp3` (instrumental, gerada com o Higgsfield, Sonilo Music,
para a duração do vídeo). Para usar outra, substitua o ficheiro: se for mais curta do que o vídeo, acaba em silêncio;
se for mais longa, desvanece no fim. `npm run roteiro:rascunho` ajusta as durações das cenas à música.

## Licença

Código sob a licença MIT (ver [LICENSE](LICENSE)). Os modelos e texturas que as histórias em Blender descarregam vêm do
Poly Haven (CC0).
