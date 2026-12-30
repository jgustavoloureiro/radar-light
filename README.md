# Radar Energia Rio 360° | Caderno de dados

Estudo independente sobre a continuidade da distribuição na área da Light. Edição de 30 de dezembro de 2026. O recorte municipal termina em 29/12 às 11h38. O boletim complementar da concessão é de 29/12 às 23h08. Todos os horários usam Brasília.

## Abrir o projeto

1. Extraia o ZIP inteiro em uma pasta curta, por exemplo C:\Rio. Mantenha as pastas Radar.Report e Radar.SemanticModel ao lado de Radar_Light.pbip.
2. Abra **Radar_Light.pbip** no Power BI Desktop com suporte a projetos PBIP, PBIR e TMDL. Se essas opções estiverem em versão preliminar na sua instalação, habilite-as em Arquivo → Opções e configurações → Opções → Recursos de visualização e reinicie.
3. Selecione **Página Inicial → Atualizar**. As consultas do modelo leem 18 CSV incorporados. A primeira atualização carrega os dados na memória. Depois, salve o projeto. A cópia local cache.abf fica fora do ZIP.
4. Confira na primeira página o último saldo municipal de **37.208 UC** e o pico de **38.680 UC**. Em Continuidade anual, selecione 2025. A Light aparece em 27º lugar, com DGC de 0,84.
5. Para visualizar sem o Power BI, abra Energia_Rio_Painel.html. As seis seções permitem selecionar datas, verificar fontes e comparar estratégias. A prévia HTML usa uma apresentação própria. O conteúdo funciona localmente e os links para publicações externas exigem internet.

A atualização no Power BI relê a edição incorporada. Não há coleta ao vivo nem sincronização com a planilha. Confira o [guia do modelo semântico da Microsoft](https://learn.microsoft.com/pt-br/power-bi/developer/projects/projects-dataset) para detalhes sobre o cache.

## O que investigar primeiro

Em 29/12 às 11h38, a cidade reunia 37.208 das 41.921 unidades sem energia na concessão. Copacabana e Ipanema respondiam por 21.636, ou 58,1% do total municipal. A publicação de 23h08 informa mais de 33,4 mil UC na concessão e 627 com mais de 48 horas. O número municipal nesse horário ficou sem registro nesta edição. Consulte as fontes 29, 30 e 36.

O risco com maior GUT no exercício é encerrar uma ocorrência sem confirmar o retorno em todos os trechos. O primeiro piloto propõe conciliar o total afetado com as quantidades restabelecidas, ainda pendentes e sem confirmação. Medir as reaberturas e a duração antes de ampliar a rotina. O plano de 30 dias e as etapas de PDCA e SDCA estão em **Riscos e ações** do HTML e em [PILOTO.md](PILOTO.md).

### A reserva de uma equipe atende aos critérios?

Na fila fictícia de 18 casos, todas as estratégias começam pelos serviços essenciais. Com cinco equipes, compare os resultados abaixo.

| Estratégia | UC-h futuras | UC sem energia após 6 h | UC que atingem 24 h | Espera adicional média P1 |
|---|---:|---:|---:|---:|
| Maior volume | 30.954 | 1.913 | 871 | 9,25 h |
| Reserva mista | 31.275 | 1.419 | 667 | 7,25 h |
| Prioridade | 48.477 | 4.383 | 667 | 3,25 h |

A reserva deixa 494 UC a menos após 6 h, reduz em 204 o grupo que alcança 24 h e acrescenta 321 UC-h ao impacto, alta de 1,04%. No estresse, só **33 de 300** rodadas combinam menor saldo em 6 h, nenhuma piora na quantidade que alcança 24 h e aumento de até 2% nas UC-h. Os critérios e a tolerância são propostas do estudo. A taxa de 11% descreve estes testes com entradas fictícias. A recomendação é validar a decisão em paralelo com a operação antes de mudar a escala.

## Excel

Abra Excel/Energia_Rio_Dados.xlsx e selecione **Painel**. O arquivo tem 17 abas, 262 fórmulas, 3 gráficos e 36 referências com links. As células em amarelo representam premissas editáveis.

| Onde | Como usar |
|---|---|
| Capital, Bairros e Concessao | Confira horários e diferenças de abrangência. A decomposição individual por bairro é das 9h08. |
| Continuidade e Ranking | Consulte os 151 registros de 2021 a 2025 da Tabela I da ANEEL. |
| Clima e Turismo | Distinga máximas observadas, previsões históricas, ocupação por período e fluxo projetado. |
| Simulador!C6 | Use um inteiro de 1 a 12. Mudar de 5 para 4 leva a reserva de 1,04% a 4,16% de acréscimo em UC-h. |
| Simulador!D6 | Ajuste a tolerância. Com 2%, 33 rodadas passam pelos três critérios. Com 5%, são 104. |
| Simulador!I10 | Indica apenas se a variação em UC-h está dentro do limite no cenário-base. |
| Simulador!H25 e I25 | Quantidade e proporção de sucessos conjuntos no estresse, sempre com cinco equipes. |
| Cenarios, Fila, Estresse e Pares | Insumos fictícios e resultados calculados no Python. Os pares comparam as mesmas condições em duas estratégias. |
| Riscos e Plano | Edite notas, prazos, horas, valores e situação. O custo inicial de R$ 84.940 é uma hipótese para 552 horas mais despesas. |
| Fontes | Clique no veículo para abrir a referência. Os códigos coincidem com a base de dados. |

As bases e os percentis importados são uma edição fechada. Os campos de premissa recalculam as fórmulas do Excel. Editar manualmente casos ou apagar linhas de resultados pré-calculados não executa a simulação em Python.

## Páginas do Power BI

| Páginas | Objetivo |
|---|---|
| 01 a 03 | Saldos municipais, concessão e bairros. O eixo temporal tem intervalos irregulares. |
| 04 | DGC da Light, Enel RJ, média simples e mediana. O filtro de ano usa Historico e propaga para Ranking. |
| 05 e 06 | Clima e turismo. A ocupação municipal da virada tem janela diferente da prévia por polo. |
| 07 e 08 | Fila fictícia e alocação. Os cartões usam cinco equipes quando o filtro permite mais de um efetivo. |
| 09 e 10 | P50, P90 e critérios conjuntos das rodadas pareadas. A referência é 2% se a margem não for única. |
| 11 e 12 | Exposição inicial e residual proposta, GUT, FMEA e custos do plano. |
| 13 | Origens, escopo e links. |

O modelo contém 61 medidas DAX e 12 relações. Fatos incomparáveis ficam separados. A coluna Fonte em cada tabela aponta para o veículo principal. FonteTotal, FonteBairros e FonteEventos preservam atribuições complementares. Na tabela Ranking a referência vem do respectivo ano de Historico.

## Arquivos e reprodução

- **Base** guarda as entradas históricas e simuladas. **Dados** contém 18 CSV em UTF-8, com vírgula como separador e ponto decimal, além do JSON consolidado. O HTML exporta também CSV com ponto e vírgula e decimal brasileiro.
- **Parquet** guarda as mesmas tabelas em colunas tipadas. Os 1.513 registros do conjunto incluem agregações, resultados simulados e tabelas auxiliares. Não representam 1.513 quedas de energia.
- **Energia_Rio.sqlite** abre no DBeaver pelo conector SQLite. **SQL** contém sete consultas de leitura e seus resultados. Execute 06_estresse_pareado.sql para auditar as 33 aprovações.
- **Medidas.dax** contém as expressões e consultas de verificação. **PowerQuery** permite migrar para CSV externo opcionalmente. Nesse caso, crie uma consulta de texto chamada PastaDados com a pasta local terminada em barra invertida, como no exemplo PastaDados.pq. Substitua a consulta correspondente no Editor Avançado por seu arquivo .pq. O projeto distribuído já usa os CSV internos.
- **Python** contém os cálculos, a conferência de fontes comparáveis, a reconstrução do modelo e os testes. O arquivo [DICIONARIO.md](DICIONARIO.md) explica campos, decisões e limites.

### Reproduzir esta edição em uma cópia

Feche o Power BI antes de regenerar. Os comandos que criam arquivos reescrevem as saídas do projeto. Faça uma cópia antes de preservar alterações manuais em páginas ou medidas.

```sh
python Python/rodadas.py
python Python/preparar.py --parquet
python Python/bi.py
python Python/painel.py
python Python/validar.py
```

Use Python 3.10 ou posterior. Para recriar e verificar Parquet, instale a dependência opcional com `python -m pip install -r requirements.txt`. Sem ela, omita `--parquet` e o validador pula esse formato. Os demais cálculos usam a biblioteca padrão. O XLSX é uma entrega separada, verificada pelo script e preservada na reprodução. Os testes incluem valores de referência da edição de dezembro. Ao mudar o período, revise datas, textos, controles e referências. O arquivo Excel e as notas editoriais não se atualizam automaticamente.

### Comparação nacional em um horário

A fonte 12 relata a liderança da Light no fim da tarde de 28/12 e atribui o dado ao ONS. A posição instantânea não foi confirmada diretamente no [painel nacional da ANEEL](https://portalrelatorios.aneel.gov.br/hubDistribuicao/monitoramentoInterrupcoesFornecimentoBrasil). O [ranking anual de 2025](https://www.gov.br/aneel/pt-br/centrais-de-conteudos/relatorios-e-indicadores/distribuicao/ranking-de-continuidade/2025) é outro indicador.

Quando houver uma exportação simultânea, organize-a conforme Base/modelo_distribuidoras.csv. A coluna instante deve usar ISO 8601 com fuso -03:00. O comando `python Python/aneel.py comparar arquivo.csv` devolve a posição absoluta e a taxa por mil UC ativas. A abrangência é a do arquivo fornecido. O modelo em branco existe para evitar atribuir valores imaginários a outras empresas.

Para uma base mensal de interrupções, use `python Python/aneel.py mensal arquivo.csv 2026-12-27T00:00 2026-12-30T00:00 --municipio 3304557`. A saída acumula exposição em UC-h das interrupções finalizadas no arquivo e registra rejeições. O código municipal identifica a instalação. Verifique a referência territorial e a completude antes de interpretar o resultado.

## Escopo e autoria

Estudo de portfólio sem vínculo institucional com a Light ou a ANEEL. A marca foi fornecida para identificação do objeto de estudo. Antes de divulgar, verifique as permissões de uso da marca e mantenha a separação entre informação pública e simulação. Referências e atribuições em Dados/Fontes.csv, Recursos/OFL.txt e Recursos/LICENSE-referencia.txt.

Os controles de qualidade verificam o conteúdo incorporado, os arquivos, vínculos e a estrutura. A validação visual em Power BI Desktop e a interação do HTML no navegador ficam pendentes. Nenhuma operação elétrica é executada.
