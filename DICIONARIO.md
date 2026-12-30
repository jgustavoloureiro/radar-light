# Dicionário e critérios de leitura

As tabelas em Dados, Parquet, SQLite e Power BI têm os mesmos nomes. Os campos numéricos em branco representam informação ausente. Os horários são do Rio de Janeiro. Instante usa ISO 8601 com fuso e Momento é um rótulo de exibição. Neste período curto, os rótulos em dezembro mantêm a ordem cronológica. Para comparar meses, classifique por Instante ou Ordem.

## Registros públicos e agregações

| Tabela | Registros | Unidade e campos principais |
|---|---:|---|
| Capital | 17 | Um saldo por instante do município. UC mede unidades consumidoras afetadas. Acima24h, Acima48h e Acima72h podem se sobrepor. Ocorrencias mede eventos. Concessao e DoisBairros aparecem apenas quando há informação para o mesmo instante. |
| Concessao | 4 | Uma leitura da área total da Light. Total é o valor exato. LimiteInferior registra o limite estrito reportado quando o total é desconhecido. Leitura preserva a precisão no texto. |
| Bairros | 7 | Seis bairros às 9h08 de 29/12 e um saldo por diferença. A coluna Origem identifica o cálculo. |
| Ranking | 151 | Uma distribuidora por ano na Tabela I da ANEEL. Posicao e Sigla mantêm a nomenclatura publicada. Empresa identifica a Light ao longo dos anos. Regiao segue a abreviação da tabela. Indice é o DGC adimensional. |
| Historico | 5 | Uma linha por ano de 2021 a 2025. Participantes, Light, EnelRJ, Mediana e Lugar. A mediana é calculada sobre índices publicados. A média no Excel e no DAX é simples. |
| Clima | 7 | Temperatura máxima diária em °C. Quatro observações e três previsões publicadas à época. A estação varia entre as observações. |
| Hoteis | 5 | Fração de ocupação em cada polo no período indicado pela fonte. Não somar taxas entre polos. |
| Turismo | 2 | Fluxo estimado de turistas na virada anterior e projeção para o período ampliado da virada 2026/27. A variação nominal não controla mudanças da janela. |
| Contexto | 3 | Dados auxiliares com unidades distintas. Valor do índice de calor em °C, reserva na virada em pontos de 0 a 100 e contagem reportada para a concessão no fim da tarde de 28/12. Nunca somar a coluna Valor. |
| Fontes | 36 | Identificador, veículo, referência, uso e endereço original. A lista inclui dados, contexto e documentação. |

UC inclui estabelecimentos e residências. Duas ou mais leituras podem envolver os mesmos consumidores. A diferença de saldos mede variação líquida. Um chamado pode envolver várias UC, e uma UC pode gerar vários contatos. Não somar bairros ao total da capital ou capital ao total da concessão.

O DGC combina a razão entre a duração anual apurada e o limite correspondente com a razão entre a frequência apurada e seu limite. A média dessas duas razões forma o indicador. DEC expressa duração e FEC expressa frequência. A fonte anual de 2025 é a 35. Os dados brutos de DEC e FEC não foram reconstruídos a partir do DGC.

## Simulação e plano proposto

| Tabela | Registros | Conteúdo |
|---|---:|---|
| Fila | 18 | Casos fictícios. Espera e Duracao em horas, MinAviso em minutos, Repeticoes em sete dias. Impacto inicial = UC × espera já acumulada. |
| Regras | 3 | volume atende maior quantidade de UC. mista reserva a equipe 1 para casos P1 quando presentes e usa produtividade nas demais. proposta ordena por classe, espera dos casos antigos e produtividade. Todos começam por serviços essenciais. |
| Cenarios | 36 | Três estratégias para cada efetivo de 1 a 12. Impacto é UC-h futuras. Saldo6h indica UC pendentes após seis horas. Chegam24h conta UC que já tinham ou atingem 24 horas. EsperaP1 é o tempo adicional médio até o retorno dos casos P1. Fim informa horas até o último retorno. |
| Estresse | 900 | Trezentas rodadas nas três estratégias com chegadas e tempos variados. Cada rodada usa as mesmas entradas nas três regras. Dispersao está em pontos percentuais e Atraso em minutos. |
| Percentis | 3 | P50 e P90 por regra usando a posição inteira imediatamente superior ou igual a n × probabilidade, contada a partir de um. Em 300 valores, o P90 usa o 270º. |
| Pares | 300 | Reserva comparada ao maior volume por rodada. Variacao é a razão dos impactos menos um. Reducao6h e Reducao24h são a diferença entre volume e mista. Uma redução positiva favorece a reserva. |
| Teste | 6 | Seis margens de tolerância. Dentro, MenorSaldo e SemPiora24h são contagens separadas. Aprovacoes é a interseção dos três critérios. Taxa divide essa interseção pelos pares. |
| Riscos | 10 | Estimativas de exposição, GUT, FMEA, prazo em dias, horas, tarifa e despesas em reais. Meta expressa a fração de redução desejada do indicador de cada ação. |

### Fila e limites

P0 prioriza serviços essenciais. P1 reúne espera de pelo menos 24 horas sem P0. P2 identifica dois ou mais registros anteriores em sete dias e P3 reúne os demais. O cenário-base congela a classificação no início. No estresse, a espera evolui enquanto o caso aguarda. A semente 1439 reproduz 300 turnos, com seis chegadas adicionais em seis horas, duração alterada em até 40% e atraso adicional de 30 minutos por serviço.

As estratégias pressupõem equipes intercambiáveis. Deslocamento, qualificação, materiais, permissões, topologia e restrições reais podem alterar a ordem e o resultado. A escala simulada não estima o efetivo real da empresa.

### Riscos

- Exposição inicial = P × I. Residual = Palvo × Ialvo. A faixa vai de 1 a 25. As cores no HTML usam cortes ilustrativos em 6, 12 e 20.
- GUT = G × U × T. As letras representam gravidade, urgência e tendência.
- NPR = I × O × D. A versão simplificada da FMEA usa impacto, ocorrência e dificuldade de detecção.
- Todas as notas vão de 1 a 5. Uma nota alta de detecção representa maior dificuldade. Custo = Horas × Tarifa + Extras. Os valores são hipóteses para discussão.

A planilha usa ponto e vírgula como separador de argumentos apenas quando a instalação do Excel assim o exibe. As expressões do modelo e a consulta Medidas.dax seguem a sintaxe de arquivo com separadores invariantes.
