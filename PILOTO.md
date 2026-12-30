# Piloto de 30 dias para reduzir encerramentos com atendimento parcial

## Escolha inicial

O volume no município concentra atenção nos bairros mais afetados. A duração chama atenção para quem permanece sem energia depois que outros trechos retornam. A proposta inicial é medir, em cada ocorrência elegível, se há unidades pendentes ou sem confirmação no momento da baixa. O risco R05 recebeu GUT 125 e NPR 100 em uma oficina hipotética. Esse resultado depende da validação das equipes.

A seleção de conjuntos não deve se limitar à Zona Sul. Comparar também áreas com diferentes níveis de reincidência, acesso e disponibilidade de telemetria. Conferir se a priorização por volume afeta de forma desigual os grupos com menor número de consumidores ou interrupções mais longas.

## Teste PDCA

| Período | Responsável proposto | Entrega verificável |
|---|---|---|
| Dias 1–7 · Planejar | Operação, Qualidade e Dados | Definir ocorrência elegível, responsável pela baixa e fonte de confirmação. Selecionar piloto e comparação por carga, tipologia e perfil histórico. Levantar quatro semanas anteriores, se disponíveis, e registrar faltas de informação. |
| Dias 8–21 · Executar | Supervisão de turno e Atendimento | Manter o procedimento autorizado. Rodar em paralelo a conferência de saldo de cada trecho, documentar divergências e indicar o responsável pela pendência. |
| Dias 22–28 · Verificar | Qualidade e Planejamento | Avaliar baixas com pendência, reaberturas, tempo de espera e UC-h. Separar dias quentes, chuvas, eventos e restrições de acesso. Comparar a variação do piloto à do grupo de referência. |
| Dias 29–30 · Agir | Comitê do piloto | Decidir entre ampliar, corrigir o controle, estender a observação ou encerrar o teste. Documentar as exceções e o impacto sobre serviços essenciais. |

### Registro mínimo por trecho

- Identificador de ocorrência, identificador de trecho, horário de referência, conjunto e marcador de serviço essencial.
- Total afetado no recorte, retorno confirmado, ainda interrompido e situação sem confirmação. Registrar novos desligamentos em versão própria.
- Fonte da confirmação, responsável, horário do último boletim, pendência e próxima verificação. Usar identificadores técnicos sem expor nomes ou endereços em painéis públicos.
- Após a baixa, vincular reincidências nos intervalos de 24 horas e sete dias. Controlar duplicidade de protocolos.

### Exemplo fictício de reconciliação

| Trecho | Afetadas | Retorno confirmado | Sem energia | Sem confirmação |
|---|---:|---:|---:|---:|
| A | 430 | 430 | 0 | 0 |
| B | 310 | 290 | 12 | 8 |
| C | 160 | 140 | 20 | 0 |
| Total | 900 | 860 | 32 | 8 |

A operação mantém B e C em acompanhamento. O registro de comunicação distingue as 32 unidades ainda interrompidas das oito sem confirmação. O piloto aponta a divergência à supervisão e aguarda a validação do processo autorizado.

## Critérios para a decisão

| Medida | Cálculo e interpretação |
|---|---|
| Baixas com saldo pendente | Baixas com ao menos uma unidade pendente ou desconhecida ÷ baixas elegíveis. Medir também as ocorrências abertas para evitar melhora artificial por represamento. |
| Reabertura em 24 h | Ocorrências encerradas que reabriram em 24 h ÷ encerradas com janela completa de acompanhamento. Contar uma vez por ocorrência. |
| UC-h | Para cada intervalo de saldo constante, multiplicar unidades interrompidas pela duração em horas e somar intervalos sem sobreposição. A série de imprensa é insuficiente para medir este indicador real. |
| Cobertura da confirmação | Quantidade de unidades com situação conhecida ÷ total afetado no respectivo horário. O denominador exige uma mesma versão de ocorrência. |
| Efeito comparado | Variação entre os períodos no grupo piloto menos a variação no grupo de comparação. Mostrar tamanho da amostra e diferenças iniciais entre os grupos. |

Como hipótese, buscar redução relativa de 25% nas baixas com saldo pendente, sem piora de serviços essenciais. Exemplo ilustrativo de 8% para 6%, diferença de dois pontos percentuais. Se a base for zero, divulgar a diferença absoluta. Em caso de amostra insuficiente ou mudanças relevantes no clima, estender a observação. A margem de 2% de UC-h pertence ao simulador de equipes. A decisão do piloto de encerramento exige sua própria avaliação.

## Rotina SDCA após aprovação

1. **Padronizar** o procedimento em uma versão datada, com definição de pendência, responsável e evidência mínima.
2. **Executar** a conciliação a cada transferência de turno. Informar ao atendimento a cobertura confirmada e o horário da próxima atualização.
3. **Verificar** semanalmente dez baixas por amostra, incluindo casos com retorno parcial, reaberturas e ausência de telemetria. Registrar o universo da amostra.
4. **Agir** em cada divergência com responsável e prazo. Recorrência ou desvio grave retorna ao PDCA. Qualquer risco a pessoas segue imediatamente os protocolos de emergência aplicáveis.

## Variáveis para a próxima etapa

| Hipótese | Dado necessário | Teste de melhoria |
|---|---|---|
| Noites quentes prolongam o pico de carga | Mínima noturna, umidade, máxima, horas acima de limiar local, corrente e limite técnico validado | Comparar erro de previsão de carga com e sem mínima noturna, em semanas futuras reservadas para validação. |
| Festas deslocam a demanda entre bairros | Calendário, ocupação por polo, fluxo horário e medição do alimentador | Comparar dias de evento e dias equivalentes sem evento, com mesma faixa de temperatura. |
| Chuva, vento e bloqueios aumentam o deslocamento | Tempo até a chegada, condição de acesso, chuva e rajada local | Separar o tempo de deslocamento da duração do reparo. Avaliar antecipação logística dentro das condições de segurança. |
| O retorno parcial explica reaberturas | Sequência dos saldos por trecho e horários de baixa | Auditar baixa e confirmação no mesmo trecho e verificar a taxa em 24 horas. |
| Degradação do atendimento concentra efeitos em grupos específicos | Espera por faixa, criticidade, acesso e disponibilidade de comunicação | Comparar o percentil 90 de espera por grupo e monitorar perdas de cobertura nos registros. |

Registrar a versão de cada previsão disponível antes do turno. Reservar datas futuras para avaliação e evitar incorporar ao modelo informações que só ficaram disponíveis depois do evento.
