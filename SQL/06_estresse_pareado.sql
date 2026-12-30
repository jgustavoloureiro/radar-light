-- A mesma rodada enfrenta a mesma demanda nas duas estratégias.
WITH pares AS (
    SELECT m.Rodada, m.Impacto/v.Impacto-1 AS variacao, v.Saldo6h-m.Saldo6h AS melhora6,
           v.Chegam24h-m.Chegam24h AS melhora24
    FROM Estresse m JOIN Estresse v ON m.Rodada=v.Rodada
    WHERE m.Regra='mista' AND v.Regra='volume' AND v.Impacto>0
)
SELECT COUNT(*) AS Pares, SUM(CASE WHEN variacao<=0.02 THEN 1 ELSE 0 END) AS DentroDaMargem,
       SUM(CASE WHEN melhora6>0 THEN 1 ELSE 0 END) AS MenosUCem6h,
       SUM(CASE WHEN melhora24>0 THEN 1 ELSE 0 END) AS MenosUCem24h,
       SUM(CASE WHEN variacao<=0.02 AND melhora6>0 AND melhora24>=0 THEN 1 ELSE 0 END) AS Aprovacoes,
       ROUND(100.0*AVG(CASE WHEN variacao<=0.02 AND melhora6>0 AND melhora24>=0 THEN 1 ELSE 0 END),2) AS SucessoPct
FROM pares;
