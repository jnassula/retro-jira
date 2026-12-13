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

Nesta história o cenário sai do Blender e o texto da página por cima (ver "Esta história" mais abaixo):

```bash
npm run blender:assets                                   # uma vez: céus, texturas e modelos do Poly Haven
npm run blender:vegetacao                                # uma vez: árvores simplificadas
npm run blender:fotogramas -- 900,3935,6330 --escala 40  # fotogramas soltos → out/blender/testes/
npm run blender:rascunho -- --cena m07                   # rascunho de um mês, a meia resolução
npm run blender                                          # vídeo completo → out/retro-blender.mp4 (horas; retomável)
```

`npm run render` continua a fazer a versão three.js da mesma cidade (`out/retro.mp4`), em minutos.

## Como funciona

Tudo é função do número do frame (30 fps, 1920×1080):

1. `npm run data` lê o CSV e a configuração e grava `src/data/entregas.json`: cada entrega com a data, o grupo e o lugar.
2. `src/timeline.ts` converte as durações do roteiro em frames; `src/data.ts` agenda cada entrega dentro da cena do seu mês.
3. `src/narracao.ts` põe cada legenda por cima da sua voz e agenda o som para o render.
4. A página (React + three.js) desenha o cenário e, por cima, a camada de texto (`src/overlay/`): mês, contador,
   destaques, legendas, cartões, barra do ano e créditos.
5. O render abre a página no Puppeteer, captura frame a frame e o ffmpeg junta a imagem, a música e a narração
   (a música baixa ~10 dB enquanto a voz fala e desvanece no fim).

Nesta história, o cenário do vídeo final sai do Blender: `npm run cena` exporta para um JSON tudo o que a cidade
three.js calcula (andares, eventos, câmara), `blender/construir.py` monta a cidade e o Blender renderiza-a; a página
dá só a camada de texto, com fundo transparente, e o ffmpeg põe-na por cima.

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
| `src/blender/exportar.ts`, `src/blender/cidade.ts`, `scripts/exportar-cena.mjs` | `npm run cena`: grava `out/blender/cena.json` com as cenas, os lugares (nome, cor, lotes), cada andar (onde e quando cai), as árvores, os eventos do ano e a câmara frame a frame, tudo calculado pela mesma lógica de `src/city/` |
| `scripts/render-blender.mjs` | Monta, renderiza no Blender, captura a camada de texto e junta tudo com o ffmpeg |
| `blender/construir.py` | Monta a cidade a partir do `cena.json` e grava `out/blender/retro.blend`, com tudo animado |
| `blender/rc/mundo.py` | Céu (HDRI) de cada mês e transições, sol, exposição, noite, neblina ao longe; grupo `Controlo` (noite, neve, outono…) que os materiais leem |
| `blender/rc/chao.py` | Relva, estradas, passeios, praças, árvores (com estações) e candeeiros |
| `blender/rc/predios.py` | Andares: a arquitetura de cada lugar (com a cor do grupo), vidro, janelas acesas à noite, queda e assentamento |
| `blender/rc/marcos.py` | Torre, armazém e camiões, central, data center, mercado, obra do lugar 6 (vedação, grua, portão, bandeiras, holofotes), placas, árvore de Natal |
| `blender/rc/clima.py` | Neve e folhas a cair |
| `blender/rc/camara.py` | Câmara (a do roteiro) e profundidade de campo |
| `blender/rc/util.py`, `blender/testes.py`, `blender/ajustar.py`, `blender/preparar_vegetacao.py` | Utilitários, fotogramas soltos, ajustes do render, cache das árvores |

## Esta história: a cidade, no Blender

A mesma cidade do ramo `main`, mas renderizada no **Blender** (EEVEE): céus reais por mês, texturas e árvores do
Poly Haven, vidro, sombras, neve e folhas a cair. Cada entrega é um andar que cai do céu no bairro do seu grupo, no
frame em que o contador a conta, e cada prédio ganha uma cobertura que sobe com o último andar. A cidade passa
pelas estações (neve em janeiro, primavera, folhas no outono, noite em dezembro). Os cartões, legendas e créditos
saem da página React, por cima, com fundo transparente.

Toda a lógica (planta, quando cai cada andar, eventos do ano, câmara) vive no TypeScript (`src/city/`) e é a mesma
da pré-visualização: `npm run dev` mostra a cidade three.js com os mesmos tempos e a mesma câmara, e é a forma
rápida de afinar o roteiro antes de renderizar no Blender.

| Lugar | Na cidade | Fica bem a |
| --- | --- | --- |
| 1 | Armazém com o nome curto do grupo na fachada; camiões que circulam à volta (mais um a cada 22 entregas, até 5); prédios de tijolo | Logística, operações, encomendas |
| 2 | Torre de vidro ao centro, com uma coroa e uma faixa de luz da cor do grupo; prédios de vidro | O produto principal ou a equipa maior |
| 3 | Central com duas chaminés a deitar vapor e o nome curto do grupo na fachada; prédios de azulejo | Sistemas de base: ERP, faturação, backoffice |
| 4 | Data center com painéis de luzes a piscar; prédios de betão com faixas de janelas | Infraestrutura, DevOps, segurança |
| 5 | Mercado com três bancas com toldos e um painel que muda de cor; prédios brancos com varandas | Integrações, marketing, parceiros |
| 6 | A obra nova, que começa em junho num terreno vazio; prédios de vidro | Um projeto que nasceu durante o ano |

Cada lugar com grupo tem uma placa com o nome do grupo; um lugar sem grupo fica sem placa e sem letreiros.
As cores dos edifícios, toldos, bandeiras e painéis são as dos grupos.

O que se vê em cada cena, com a câmara do roteiro de exemplo (os tempos dos eventos estão em
`src/city/eventos.ts`, em segundos dentro da cena):

| Cena | O que se vê |
| --- | --- |
| `abertura` | Fim de tarde de inverno, tudo coberto de neve: a cidade vista do alto, só com os edifícios-ícone e as praças vazias; a câmara desce devagar |
| `m01` | Manhã de neve a cair, sol baixo e sombras compridas. Os primeiros andares caem em todos os bairros; a câmara fica no armazém (lugar 1) e nos camiões |
| `m02` | A neve começa a derreter. A câmara roda à volta da torre (lugar 2) |
| `m03` | Primavera, sem neve. Do data center (lugar 4) para o centro da cidade, com a torre à frente |
| `m04` | Meio-dia. Da torre (lugar 2) até à central (lugar 3), com o vapor das chaminés |
| `m05` | Céu com nuvens. A cidade toda, vista do alto, e depois o armazém (lugar 1), com mais camiões na estrada |
| `m06` | Começa a obra do lugar 6 (1,6 s): sobe a vedação laranja e branca, a laje e a grua; aos 3 s aparece a placa com o nome do grupo. Os primeiros andares da obra caem logo a seguir (os de entregas anteriores a junho caem em cascata quando a laje assenta) |
| `m07` | Aos 3 s, o portão da obra, com o nome curto do grupo, sobe do chão; a câmara espera-o do lado da estrada e depois afasta-se para a obra a crescer |
| `m08` | Tarde. A câmara roda à volta da obra, já cheia de prédios |
| `m09` | Fim de tarde, primeiras cores de outono. Aos 2,2 s sobem as bandeiras à volta da obra, uma por épico do lugar 6 (até 7), com o nome do épico |
| `m10` | Outono pleno, folhas a cair. Da central (lugar 3) ao data center (lugar 4) |
| `m11` | Pôr do sol. Aos 4 s, a inauguração: os holofotes acendem-se e as janelas da obra iluminam-se; aos 5 s a grua sai e a vedação desce. A câmara afasta-se para a cidade toda |
| `m12` | Noite e neve. Aos 0,6 s acende-se a árvore de Natal no parque a norte da torre, que fica à frente da cidade |
| `fecho` | Noite, janelas acesas, candeeiros. A câmara sobe e afasta-se até ver a cidade inteira |

### A câmara

Nesta história a câmara vem do roteiro: cada cena tem uma lista `cam` de pontos `{ t, target, dist, az, el }`
(segundos dentro da cena; alvo `'lugar1'` … `'lugar6'`, `'overview'` ou um ponto `[x, z]` da planta; distância;
ângulo à volta, com 0 = a câmara a sul, a olhar para norte; elevação em radianos). A câmara passa suavemente de um
ponto ao seguinte, também entre cenas. Uma cena sem `cam` ganha um plano automático (o bairro com mais entregas desse
mês; em junho, a obra). O texto da página cobre o terço direito do ecrã, de cima até pouco mais de meio: deixe o
que interessa ao centro, à esquerda ou em baixo. Afine com `npm run dev` e confirme com `npm run blender:fotogramas`.

### Render no Blender

Precisa do Blender 5 (testado no 5.3) em `/Applications/Blender.app`, ou da variável `BLENDER` com o caminho.

```bash
npm run blender:assets       # uma vez: céus, texturas e modelos do Poly Haven (CC0, ~2,4 GB) → blender/assets/
npm run blender:vegetacao    # uma vez: árvores simplificadas → blender/assets/cache/vegetacao.blend

npm run blender:construir                                 # só monta out/blender/retro.blend (~5 s)
npm run blender:fotogramas -- 900,3935,6330 --escala 40   # fotogramas soltos → out/blender/testes/
npm run blender:rascunho -- --cena m07                    # rascunho de um mês, a meia resolução
npm run blender:rascunho -- --from 3840 --to 4100         # rascunho de um trecho (frames)
npm run blender                                           # vídeo completo → out/retro-blender.mp4
```

Quanto demora, num MacBook M1 Pro: a montagem leva ~5 s (exportar a cena e montar no Blender); um fotograma solto
a 30–40% com 8 amostras ~1,5–3 s (o primeiro demora mais, a compilar os materiais); o rascunho a meia resolução
~3 s por frame; o render final a 1080p com 24 amostras ~4,9 s por frame, ou seja ~11 horas para os 4 min 26 s do
exemplo (as árvores são o que mais pesa). O render final é retomável: não reescreve os frames feitos, por isso pode
pará-lo e voltar a correr o mesmo comando. Mudou só o texto de uma fala? `npm run blender -- --so-juntar` refaz a
camada de texto e o som sem voltar a renderizar a cidade.

## Música

Cada história traz a sua música em `public/audio/trilha.mp3` (instrumental, gerada com o Higgsfield, Sonilo Music,
para a duração do vídeo). Para usar outra, substitua o ficheiro: se for mais curta do que o vídeo, acaba em silêncio;
se for mais longa, desvanece no fim. `npm run roteiro:rascunho` ajusta as durações das cenas à música.

## Licença

Código sob a licença MIT (ver [LICENSE](LICENSE)). Os modelos e texturas que as histórias em Blender descarregam vêm do
Poly Haven (CC0).
