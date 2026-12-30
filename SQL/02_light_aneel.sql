-- A posição oficial é mantida mesmo com empate de índices arredondados.
SELECT h.Ano, h.Lugar AS PosicaoLight, h.Participantes, h.Light, h.EnelRJ,
       ROUND(AVG(r.Indice),4) AS MediaSimples, h.Mediana,
       ROUND(h.Light-h.Mediana,4) AS DiferencaMediana, h.Fonte
FROM Historico h JOIN Ranking r ON r.Ano=h.Ano
GROUP BY h.Ano,h.Lugar,h.Participantes,h.Light,h.EnelRJ,h.Mediana,h.Fonte
ORDER BY h.Ano;
