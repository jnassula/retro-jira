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
e os **grupos**. Cada história tem seis **lugares** (no porto: armazém, doca automática, grua principal, torre de
controlo, torre de rádio e o terminal novo); cada grupo vive num lugar e tem um nome e uma cor. As regras dizem que
issues vão para cada grupo: por projeto, por épico (chave ou nome), por etiqueta, por componente ou por palavras no
título.

```ts
{ lugar: 6, nome: 'Loja Online', curto: 'LOJA', cor: '#2FBF71', projetos: ['LOJA'] },
{ lugar: 2, nome: 'Assistente IA', curto: 'IA', cor: '#7C6CF2', epicos: [/assistente/i], palavras: [/\bIA\b|agente/i] },
```

O lugar 6 é especial em todas as histórias: é uma obra que se constrói de raiz a partir de junho (na cidade, um bairro
novo; no parque, a roda gigante; no porto, um terminal de contentores). Fica bem a um projeto que nasceu durante o ano.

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
npm run blender:assets                       # uma vez: céus, texturas e modelos do Poly Haven (CC0) → blender/assets/
npm run blender:vegetacao                    # uma vez: árvores simplificadas → blender/assets/cache/vegetacao.blend
npm run blender:fotogramas -- 2220,3429      # fotogramas soltos → out/blender/testes/ (rápido)
npm run blender:rascunho -- --cena m07       # rascunho de um mês, a meia resolução
npm run blender                              # vídeo completo → out/retro-porto.mp4 (horas; retomável)
```

Mais opções e quanto tempo demora em [Esta história](#esta-história-o-porto-da-equipa).

## Como funciona

Tudo é função do número do frame (30 fps, 1920×1080):

1. `npm run data` lê o CSV e a configuração e grava `src/data/entregas.json`: cada entrega com a data, o grupo e o lugar.
2. `src/timeline.ts` converte as durações do roteiro em frames; `src/data.ts` agenda cada entrega dentro da cena do seu mês.
3. `src/narracao.ts` põe cada legenda por cima da sua voz e agenda o som para o render.
4. A página (React + three.js) desenha o cenário e, por cima, a camada de texto (`src/overlay/`): mês, contador,
   destaques, legendas, cartões, barra do ano e créditos. Nesta história o cenário sai do Blender: `npm run cena`
   grava `out/blender/cena.json`, `blender/construir.py` monta o porto, o Blender renderiza os frames e a página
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
| `blender/construir.py` | Monta o porto a partir do `cena.json` e grava `out/blender/retro.blend` |
| `blender/porto/layout.py` | Planta do porto e as durações para que a coreografia foi desenhada (`DESENHO`); os pátios de cada lugar (baias × filas × camadas) e em que lugar do pátio fica cada entrega; quando abre a obra do lugar 6 |
| `blender/porto/ceu.py` | Céu de cada mês (madrugada de nevoeiro na abertura, meio-dia de abril, fim de tarde dos Santos, outono, chuva à noite em novembro, Natal) e valores globais (noite, chuva, natal, outono…) |
| `blender/porto/terreno.py` | Mar, cais, molhe e farol, a vila na encosta (janelas que se acendem à noite), estradas, linha do comboio, postes, vedação da obra, pontões |
| `blender/porto/vegetacao.py` | Árvores da encosta (a cache de `npm run blender:vegetacao`), com as estações |
| `blender/porto/contentores.py` | Um contentor por entrega (geometry nodes de `comum/entregas.py`), na cor do grupo; com o pátio cheio, o de cima encolhe e sai; gruas de pórtico, a grua principal e as gruas-torre, animadas a ir buscar e a pousar cada contentor |
| `blender/porto/marcos.py` | Armazém (letreiro; cresce em outubro), torre de controlo, torre de rádio, oficina dos robôs, painel de partidas, pórtico de leitura, ecrã do terminal, tapete rolante |
| `blender/porto/navios.py` | Porta-contentores com horário (chegam e partem), rebocadores, traineiras, veleiros, a regata de julho, a barcaça da grua nova, o navio do ano seguinte |
| `blender/porto/eventos.py` | Troca da grua principal (outubro), obra do lugar 6 (bate-estacas, gruas-torre, letreiro que sobe com o terminal), Santos Populares, Natal, chuva, comboio, luzes da noite |
| `blender/porto/vida.py` | Camiões e robôs em circuito, gente a trabalhar e a conversar, carrinhas do terminal, festa de dezembro, gaivotas |
| `blender/porto/camara.py` | Planos de câmara de cada cena (`t` em segundos de desenho, posição, alvo, lente, cortes) |
| `blender/comum/base.py` | Contexto da construção (cenas, lugares, entregas, `F(cena, s)` que estica os tempos) e definições do render |
| `blender/comum/geo.py`, `mover.py`, `gente.py` | Malhas procedimentais e materiais; trajetos, circuitos e visibilidade; pessoas simples |
| `blender/comum/ceu.py`, `camara.py` | Céu real (HDRI) por cena e composição; câmara por planos, com cortes |
| `blender/comum/entregas.py` | Geometry nodes: uma peça por entrega que desce e pousa no seu frame |
| `blender/rc/util.py`, `mundo.py` | Utilitários do Blender (materiais, animação, texto) e o mundo com os céus |
| `blender/testes.py`, `blender/ajustar.py`, `blender/preparar_vegetacao.py` | Fotogramas soltos, ajustes do render, cache das árvores |

## Esta história: o porto da equipa

Um porto de contentores que cresce ao longo do ano. Começa com o cais quase vazio numa madrugada de nevoeiro e acaba
cheio de pilhas de contentores, gruas, navios, camiões, robôs e gente. Cada entrega é um contentor na cor do seu grupo
que uma grua vai buscar e pousa no pátio do seu lugar, no frame em que o contador a conta. A partir de junho, as
entregas do lugar 6 são módulos de um terminal novo, que as gruas-torre empilham andar a andar.

| Lugar | No porto | Fica bem a |
| --- | --- | --- |
| 1 | Armazém com o nome do grupo na fachada, pátio com dois pórticos e o vaivém de camiões | logística, operações, encomendas |
| 2 | Doca automática: pórticos sem cabine, robôs que levam os contentores e, a partir de maio, a oficina dos robôs com o nome do grupo | IA, automação, um produto que cresce |
| 3 | A grua principal do cais, por cima dos navios, com o nome do grupo na lança; em outubro é trocada por uma maior | ERP, sistema central, faturação |
| 4 | Torre de controlo, construída em março, com ecrãs, e o pátio ao lado | infraestrutura, observabilidade, dados |
| 5 | Torre de rádio e o tapete rolante junto à marina, na cor do grupo | integrações, APIs, parceiros |
| 6 | O terminal novo, a leste: obra a partir de junho, com gruas-torre e o letreiro com o nome do grupo, que sobe com os andares | um projeto que nasceu durante o ano |

- Os pátios são finitos. Com muitas entregas, um pátio ganha filas para trás e sobe até 6 camadas (7 no terminal).
  Se ainda assim não couberem, o contentor de cima encolhe e sai quando a grua traz o novo, e o pátio fica cheio sem
  nada sobreposto.
- As entregas do lugar 6 anteriores a junho aparecem no terminal logo que a obra abre, de rajada.
- Um lugar sem grupo fica com o edifício e a grua (o porto precisa deles), sem letreiro e sem contentores; a grua
  vagueia devagar no meio do pátio vazio.
- Os letreiros usam o nome curto do grupo (`curto` em `retro.config.ts`), em maiúsculas; os nomes compridos encolhem.
  O painel de partidas tem uma linha por épico do lugar 6 (entre 3 e 7).

### O que se vê em cada mês

Para casar as falas com a imagem. Os tempos esticam com as durações do roteiro (a coreografia foi desenhada para as
durações de `DESENHO` em `blender/porto/layout.py`). O texto da página cobre o terço direito do ecrã, de cima até
pouco mais de meio, e por isso os planos deixam o assunto à esquerda ou em baixo.

| Cena | O que acontece |
| --- | --- |
| Abertura | Madrugada de nevoeiro: o farol no molhe e a vila na encosta. O nevoeiro levanta e o primeiro navio entra no porto vazio, com o rebocador |
| Janeiro | Manhã de inverno. A grua principal e a doca automática começam a descarregar o navio; acende-se o letreiro do armazém (lugar 1) |
| Fevereiro | Os robôs da doca automática (lugar 2): um passa a seis. Começa o vaivém de camiões entre o armazém e a grua principal |
| Março | A torre de controlo (lugar 4) sobe e acendem-se os ecrãs; os pátios do meio do porto, vistos do alto |
| Abril | O primeiro navio parte carregado, com o rebocador; junto à marina, o tapete rolante liga-se e as caixas seguem para a carrinha; o pátio da torre de controlo |
| Maio | A porta da oficina dos robôs abre-se e saem robôs novos; chega o segundo navio; a doca automática com o dobro dos robôs |
| Junho | Fim de tarde. Abre a obra do lugar 6: vedação, bate-estacas e três gruas-torre a subir; os primeiros módulos do terminal e o letreiro; bandeirinhas dos Santos Populares no cais |
| Julho | A regata: os veleiros saem da marina e passam à frente do navio; as gruas-torre levantam o terminal; o porto inteiro, a acelerar |
| Agosto | O terminal ganha forma; o segundo navio parte e chega o terceiro; à entrada do terminal, o pórtico de leitura dos camiões (verde, e vermelho às vezes) |
| Setembro | O painel de partidas, com uma linha por épico do lugar 6, que ganha a cor do grupo; o comboio de contentores passa e o terminal enche-se |
| Outubro | Outono. Uma barcaça traz a grua principal nova, que sobe para o cais e substitui a velha sem parar o porto; o armazém cresce para trás, módulo a módulo |
| Novembro | Turno da noite, à chuva: o terminal iluminado a crescer depressa; o quarto navio e o comboio; o porto inteiro, visto do mar |
| Dezembro | Noite de Natal: luzes no terminal, nas gruas-torre e no navio, uma árvore de luzes no cais; o ecrã grande do terminal e as primeiras carrinhas a sair; festa à porta do terminal |
| Fecho | A câmara sobe sobre o porto iluminado; entra o navio do ano seguinte, com o ano no casco |

Ao longo do ano: mais camiões, robôs e gente todos os meses, navios ao longe, traineiras, gaivotas, e a vila e as
árvores da encosta a passar pelas estações. A história não usa marcas de narração (`marca`).

### Blender

```bash
npm run blender:assets                                    # uma vez: céus, texturas e modelos do Poly Haven (CC0) → blender/assets/
npm run blender:vegetacao                                 # uma vez: árvores simplificadas → blender/assets/cache/vegetacao.blend
npm run blender:construir -- --rascunho                   # só monta out/blender/retro.blend
npm run blender:fotogramas -- 2220,3429,6381 --escala 30 --amostras 8   # fotogramas soltos → out/blender/testes/
npm run blender:rascunho -- --cena m07                    # um mês, a meia resolução → out/rascunho-porto-m07.mp4
npm run blender:rascunho -- --escala 40 --amostras 8      # o vídeo todo, em rascunho
npm run blender                                           # vídeo completo, 1080p → out/retro-porto.mp4
```

Os frames de cada cena estão em `out/blender/cena.json` (`cenas[].inicio` e `fim`), depois de `npm run cena`.

Quanto demora (num M1 Pro): montar a cena, uns 5 s (com 1350 entregas também); um fotograma solto a 30 % com
8 amostras, 2 a 3,5 s (as noites de chuva são as mais pesadas, e o primeiro demora mais, a compilar os materiais);
o rascunho a 30 % com 8 amostras, ~3,7 s por frame (um mês de 20 s, perto de 40 minutos); o render final, 1080p,
entre 2,8 e 4,9 s por frame (o vídeo de 4,5 min tem 8100 frames: 6 a 11 horas). O render final
é retomável: os frames ficam em `out/blender/frames-porto` e nunca são reescritos (para refazer, apague a pasta).
Mudou só o texto de uma fala? `npm run blender -- --so-juntar` refaz a camada de texto e o som sem voltar a renderizar
o porto.

## Música

Cada história traz a sua música em `public/audio/trilha.mp3` (instrumental, gerada com o Higgsfield, Sonilo Music,
para a duração do vídeo). Para usar outra, substitua o ficheiro: se for mais curta do que o vídeo, acaba em silêncio;
se for mais longa, desvanece no fim. `npm run roteiro:rascunho` ajusta as durações das cenas à música.

## Licença

Código sob a licença MIT (ver [LICENSE](LICENSE)). Os modelos e texturas que as histórias em Blender descarregam vêm do
Poly Haven (CC0).
