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
e os **grupos**. Cada história tem seis **lugares** (no parque: comboio de carga, casa dos robôs, carrossel, torre
panorâmica, palco e a roda gigante nova); cada grupo vive num lugar e tem um nome e uma cor. As regras dizem que
issues vão para cada grupo: por projeto, por épico (chave ou nome), por etiqueta, por componente ou por palavras no
título.

```ts
{ lugar: 6, nome: 'Loja Online', curto: 'LOJA', cor: '#2FBF71', projetos: ['LOJA'] },
{ lugar: 2, nome: 'Assistente IA', curto: 'IA', cor: '#7C6CF2', epicos: [/assistente/i], palavras: [/\bIA\b|agente/i] },
```

O lugar 6 é especial em todas as histórias: é uma obra que se constrói de raiz a partir de junho (na cidade, um bairro
novo; no parque, a roda gigante; no espaço, um portal estelar). Fica bem a um projeto que nasceu durante o ano.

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
npm run blender:assets                       # uma vez: céus e texturas do Poly Haven (CC0) → blender/assets/
npm run blender:vegetacao                    # uma vez: árvores simplificadas, para a encosta da vila
npm run blender:fotogramas -- 1880,4583      # fotogramas soltos → out/blender/testes/ (rápido)
npm run blender:rascunho -- --cena m07       # rascunho de um mês, a meia resolução
npm run blender                              # vídeo completo → out/retro-parque.mp4 (horas; retomável)
```

Mais opções e quanto tempo demora em [Esta história](#esta-história-o-parque-de-diversões).

## Como funciona

Tudo é função do número do frame (30 fps, 1920×1080):

1. `npm run data` lê o CSV e a configuração e grava `src/data/entregas.json`: cada entrega com a data, o grupo e o lugar.
2. `src/timeline.ts` converte as durações do roteiro em frames; `src/data.ts` agenda cada entrega dentro da cena do seu mês.
3. `src/narracao.ts` põe cada legenda por cima da sua voz e agenda o som para o render.
4. A página (React + three.js) desenha o cenário e, por cima, a camada de texto (`src/overlay/`): mês, contador,
   destaques, legendas, cartões, barra do ano e créditos. Nesta história o cenário sai do Blender: `npm run cena`
   grava `out/blender/cena.json`, `blender/construir.py` monta o parque, o Blender renderiza os frames e a página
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
| `blender/construir.py` | Monta o parque a partir do `cena.json` e grava `out/blender/retro.blend` |
| `blender/parque/layout.py` | Planta do parque (cada diversão, roulote, caminho) e onde fica a lâmpada de cada entrega em cada diversão (com mais entregas, mais fiadas) |
| `blender/parque/ceu.py` | Céu e luz de cada cena (madrugada na abertura, noites a partir de julho, céu de chuva em novembro) |
| `blender/parque/terreno.py` | Chão, caminhos, vedação, árvores do recinto, candeeiros; a encosta com a vila e a igreja |
| `blender/parque/diversoes.py` | As diversões: comboio de carga (lugar 1), casa dos robôs (lugar 2), carrossel (lugar 3), torre panorâmica (lugar 4), palco (lugar 5) e roda gigante (lugar 6), com os letreiros; escorrega, chávenas, carrinhos de choque, robôs |
| `blender/parque/luzes.py` | Uma lâmpada por entrega, na cor do grupo, na diversão do seu lugar, no frame em que o contador a conta |
| `blender/parque/marcos.py` | Arco da entrada com o ano, bilheteira, geradores, roulotes, cartaz, leitor de bilhetes, prémios, fios de luz, Santos Populares, Natal |
| `blender/parque/vida.py` | Carrinhas da abertura, visitantes (a andar, parados e em fila), malabarista, cão, pombos e pássaros |
| `blender/parque/eventos.py` | Carnaval, folhas de outono, chuva, fogo de artifício que desenha o ano seguinte, luzes da noite |
| `blender/parque/camara.py` | Planos de câmara de cada cena e as durações para que foram desenhados (`DESENHO`) |
| `blender/parque/efeitos.py`, `vegetacao.py` | Animações pequenas (surgir, crescer, girar, oscilar), letreiros com o nome do grupo; árvores da cache |
| `blender/comum/base.py` | Contexto da construção (cenas, lugares, entregas, `F(cena, s)` que estica os tempos) e definições do render |
| `blender/comum/geo.py`, `mover.py`, `gente.py` | Malhas procedimentais e materiais; trajetos, circuitos e visibilidade; pessoas simples |
| `blender/comum/ceu.py`, `camara.py` | Céu real (HDRI) por cena e composição; câmara por planos, com cortes |
| `blender/comum/entregas.py` | Geometry nodes: uma peça por entrega que aparece no seu frame |
| `blender/rc/util.py`, `mundo.py` | Utilitários do Blender (materiais, animação, texto) e o mundo com os céus |
| `blender/testes.py`, `ajustar.py`, `preparar_vegetacao.py` | Fotogramas soltos, ajustes do render, cache das árvores |

## Esta história: o parque de diversões

Um descampado à beira de uma vila que, ao longo do ano, se enche de diversões, roulotes, luzes e gente. Cada entrega
é uma lâmpada que se acende, na cor do seu grupo, na diversão do seu lugar, no frame em que o contador a conta. Em
junho começa a obra do lugar 6, uma roda gigante, que em julho abre e começa a girar. Pelo meio há Carnaval, Santos
Populares, chuva em novembro, um mercado de Natal e fogo de artifício no fecho. Tudo é procedimental (sem modelos
3D); do Poly Haven vêm os céus, a textura da relva e as árvores da encosta.

| Lugar | No parque | Fica bem a |
| --- | --- | --- |
| 1 | Comboio de carga: a estação com o nome do grupo e um circuito de carris; as lâmpadas acendem-se nos corrimãos (com muitas entregas, ganha mais corrimãos) | logística, operações, encomendas |
| 2 | Casa dos robôs, com o nome do grupo; robôs que saem para o parque e para a vila; a oficina, a partir de maio | IA, automação, um produto que cresce |
| 3 | Carrossel, com o nome do grupo no disco; ganha cavalos novos em outubro | ERP, sistema central, faturação |
| 4 | Torre panorâmica, que sobe em março, com o farol na cor do grupo; antes dela, as lâmpadas acendem-se em fios por cima dos geradores | infraestrutura, observabilidade, dados |
| 5 | Palco, com o nome do grupo no topo; as lâmpadas acendem-se nos arcos e no pano de fundo | integrações, APIs, parceiros |
| 6 | A roda gigante: obra nova a partir de junho, com o nome do grupo na base e no portão da entrada; o aro e os raios enchem-se de lâmpadas | um projeto que nasceu durante o ano |

- Cada diversão tem os seus lugares de lâmpada, bem espaçados; quando uma fiada enche, continuam noutra (cabem pelo
  menos 290 por diversão sem se sobreporem, e a roda leva mais de 700). Para lá disso repetem-se ligeiramente desviadas.
- As entregas do lugar 6 anteriores a junho acendem-se na roda logo que o aro fica completo, nunca no ar.
- Um lugar sem grupo fica com a diversão (o parque precisa dela), na cor neutra, sem letreiro e sem lâmpadas.
- Os letreiros usam o nome curto do grupo (`curto` em `retro.config.ts`), em maiúsculas; os nomes compridos encolhem.
  O arco da entrada mostra o ano da configuração e o último foguete do fecho desenha o ano seguinte.

### O que se vê em cada mês

Para casar as falas com a imagem. Os tempos esticam com as durações do roteiro (a coreografia foi desenhada para as
durações de `DESENHO` em `blender/parque/camara.py`).

| Cena | O que acontece |
| --- | --- |
| Abertura | Madrugada no descampado: três carrinhas chegam pela estrada, a equipa salta cá para fora e levanta o arco da entrada, com o ano; amanhece e a câmara sobe sobre o terreno |
| Janeiro | Dois geradores velhos, a deitar fumo, dão lugar a dois novos; o comboio de carga (lugar 1) e o letreiro da estação a acender; a bilheteira com cancela e placar; a roulote da comida e a bicicleta das entregas |
| Fevereiro | Abre a casa dos robôs (lugar 2): um robô sai e divide-se em seis, que vão para a bilheteira, as roulotes e os carrinhos; o comboio e o carrossel; a máquina das etiquetas; serpentinas e chapéus de Carnaval |
| Março | Sobe a torre panorâmica (lugar 4), acende-se o farol e o nome na cabine; daí em diante, as entregas do lugar 4 acendem-se na torre; a casa dos robôs ganha uma segunda sala; as caixas do comboio passam a ir por lote |
| Abril | Um comboio de robôs sai da casa e sobe à vila, onde três casas acendem um letreiro na cor do lugar 2; o cartaz grande do lugar 2, com um telemóvel; um escorrega monta-se, peça a peça, da estação até aos visitantes, e as caixas descem |
| Maio | A oficina ao lado da casa dos robôs faz robôs novos, que põem as chávenas a girar; o parque cheio, visto do alto; o malabarista à entrada; fila nos carrinhos de choque |
| Junho | A obra da roda gigante (lugar 6): base, pernas, a grua levanta o eixo, e o aro fecha-se com as entregas de junho; o nome do grupo acende-se na base; Santos Populares na praça (bandeirinhas, mesas com manjericos, fumo das sardinhas); a roda completa, com as primeiras cabines |
| Julho | Chega a roulote dos gelados; anoitece e o parque acende-se; o portão da roda, com o nome do grupo, sobe do chão e abre-se, e forma-se a fila; a roda começa a girar |
| Agosto | Noite de verão: o leitor de bilhetes à entrada da roda (verde para quase todos, vermelho de vez em quando); cartazes coloridos ao longo da fila |
| Setembro | Na roda acende-se um raio de néon por cada épico do lugar 6 (até 16; sem épicos, cinco); a barraca de prémios; fios de luz ligam a roda a todas as diversões e à vila |
| Outubro | Folhas de outono; o carrossel (lugar 3) ganha quatro cavalos novos sem parar de girar; vagonetas novas, todas iguais, no comboio; pulseiras à entrada; a roulote das castanhas |
| Novembro | Noite de chuva, com guarda-chuvas; as cabines da roda ganham as cores dos grupos; o letreiro BEM-VINDOS em néon à entrada; módulos iguais na casa dos robôs; o parque cheio, visto do alto |
| Dezembro | À noite: placar e mapa ao pé da roda; mercado de Natal à volta da praça, a árvore de luzes, e a fita cortada à entrada, com a multidão |
| Fecho | Fogo de artifício sobre o parque; a câmara sobe e o último foguete desenha o ano seguinte no céu |

Ao longo do ano: mais visitantes todos os meses (de casaco no inverno), roulotes que chegam e partem com a estação,
árvores em flor na primavera e laranja no outono, a vila com as janelas acesas à noite. A história não usa marcas de
narração (`marca`).

### Blender

```bash
npm run blender:assets                                    # uma vez: céus e texturas do Poly Haven (CC0) → blender/assets/
npm run blender:vegetacao                                 # uma vez: árvores simplificadas → blender/assets/cache/
npm run blender:construir -- --rascunho                   # só monta out/blender/retro.blend
npm run blender:fotogramas -- 1880,4583,6831 --escala 40 --amostras 8   # fotogramas soltos → out/blender/testes/
npm run blender:rascunho -- --cena m07                    # um mês, a meia resolução → out/rascunho-parque-m07.mp4
npm run blender:rascunho -- --escala 40 --amostras 8      # o vídeo todo, em rascunho
npm run blender                                           # vídeo completo, 1080p → out/retro-parque.mp4
```

Os frames de cada cena estão em `out/blender/cena.json` (`cenas[].inicio` e `fim`), depois de `npm run cena`.
Sem a cache das árvores (`npm run blender:vegetacao`), a encosta da vila fica só com relva e casas.

Quanto demora (num M1 Pro): montar a cena, uns 4 s; um fotograma solto a 30–40 % com 8 amostras, 3 a 5 s
(as noites com muitas luzes são as mais lentas); o render final, 1080p, entre 2,8 e 4,9 s por frame (o vídeo de
4,5 min tem 8100 frames: 6 a 11 horas). O render final é retomável: os frames ficam em `out/blender/frames-parque` e
nunca são reescritos (para refazer, apague a pasta).

## Música

Cada história traz a sua música em `public/audio/trilha.mp3` (instrumental, gerada com o Higgsfield, Sonilo Music,
para a duração do vídeo). Para usar outra, substitua o ficheiro: se for mais curta do que o vídeo, acaba em silêncio;
se for mais longa, desvanece no fim. `npm run roteiro:rascunho` ajusta as durações das cenas à música.

## Licença

Código sob a licença MIT (ver [LICENSE](LICENSE)). Os modelos e texturas que as histórias em Blender descarregam vêm do
Poly Haven (CC0).
