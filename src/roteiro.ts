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
  /** Câmara da cidade. Sem `cam`, a cena tem um plano automático. As outras histórias têm a câmara no Blender. */
  cam?: CamKey[];
};

export const SCENES: SceneDef[] = [
  {
    id: 'abertura',
    seconds: 18,
    highlights: [],
    narracao: [
      { texto: 'Este é o nosso 2026, contado entrega a entrega.', fala: 'Este é o nosso dois mil e vinte e seis, contado entrega a entrega.', at: 1.0 },
      { texto: 'Partimos numa viagem até aos confins do universo. Cada estrela que se acende é uma entrega fechada no Jira.', at: 9.6 },
    ],
    cards: [{ text: '{total} entregas. 1 equipa.', at: 6.7, dur: 2.9 }],
  },
  {
    id: 'm01',
    month: 0,
    seconds: 18,
    highlights: [
      { text: 'Servidores migrados para a nova cloud', keys: ['ACME-15'] },
      { text: 'Painel de encomendas em trânsito', keys: ['ACME-17'] },
      { text: 'Pagamentos com MB WAY na app', keys: ['ACME-26'] },
    ],
    narracao: [
      { texto: 'Janeiro foi de arrumar a nave: servidores novos, numa cloud nova.' },
      { texto: 'No planeta do armazém chegou o painel das encomendas, e a app passou a aceitar MB WAY.', at: 8.6 },
    ],
  },
  {
    id: 'm02',
    month: 1,
    seconds: 18,
    highlights: [
      { text: 'O assistente responde sobre encomendas, com vários agentes especializados', keys: ['ACME-35', 'ACME-48'] },
      { text: 'Recolhas do armazém sincronizadas com o ERP', keys: ['ACME-55'] },
    ],
    narracao: [
      { texto: 'Em fevereiro, o assistente deixou de voar sozinho: passou a ser uma equipa de agentes.', at: 1.5 },
      { texto: 'E as recolhas do armazém passaram a falar com o ERP.' },
    ],
  },
  {
    id: 'm03',
    month: 2,
    seconds: 18,
    highlights: [
      { text: 'Observabilidade com Grafana, alertas e OpenTelemetry', keys: ['ACME-65', 'ACME-79'] },
      { text: 'Stock e lotes no armazém', keys: ['ACME-90'] },
    ],
    narracao: [
      { texto: 'Em março instalámos um telescópio: com Grafana, alertas e OpenTelemetry, passámos a ver tudo.' },
      { texto: 'E no armazém chegaram o stock e os lotes.' },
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
      // As balizas das integrações acendem-se à frente da nave (a partir dos 10 s).
      { texto: 'Mais à frente, acendeu-se uma fila de balizas: os parceiros ganharam uma API de encomendas.', at: 10.2 },
    ],
  },
  {
    id: 'm05',
    month: 4,
    seconds: 21,
    highlights: [
      { text: 'Construtor de agentes e agentes autónomos por horário', keys: ['ACME-133', 'ACME-146'] },
      { text: 'Devoluções com recolha ao domicílio', keys: ['ACME-152'] },
    ],
    narracao: [
      { texto: 'Maio soltou a primeira frota: agentes de IA a trabalhar sozinhos, por horário.' },
      // Plano a olhar para trás: o rasto de estrelas.
      { texto: 'Atrás de nós, o rasto de estrelas não parava de crescer.', at: 10.4 },
      { texto: 'E as devoluções passaram a ser recolhidas em casa do cliente.' },
    ],
  },
  {
    id: 'm06',
    month: 5,
    seconds: 24,
    tag: 'nasce a Loja Online',
    highlights: [
      { text: 'Kickoff da Loja Online, arquitetura e base de dados do catálogo', keys: ['LOJA-7', 'LOJA-9'] },
      { text: 'Autenticação de clientes', keys: ['LOJA-13'] },
      { text: 'Assistente 2.0 em produção', keys: ['ACME-173'] },
    ],
    narracao: [
      { texto: 'Junho trouxe uma obra nova: a Loja Online, um portal construído do zero.' },
      // A primeira peça do anel chega a voar (~12 s).
      { texto: 'Peça a peça, ao ritmo das entregas: arquitetura, catálogo e contas de cliente.', at: 10.0 },
      { texto: 'Pelo caminho, o assistente chegou à versão 2.0.', fala: 'Pelo caminho, o assistente chegou à versão dois ponto zero.' },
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
      { texto: 'Em julho, a loja ganhou montra: páginas de produto, pesquisa e carrinho.', at: 0.8 },
      // O letreiro do portal acende-se (~8 s).
      { texto: 'E o portal ganhou nome: acendeu-se o letreiro.', at: 7.4 },
      { texto: 'A nave voltou a acelerar, e o catálogo chegou ao marketplace.', at: 13.4 },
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
      { texto: 'Agosto encaixou mais peças no anel: checkout em três passos, com cartão e MB WAY.' },
      { texto: 'E o assistente aprendeu a poupar: cada utilizador tem um limite de chamadas.' },
    ],
  },
  {
    id: 'm09',
    month: 8,
    seconds: 20,
    highlights: [
      { text: 'Conta de cliente com histórico, lista de desejos e avaliações', keys: ['LOJA-55', 'LOJA-56', 'LOJA-59'] },
      { text: 'Gestão de ocorrências nas entregas', keys: ['ACME-253'] },
    ],
    narracao: [
      // As luzes do anel acendem-se numa onda (~4 s).
      { texto: 'Em setembro, as luzes do portal acenderam-se pela primeira vez.', at: 1.2 },
      { texto: 'Cada cliente ganhou a sua conta, com lista de desejos e avaliações.' },
      { texto: 'E as entregas passaram a ter gestão de ocorrências.' },
    ],
  },
  {
    id: 'm10',
    month: 9,
    seconds: 20,
    highlights: [
      { text: 'Nova versão do ERP validada módulo a módulo', keys: ['ACME-268', 'ACME-279'] },
      { text: 'Cluster Kubernetes em produção e login único', keys: ['ACME-273', 'ACME-286'] },
    ],
    narracao: [
      { texto: 'Em outubro trocámos o motor em pleno voo: uma versão nova do ERP, validada módulo a módulo.' },
      // Os módulos arrumam-se numa grelha (a partir dos ~10,5 s).
      { texto: 'E a infraestrutura arrumou-se em módulos iguais, no Kubernetes, com um só login para tudo.', at: 10.6 },
    ],
  },
  {
    id: 'm11',
    month: 10,
    seconds: 21,
    tag: 'mês recorde',
    highlights: [
      { text: 'Testes de carga e migração dos clientes antigos', keys: ['LOJA-92', 'LOJA-97'] },
      { text: 'A Loja Online entra em produção a 18 de novembro', keys: ['LOJA-100'] },
      { text: 'Assistente e loja no cluster Kubernetes', keys: ['ACME-321'] },
    ],
    narracao: [
      { texto: 'Novembro foi a reta final: testes de carga e os clientes antigos migrados.' },
      { texto: 'A 18 de novembro, a Loja Online abriu as portas.', fala: 'A dezoito de novembro, a Loja Online abriu as portas.' },
      { texto: 'Sessenta e cinco entregas, a toda a velocidade. O nosso mês mais forte.' },
    ],
  },
  {
    id: 'm12',
    month: 11,
    seconds: 13,
    tag: 'em curso',
    highlights: [{ text: 'Cartões-oferta e painel de vendas da loja', keys: ['LOJA-113', 'LOJA-117'] }],
    narracao: [
      { texto: 'Em dezembro, o portal abriu-se diante da nave, com cartões-oferta e um painel de vendas.' },
      { texto: 'E dezembro ainda não acabou.' },
    ],
  },
  {
    id: 'fecho',
    seconds: 22,
    highlights: [],
    narracao: [
      { texto: 'Doze meses. Uma galáxia feita a muitas mãos.', at: 0.3 },
      // O cartão já mostra estas palavras.
      { texto: 'Obrigado, Equipa.', semLegenda: true, at: 6.95 },
      { texto: 'Que venha 2027.', fala: 'Que venha dois mil e vinte e sete.', at: 14 },
    ],
    cards: [{ text: '{ano} · {total} entregas', sub: 'Obrigado, Equipa.', at: 6.5, dur: 15.5 }],
  },
];
