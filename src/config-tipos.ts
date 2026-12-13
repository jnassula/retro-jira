// Tipos da configuração (retro.config.ts, na raiz do projeto). Este ficheiro não importa nada,
// para a configuração poder ser lida tanto pela página como pelos scripts (Node) sem ciclos.

/** Texto exato ou expressão regular. */
export type Regra = string | RegExp;

/** Os seis lugares de cada história. O README de cada história diz o que é cada um (o 6 é a obra nova). */
export type Lugar = 1 | 2 | 3 | 4 | 5 | 6;

export type Grupo = {
  /** Lugar da história onde vivem as entregas deste grupo. Cada lugar só pode ter um grupo. */
  lugar: Lugar;
  /** Nome completo, usado nos destaques e nas placas. */
  nome: string;
  /** Nome curto para letreiros pequenos (até ~12 letras). Por omissão, o nome. */
  curto?: string;
  /** Cor do grupo (hex), usada nas entregas, nas placas e nos destaques. */
  cor: string;

  // Regras que põem uma issue neste grupo. As "fortes" (projetos, épicos, etiquetas, componentes) são
  // vistas primeiro, em todos os grupos, pela ordem da lista; só depois as palavras no título.
  /** Chaves de projeto do Jira (ex.: 'LOJA'). */
  projetos?: string[];
  /** Épico-pai: a chave (ex.: 'ACME-12') ou o nome do épico (texto exato ou expressão regular). */
  epicos?: Regra[];
  /** Etiquetas (labels) do Jira. */
  etiquetas?: string[];
  /** Componentes do Jira. */
  componentes?: string[];
  /** Palavras no título da issue (expressões regulares são o mais útil aqui). */
  palavras?: Regra[];
};

export type Voz =
  /** Voz do macOS (`say`), grátis e sem conta: boa para rascunhos. `say -v '?'` lista as vozes (Joana = pt-PT). */
  | { motor: 'say'; voz?: string; velocidade?: number }
  /** ElevenLabs, com a chave na variável ELEVENLABS_API_KEY. `voz` é o voice_id. */
  | { motor: 'elevenlabs'; voz: string; modelo?: string; prefixo?: string }
  /** Higgsfield (CLI `higgsfield`, já autenticado). `voz` é o id da voz; `prefixo` é uma etiqueta como "[European Portuguese accent]". */
  | { motor: 'higgsfield'; voz: string; modelo?: string; prefixo?: string };

export type RetroConfig = {
  /** Ano da retrospetiva: só contam as issues resolvidas neste ano. */
  ano: number;
  /** Primeira palavra do cabeçalho (ex.: 'Retrospectiva'). */
  titulo: string;
  /** Nome da equipa ou dos projetos, mostrado ao lado do título (ex.: 'Equipa Acme Digital'). */
  equipa: string;
  /** Linha da fonte, no fim do vídeo (ex.: 'Jira · projetos ACME e LOJA'). */
  fonte: string;
  /** Caminho (a partir da raiz) do export do Jira em CSV. `npm run data -- outro.csv` também serve. */
  dados: string;
  /** Tipos de issue que não contam como entrega. Por omissão: épicos. */
  excluirTipos?: string[];
  /** Até seis grupos, um por lugar. */
  grupos: Grupo[];
  /** Lugar das issues que nenhuma regra apanha. */
  grupoPorOmissao: Lugar;
  /** Nomes nos créditos finais. Vazio ou ausente: os responsáveis do Jira, por número de entregas. */
  creditos?: string[];
  /** Voz da narração (`npm run narracao`). */
  voz: Voz;
};
