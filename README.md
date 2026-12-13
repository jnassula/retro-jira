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

```bash
npm run render                                # cidade three.js → out/retro.mp4
npm run render -- --from 900 --to 1500 --step 2   # rascunho de um trecho
npm run still -- 300,2400,6000                # fotogramas soltos → out/stills/
```

Nas histórias em Blender o render é `npm run blender` (ver o README do ramo).

## Como funciona

Tudo é função do número do frame (30 fps, 1920×1080):

1. `npm run data` lê o CSV e a configuração e grava `src/data/entregas.json`: cada entrega com a data, o grupo e o lugar.
2. `src/timeline.ts` converte as durações do roteiro em frames; `src/data.ts` agenda cada entrega dentro da cena do seu mês.
3. `src/narracao.ts` põe cada legenda por cima da sua voz e agenda o som para o render.
4. A página (React + three.js) desenha o cenário e, por cima, a camada de texto (`src/overlay/`): mês, contador,
   destaques, legendas, cartões, barra do ano e créditos.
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
| `src/city/` | A cidade three.js: planta (`layout.ts`), edifícios (`Landmarks.tsx`), andares (`Floors.tsx`), estações (`look.ts`), câmara (`camera.ts`), eventos do ano (`eventos.ts`) |
| `src/overlay/` | A camada de texto |

## Esta história: a cidade

Cada entrega é um andar que cai do céu no bairro do seu grupo, no frame em que o contador a conta. A cidade passa pelas
estações do ano (neve em janeiro, flores na primavera, folhas no outono, noite em dezembro).

| Lugar | Na cidade |
| --- | --- |
| 1 | Armazém, com camiões que circulam (mais camiões com mais entregas) |
| 2 | Torre ao centro da cidade |
| 3 | Central com chaminés e o nome do grupo na fachada |
| 4 | Data center com luzes a piscar |
| 5 | Mercado com um painel de campanhas |
| 6 | A obra nova a norte: vedação e grua em junho, portão com o nome do grupo em julho, uma bandeira por épico em setembro, inauguração com holofotes em novembro |

Em dezembro aparece uma árvore de Natal. Na cidade, a câmara de cada cena pode ser escrita no roteiro (`cam`); sem ela,
cada mês orbita o bairro com mais entregas desse mês.

## Música

Cada história traz a sua música em `public/audio/trilha.mp3` (instrumental, gerada com o Higgsfield, Sonilo Music,
para a duração do vídeo). Para usar outra, substitua o ficheiro: se for mais curta do que o vídeo, acaba em silêncio;
se for mais longa, desvanece no fim. `npm run roteiro:rascunho` ajusta as durações das cenas à música.

## Licença

Código sob a licença MIT (ver [LICENSE](LICENSE)). Os modelos e texturas que as histórias em Blender descarregam vêm do
Poly Haven (CC0).
