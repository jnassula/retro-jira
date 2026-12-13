// Roteiro do vídeo: o que aparece e é dito em cada cena. É aqui que se conta a história do ano.
// Este é o roteiro de exemplo, para os dados fictícios de data/exemplo-jira.csv (empresa Acme).
//
// Para começar o seu: `npm run resumo` (o que aconteceu em cada mês, a partir do Jira) e
// `npm run roteiro:rascunho` (um primeiro roteiro gerado dos dados, para depois afinar à mão).
// Estrutura fixa: 'abertura', 'm01' … 'm12' (um por mês) e 'fecho'. As durações são livres.
// Tempos em segundos, relativos ao início da cena. Nos textos, {total} e {ano} são trocados pelos números.

import type { DistrictId } from './city/layout';

export type Highlight = {
  text: string;
  /** Chaves do Jira que o destaque resume (a cor do destaque é a do grupo da primeira). */
  keys: string[];
};

export type Card = {
  /** Texto principal do cartão central (com barras de cinema). */
  text: string;
  /** Linha menor por baixo, opcional. */
  sub?: string;
  at: number;
  dur: number;
};

/** Ponto de câmara da cidade (só a cidade usa `cam`): alvo (lugar, ponto XZ ou visão geral) e órbita. */
export type CamKey = {
  t: number;
  target: DistrictId | 'overview' | [number, number];
  /** distância ao alvo */
  dist?: number;
  /** ângulo em torno do eixo vertical, em radianos (0 = a sul, a olhar para norte) */
  az?: number;
  /** elevação em radianos */
  el?: number;
};

/** Uma fala da narração: o que a voz diz e a legenda mostra. */
export type Fala = {
  /** Texto da legenda (e da voz, se não houver `fala`). */
  texto: string;
  /** O que a voz diz, quando a pronúncia pede outra grafia (ex.: "dois mil e vinte e seis" em vez de "2026"). */
  fala?: string;
  /** Tom da voz, como etiqueta (ex.: "[excited]"). Só os motores ElevenLabs v3/v4 e Higgsfield a entendem. */
  tom?: string;
  /** Voz sem legenda, quando um cartão já mostra as mesmas palavras. */
  semLegenda?: boolean;
  /**
   * Quando a legenda aparece (s, relativo à cena); a voz entra 0,3 s depois.
   * Por omissão, logo a seguir à fala anterior. Se não couber até ao fim da cena, entra mais cedo.
   */
  at?: number;
  /** Nome para a cena reagir a esta fala (ver `momentoDaFala` em src/narracao.ts). */
  marca?: string;
};

export type SceneDef = {
  /** 'abertura', 'm01' … 'm12' ou 'fecho'. */
  id: string;
  seconds: number;
  /** Índice do mês (0 = janeiro). Ausente na abertura e no fecho. */
  month?: number;
  /** Etiqueta pequena ao lado do nome do mês. */
  tag?: string;
  highlights: Highlight[];
  narracao: Fala[];
  cards?: Card[];
  /** Câmara da cidade (three.js e Blender). Sem `cam`, a cena tem um plano automático. As outras histórias têm a câmara no Blender. */
  cam?: CamKey[];
};

export const SCENES: SceneDef[] = [
  {
    id: 'abertura',
    seconds: 19,
    highlights: [],
    narracao: [
      { texto: 'Este é o nosso 2026, contado entrega a entrega.', fala: 'Este é o nosso dois mil e vinte e seis, contado entrega a entrega.', at: 1.0 },
      { texto: 'Começámos com um terreno vazio. Cada andar que cai é uma entrega fechada no Jira.', at: 9.8 },
    ],
    cards: [{ text: '{total} entregas. 1 equipa.', at: 6.7, dur: 2.9 }],
    // A câmara da cidade em Blender vem daqui: cada ponto é um alvo (lugar, ponto [x, z] ou 'overview') e uma órbita.
    cam: [
      { t: 0, target: 'overview', dist: 95, az: 0.2, el: 1.05 },
      { t: 19, target: 'overview', dist: 66, az: 0.62, el: 0.62 },
    ],
  },
  {
    id: 'm01',
    month: 0,
    seconds: 17,
    highlights: [
      { text: 'Servidores migrados para a nova cloud', keys: ['ACME-15'] },
      { text: 'Painel de encomendas em trânsito', keys: ['ACME-17'] },
      { text: 'Pagamentos com MB WAY na app', keys: ['ACME-26'] },
    ],
    narracao: [
      { texto: 'Janeiro começou pelas fundações: servidores novos, numa cloud nova.' },
      { texto: 'No armazém chegou o painel das encomendas, e a app passou a aceitar MB WAY.' },
    ],
    cam: [
      { t: 1.5, target: 'lugar1', dist: 30, az: 0.75, el: 0.55 },
      { t: 17, target: 'lugar1', dist: 27, az: 0.95, el: 0.52 },
    ],
  },
  {
    id: 'm02',
    month: 1,
    seconds: 17,
    highlights: [
      { text: 'O assistente responde sobre encomendas, com vários agentes especializados', keys: ['ACME-35', 'ACME-48'] },
      { text: 'Recolhas do armazém sincronizadas com o ERP', keys: ['ACME-55'] },
    ],
    narracao: [
      { texto: 'Em fevereiro, o assistente aprendeu a responder sobre encomendas, com uma equipa de agentes.' },
      { texto: 'E as recolhas do armazém passaram a falar com o ERP.' },
    ],
    cam: [
      { t: 1.5, target: 'lugar2', dist: 28, az: 0.45, el: 0.5 },
      { t: 17, target: 'lugar2', dist: 25, az: 0.7, el: 0.46 },
    ],
  },
  {
    id: 'm03',
    month: 2,
    seconds: 17,
    highlights: [
      { text: 'Observabilidade com Grafana, alertas e OpenTelemetry', keys: ['ACME-65', 'ACME-79'] },
      { text: 'Stock e lotes no armazém', keys: ['ACME-90'] },
    ],
    narracao: [
      { texto: 'Em março, ganhámos olhos para tudo: Grafana, alertas e OpenTelemetry.' },
      { texto: 'E no armazém chegaram o stock e os lotes.' },
    ],
    cam: [
      { t: 1.5, target: 'lugar4', dist: 30, az: 0.9, el: 0.6 },
      { t: 17, target: [-8, -6], dist: 36, az: 1.05, el: 0.58 },
    ],
  },
  {
    id: 'm04',
    month: 3,
    seconds: 19,
    highlights: [
      { text: 'Assistente em piloto em 5 lojas e na app móvel', keys: ['ACME-100', 'ACME-115'] },
      { text: 'Faturação eletrónica com QR code', keys: ['ACME-121'] },
    ],
    narracao: [
      { texto: 'Abril levou o assistente às primeiras cinco lojas, e ao bolso de cada cliente, na app.' },
      { texto: 'E a faturação passou a ser eletrónica, com QR code.' },
    ],
    // Da torre (lugar 2) à central (lugar 3), a acompanhar as duas falas.
    cam: [
      { t: 1.5, target: 'lugar2', dist: 26, az: 0.35, el: 0.42 },
      { t: 9, target: 'lugar2', dist: 21, az: 0.7, el: 0.36 },
      { t: 19, target: 'lugar3', dist: 24, az: 0.95, el: 0.42 },
    ],
  },
  {
    id: 'm05',
    month: 4,
    seconds: 18,
    highlights: [
      { text: 'Construtor de agentes e agentes autónomos por horário', keys: ['ACME-133', 'ACME-146'] },
      { text: 'Devoluções com recolha ao domicílio', keys: ['ACME-152'] },
    ],
    narracao: [
      { texto: 'Maio pôs agentes de IA a trabalhar sozinhos, por horário.' },
      { texto: 'E as devoluções passaram a ser recolhidas em casa do cliente.' },
    ],
    // A cidade toda e depois o armazém (lugar 1), com mais camiões na estrada.
    cam: [
      { t: 1.5, target: 'overview', dist: 58, az: 0.9, el: 0.55 },
      { t: 8, target: 'overview', dist: 50, az: 0.7, el: 0.5 },
      { t: 18, target: 'lugar1', dist: 25, az: 0.45, el: 0.42 },
    ],
  },
  {
    id: 'm06',
    month: 5,
    seconds: 21,
    tag: 'nasce a Loja Online',
    highlights: [
      { text: 'Kickoff da Loja Online, arquitetura e base de dados do catálogo', keys: ['LOJA-7', 'LOJA-9'] },
      { text: 'Autenticação de clientes', keys: ['LOJA-13'] },
      { text: 'Assistente 2.0 em produção', keys: ['ACME-173'] },
    ],
    narracao: [
      { texto: 'Junho trouxe uma obra nova: a Loja Online.' },
      { texto: 'Primeiro, as fundações: arquitetura, catálogo e contas de cliente.' },
      { texto: 'Pelo caminho, o assistente chegou à versão 2.0.', fala: 'Pelo caminho, o assistente chegou à versão dois ponto zero.' },
    ],
    // Começa a obra do lugar 6: vedação, laje, grua e placa.
    cam: [
      { t: 1.5, target: 'lugar6', dist: 28, az: 0.6, el: 0.55 },
      { t: 21, target: 'lugar6', dist: 24, az: 0.85, el: 0.5 },
    ],
  },
  {
    id: 'm07',
    month: 6,
    seconds: 20,
    highlights: [
      { text: 'Página de produto, pesquisa com filtros e carrinho de compras', keys: ['LOJA-19', 'LOJA-21', 'LOJA-29'] },
      { text: 'Integração com o marketplace', keys: ['ACME-202'] },
    ],
    narracao: [
      { texto: 'Em julho, a obra ganhou portão, e a loja ganhou montra: páginas de produto, pesquisa e carrinho.' },
      { texto: 'E o nosso catálogo chegou ao marketplace.' },
    ],
    // O portão da obra sobe aos 3 s (src/city/eventos.ts): a câmara espera-o do lado da estrada.
    cam: [
      { t: 2.5, target: [0, 12], dist: 12, az: 2.75, el: 0.3 },
      { t: 9, target: [0, 13], dist: 15, az: 2.4, el: 0.36 },
      { t: 20, target: 'lugar6', dist: 27, az: 1.8, el: 0.52 },
    ],
  },
  {
    id: 'm08',
    month: 7,
    seconds: 18,
    highlights: [
      { text: 'Checkout em três passos, com cartão e MB WAY', keys: ['LOJA-31', 'LOJA-38'] },
      { text: 'Limite de chamadas ao LLM por utilizador', keys: ['ACME-230'] },
    ],
    narracao: [
      { texto: 'Agosto fechou o círculo: checkout em três passos, com cartão e MB WAY.' },
      { texto: 'E o assistente aprendeu a poupar: cada utilizador tem um limite de chamadas.' },
    ],
    cam: [
      { t: 1.5, target: 'lugar6', dist: 26, az: 1.3, el: 0.5 },
      { t: 18, target: 'lugar6', dist: 24, az: 0.8, el: 0.46 },
    ],
  },
  {
    id: 'm09',
    month: 8,
    seconds: 19,
    highlights: [
      { text: 'Conta de cliente com histórico, lista de desejos e avaliações', keys: ['LOJA-55', 'LOJA-56', 'LOJA-59'] },
      { text: 'Gestão de ocorrências nas entregas', keys: ['ACME-253'] },
    ],
    narracao: [
      { texto: 'Em setembro, cada cliente ganhou a sua conta, com lista de desejos e avaliações.' },
      { texto: 'Na obra, subiu uma bandeira por cada épico da loja.' },
    ],
    // As bandeiras sobem aos 2,2 s, uma por épico do lugar 6.
    cam: [
      { t: 1.5, target: 'lugar6', dist: 22, az: 0.3, el: 0.45 },
      { t: 19, target: 'lugar6', dist: 20, az: 0.65, el: 0.42 },
    ],
  },
  {
    id: 'm10',
    month: 9,
    seconds: 19,
    highlights: [
      { text: 'Nova versão do ERP validada módulo a módulo', keys: ['ACME-268', 'ACME-279'] },
      { text: 'Cluster Kubernetes em produção e login único', keys: ['ACME-273', 'ACME-286'] },
    ],
    narracao: [
      { texto: 'Outubro foi de obras por baixo do capô: uma versão nova do ERP, validada módulo a módulo.' },
      { texto: 'E a infraestrutura mudou-se para Kubernetes, com um só login para tudo.' },
    ],
    // Começa na central (lugar 3) e acaba no data center (lugar 4).
    cam: [
      { t: 1.5, target: 'lugar3', dist: 26, az: 0.9, el: 0.5 },
      { t: 9, target: 'lugar3', dist: 22, az: 1.1, el: 0.46 },
      { t: 19, target: 'lugar4', dist: 30, az: 1.3, el: 0.55 },
    ],
  },
  {
    id: 'm11',
    month: 10,
    seconds: 23,
    tag: 'mês recorde',
    highlights: [
      { text: 'Testes de carga e migração dos clientes antigos', keys: ['LOJA-92', 'LOJA-97'] },
      { text: 'A Loja Online entra em produção a 18 de novembro', keys: ['LOJA-100'] },
      { text: 'Assistente e loja no cluster Kubernetes', keys: ['ACME-321'] },
    ],
    narracao: [
      { texto: 'Novembro foi a reta final: testes de carga e os clientes antigos migrados.' },
      { texto: 'A 18 de novembro, a Loja Online abriu as portas.', fala: 'A dezoito de novembro, a Loja Online abriu as portas.' },
      { texto: 'Sessenta e cinco entregas. O nosso mês mais forte.' },
    ],
    cam: [
      { t: 1.5, target: 'lugar6', dist: 30, az: 0.55, el: 0.55 },
      { t: 23, target: 'overview', dist: 54, az: 1.6, el: 0.5 },
    ],
  },
  {
    id: 'm12',
    month: 11,
    seconds: 16,
    tag: 'em curso',
    highlights: [{ text: 'Cartões-oferta e painel de vendas da loja', keys: ['LOJA-113', 'LOJA-117'] }],
    narracao: [
      { texto: 'Dezembro trouxe cartões-oferta e um painel de vendas para a loja.' },
      { texto: 'Na praça, acendeu-se a árvore de Natal. E dezembro ainda não acabou.' },
    ],
    // A árvore de Natal, à frente da cidade.
    cam: [
      { t: 2.5, target: [0, -14], dist: 26, az: 2.7, el: 0.35 },
      { t: 16, target: [0, -10], dist: 32, az: 2.9, el: 0.42 },
    ],
  },
  {
    id: 'fecho',
    seconds: 23,
    highlights: [],
    narracao: [
      { texto: 'Doze meses. Uma cidade feita a muitas mãos.', at: 0.3 },
      // O cartão já mostra estas palavras.
      { texto: 'Obrigado, Equipa.', semLegenda: true, at: 6.95 },
      { texto: 'Que venha 2027.', fala: 'Que venha dois mil e vinte e sete.', at: 14 },
    ],
    cards: [{ text: '{ano} · {total} entregas', sub: 'Obrigado, Equipa.', at: 6.5, dur: 16.5 }],
    cam: [
      { t: 3, target: 'overview', dist: 60, az: 2.2, el: 0.5 },
      { t: 23, target: 'overview', dist: 90, az: 0.9, el: 0.85 },
    ],
  },
];
