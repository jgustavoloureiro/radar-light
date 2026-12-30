-- A diferença líquida mistura entradas e saídas entre dois horários.
WITH instantes AS (
  SELECT Instante, Momento, Precisao, UC, Fonte,
         LAG(UC) OVER (ORDER BY Instante) AS Anterior,
         LAG(Instante) OVER (ORDER BY Instante) AS InstanteAnterior
  FROM Capital
)
SELECT Momento, Precisao, UC, UC - Anterior AS Variacao,
       ROUND(100.0 * (UC - Anterior) / NULLIF(Anterior,0),2) AS VariacaoPct,
       ROUND((JULIANDAY(Instante)-JULIANDAY(InstanteAnterior))*1440) AS IntervaloMin,
       Fonte
FROM instantes ORDER BY Instante;
