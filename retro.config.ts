// Configuração da retrospetiva: a única coisa a mudar, com o export do Jira e o roteiro (src/roteiro.ts).
// Este exemplo é de uma empresa fictícia (Acme) e usa data/exemplo-jira.csv.
// Depois de mudar os grupos ou os dados: `npm run data`.

import type { RetroConfig } from './src/config-tipos';

export default {
  ano: 2026,
  titulo: 'Retrospectiva',
  equipa: 'Equipa Acme Digital',
  fonte: 'Jira · projetos ACME e LOJA',
  dados: 'data/exemplo-jira.csv',

  // Um grupo por lugar da história (o README de cada história diz o que é cada lugar).
  // O lugar 6 é a obra nova, que se constrói de raiz a partir de junho: fica bem a um projeto que nasceu este ano.
  grupos: [
    {
      lugar: 1,
      nome: 'Logística',
      cor: '#D9A441',
      epicos: [/log[ií]stica/i],
      palavras: [/armaz[eé]m|transportadora|envio|recolha|etiqueta|devolu|expedi|ocorr[eê]ncia|encomendas urgentes/i],
    },
    {
      lugar: 2,
      nome: 'Assistente IA',
      curto: 'IA',
      cor: '#7C6CF2',
      epicos: [/assistente|intelig[eê]ncia artificial/i],
      palavras: [/\bIA\b|assistente|agente|LLM|chatbot|embeddings|vetorial|reclama/i],
    },
    {
      lugar: 3,
      nome: 'ERP',
      cor: '#2BB3A3',
      epicos: [/\bERP\b/i],
      palavras: [/\bERP\b|fatura|invent[aá]rio|stock|notas de cr[eé]dito|fornecedor/i],
    },
    {
      lugar: 4,
      nome: 'Infraestrutura',
      curto: 'Infra',
      cor: '#3D8BFD',
      epicos: [/infraestrutura/i],
      palavras: [/servidor|cluster|kubernetes|backup|monitoriza|observabilidade/i],
    },
    {
      lugar: 5,
      nome: 'Integrações',
      cor: '#F26D6D',
      epicos: [/integra[cç]/i],
      palavras: [/\bAPI\b|integra[cç]|pagamento|marketplace|\bCRM\b/i],
    },
    {
      lugar: 6,
      nome: 'Loja Online',
      curto: 'LOJA',
      cor: '#2FBF71',
      projetos: ['LOJA'],
    },
  ],
  grupoPorOmissao: 4,

  // Vazio: os responsáveis do Jira, por número de entregas. Acrescente quem não aparece no Jira.
  creditos: [],

  // `say` é grátis e não precisa de conta (só macOS). Para uma voz a sério, ver "Narração" no README.
  voz: { motor: 'say', voz: 'Joana' },
} satisfies RetroConfig;
