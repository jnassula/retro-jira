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
e os **grupos**. Cada história tem seis **lugares** (na cidade: armazém, torre, central, data center, mercado e a obra
nova); cada grupo vive num lugar e tem um nome e uma cor. As regras dizem que issues vão para cada grupo: por projeto,
por épico (chave ou nome), por etiqueta, por componente ou por palavras no título.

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

Nesta história o cenário é renderizado no **Blender** (EEVEE) e a camada de texto (mês, contador, destaques, legendas,
cartões, créditos) sai da página, por cima, com fundo transparente; o ffmpeg junta as duas e o som:

```bash
npm run blender:fotogramas -- 2540,4380 --escala 40   # fotogramas soltos → out/blender/testes/
npm run blender:rascunho -- --cena m04                # rascunho de um mês, a meia resolução → out/rascunho-universo-m04.mp4
npm run blender                                       # vídeo completo → out/retro-universo.mp4 (horas; retomável)
```

Precisa do Blender 5. Ver "Esta história", mais abaixo: o que se vê em cada mês e quanto tempo demora.
`npm run dev` continua a servir para ver o texto e os tempos no browser (com a cidade three.js por baixo, não a viagem).

## Como funciona

Tudo é função do número do frame (30 fps, 1920×1080):

1. `npm run data` lê o CSV e a configuração e grava `src/data/entregas.json`: cada entrega com a data, o grupo e o lugar.
2. `src/timeline.ts` converte as durações do roteiro em frames; `src/data.ts` agenda cada entrega dentro da cena do seu mês.
3. `src/narracao.ts` põe cada legenda por cima da sua voz e agenda o som para o render.
4. A página (React) desenha a camada de texto (`src/overlay/`): mês, contador, destaques, legendas, cartões, barra do
   ano e créditos. Nesta história o cenário vem do Blender: `npm run cena` grava `out/blender/cena.json` (cenas,
   entregas com o frame de cada uma, lugares) e `blender/construir.py` monta a viagem, toda animada.
5. O Blender renderiza o cenário, o Puppeteer captura a camada de texto frame a frame (fundo transparente) e o ffmpeg
   junta as duas imagens, a música e a narração (a música baixa ~10 dB enquanto a voz fala e desvanece no fim).

| Ficheiro | O quê |
| --- | --- |
| `retro.config.ts` | Ano, equipa, grupos e regras, créditos, voz |
| `src/roteiro.ts` | Cenas, durações, destaques, narração, cartões (e a câmara, na cidade) |
| `scripts/build-data.mjs` | Importa o CSV do Jira |
| `scripts/resumo.mjs`, `scripts/roteiro-rascunho.mjs` | Resumo do ano e primeiro roteiro |
| `scripts/narracao.mjs` | Narração (say, ElevenLabs, Higgsfield) |
| `scripts/render.mjs`, `scripts/video-comum.mjs` | Render e mistura do som |
| `src/city/` | A cidade three.js: planta (`layout.ts`), edifícios (`Landmarks.tsx`), andares (`Floors.tsx`), estações (`look.ts`), câmara (`camera.ts`), eventos do ano (`eventos.ts`) |
| `src/overlay/` | A camada de texto |
| `src/blender/exportar.ts`, `scripts/exportar-cena.mjs` | `npm run cena` → `out/blender/cena.json`: cenas, entregas (com o frame de cada uma), lugares, momentos |
| `scripts/render-blender.mjs` | Monta a cena no Blender, renderiza, junta a camada de texto e o som |
| `blender/construir.py` | Monta a viagem a partir do `cena.json` e grava `out/blender/retro.blend`; tem as durações para que cada cena foi desenhada (`DESENHO`) |
| `blender/espaco/rota.py` | Rota da nave: um braço de espiral, com a velocidade de cada mês a seguir as entregas desse mês; posição e orientação por frame |
| `blender/espaco/mundo.py` | Céu estrelado e Via Láctea, sol por cena, disco do sol, brilho (bloom) |
| `blender/espaco/nave.py` | A nave (~42 m): casco com painéis, asas, três motores com chama, cabine, vigias, luzes de navegação |
| `blender/espaco/estrelas.py` | Uma estrela por entrega (geometry nodes: frame em que acende e cor do grupo) e a poeira que dá a noção de velocidade |
| `blender/espaco/lugares.py` | A Terra (abertura), o planeta-armazém do lugar 1 (janeiro), a nebulosa do lugar 2 (fevereiro a maio) |
| `blender/espaco/portal.py` | O portal estelar do lugar 6: segmentos ao ritmo das entregas, letreiro (julho), luzes (setembro), luz no centro (dezembro) que a nave atravessa no fecho |
| `blender/espaco/meses.py` | Cargueiros, naves pequenas, estação-observatório, balizas, planeta dos anéis, troca do motor, módulos, riscas do mês recorde |
| `blender/espaco/galaxia.py` | Fecho: braços e núcleo da galáxia à volta da rota; as estrelas das entregas crescem para se verem de longe |
| `blender/espaco/camara.py` | Planos de câmara por cena, em vários referenciais (a nave, o anel, a nave parada num instante, o mundo) |

## Esta história: viagem aos confins do universo

Uma nave atravessa o espaço ao longo do ano, da órbita da Terra até aos confins. Cada entrega acende uma estrela
junto à nave, na cor do seu grupo, no frame em que o contador do ecrã a conta. A nave acelera quando a equipa
acelera: a velocidade de cada mês segue as entregas desse mês. No fecho, a câmara recua e as estrelas que ficaram pelo
caminho desenham o braço de uma galáxia. Tudo é procedimental (nave, planetas, nebulosa, estrelas), sem modelos nem
texturas descarregados.

| Lugar | Nesta história | Fica bem a… |
| --- | --- | --- |
| 1 | Planeta-armazém, com cargueiros em órbita (janeiro); mais cargueiros com mais entregas do lugar no ano | logística, operações, armazém |
| 2 | Nebulosa (fevereiro a maio, mais brilhante em abril); uma luz que se divide em seis naves pequenas (fevereiro); a frota que parte sozinha (maio) | IA, automação, um produto com "agentes" |
| 3 | Planeta dos anéis (setembro e outubro); a chama do motor novo, depois da troca em pleno voo, fica da cor deste grupo | ERP, um sistema central, uma migração grande |
| 4 | Estação-observatório que abre a cúpula e ergue um telescópio (março); módulos iguais que se arrumam numa grelha (outubro) | infraestrutura, plataforma, observabilidade |
| 5 | Uma fila de balizas que se acendem à frente da nave, cada uma ligada à anterior por um raio de luz (abril) | integrações, parceiros, APIs |
| 6 | O portal estelar, um anel construído do zero a partir de junho, com o nome curto do grupo num letreiro | um projeto que nasceu durante o ano |

As cores dos planetas, da nebulosa, das balizas, dos módulos e do portal são as dos grupos. Um lugar sem grupo fica
com uma cor de omissão e sem nome; só o portal tem letreiro.

O portal: o primeiro segmento, o de baixo, chega em junho; os outros 23 chegam ao ritmo das entregas do lugar 6
(cada um quando o contador conta a entrega que o completa), alternando os lados. As entregas do lugar 6 de antes de
junho trazem os seus segmentos logo que a obra começa. Sem entregas no lugar 6, o anel faz-se ao ritmo de um
calendário, até ao fim de novembro.

**O que se vê em cada mês** (para casar as falas com a imagem; os tempos são de quando a cena tem a duração do
roteiro de exemplo e esticam ou encolhem com ela):

| Cena | O que se vê |
| --- | --- |
| `abertura` | A nave em órbita da Terra, ao nascer do sol; os motores acendem-se a meio da cena e a viagem começa |
| `m01` | A nave sai da Terra; depois, o planeta-armazém do lugar 1, com os cargueiros em órbita |
| `m02` | Uma luz na cor do lugar 2 divide-se em seis naves pequenas, que voam em formação ao lado da nave, dentro da nebulosa |
| `m03` | A estação-observatório do lugar 4 abre a cúpula e ergue o telescópio; a nave passa por ela |
| `m04` | A nebulosa no seu brilho máximo; a partir dos ~10 s, as balizas do lugar 5 acendem-se uma a uma à frente da nave |
| `m05` | A nave solta nove naves pequenas que partem sozinhas; depois, vista de frente, o rasto de estrelas que fica para trás |
| `m06` | O contorno do portal aparece ao lado da nave; o primeiro segmento chega a voar (~12 s); a nave e o anel em formação |
| `m07` | O anel a crescer; no segmento de baixo aparece e acende-se o letreiro com o nome curto do lugar 6 (~8 s); a nave acelera |
| `m08` | O anel de frente, com os segmentos a chegar e a encaixar |
| `m09` | As luzes do anel acendem-se pela primeira vez, numa onda a partir de baixo (~4 s) |
| `m10` | A nave troca o motor do centro em pleno voo (3 a 7 s), com o planeta dos anéis ao fundo; depois, os módulos do lugar 4 arrumam-se numa grelha (~11 s) |
| `m11` | Planos largos da nave e do anel, quase completo |
| `m12` | O anel para à frente da nave, na rota, e abre-se com uma luz em espiral no centro |
| `fecho` | A nave atravessa o portal (~2 s); a câmara recua até se ver a galáxia do ano |

No **mês recorde** (o de mais entregas; no exemplo, novembro) a poeira estica-se em riscas de velocidade.
Esta história não usa marcas de narração (`marca`): os acontecimentos têm tempos fixos dentro de cada cena.
O painel de destaques cobre o terço direito do ecrã até ~58% da altura e a legenda fica em baixo, ao centro:
os planos mantêm a ação à esquerda ou em baixo.

### Render no Blender

Precisa do Blender 5 (testado no 5.3), em `/Applications/Blender.app` ou na variável `BLENDER`. Esta história não
precisa de `npm run blender:assets` nem de `npm run blender:vegetacao` (não usa texturas nem árvores).

```bash
npm run blender:construir -- --rascunho        # só monta out/blender/retro.blend (~5 s)
npm run blender:fotogramas -- 2540,4380,6510 --escala 40 --amostras 8   # fotogramas soltos → out/blender/testes/
npm run blender:rascunho -- --cena m07         # rascunho de um mês, a meia resolução → out/rascunho-universo-m07.mp4
npm run blender:rascunho -- --from 4080 --to 4680
npm run blender                                # vídeo completo, 1920×1080 → out/retro-universo.mp4 (retomável)
```

Os números dos frames dependem das durações do roteiro: `npm run cena` grava em `out/blender/cena.json` onde começa
e acaba cada cena. Tempos medidos num Mac com Apple Silicon: montar a cena demora ~5 s; um fotograma a 40% com 8
amostras ~1 s, a 50% com 16 amostras (o rascunho) 1 a 2,5 s. O render final a 1080p desta viagem andou nos 2,8 s por
frame num M1 Pro (~6 h 40 min para 4 min 30 s de vídeo). O render nunca reescreve um frame que já existe em
`out/blender/frames-universo`: se parar, volte a correr e continua; para refazer, apague a pasta.

Para mudar a coreografia: os acontecimentos estão em `blender/espaco/meses.py`, `lugares.py` e `portal.py`, e os planos
de câmara em `blender/espaco/camara.py`, sempre em segundos da coreografia de cada cena (`DESENHO`, em
`blender/construir.py`).

## Música

Cada história traz a sua música em `public/audio/trilha.mp3` (instrumental, gerada com o Higgsfield, Sonilo Music,
para a duração do vídeo). Para usar outra, substitua o ficheiro: se for mais curta do que o vídeo, acaba em silêncio;
se for mais longa, desvanece no fim. `npm run roteiro:rascunho` ajusta as durações das cenas à música.

## Licença

Código sob a licença MIT (ver [LICENSE](LICENSE)). Os modelos e texturas que as histórias em Blender descarregam vêm do
Poly Haven (CC0).
