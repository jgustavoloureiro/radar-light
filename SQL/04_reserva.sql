-- Cenário ilustrativo. Cada linha compara as duas regras com o mesmo efetivo.
SELECT m.Equipes, m.Saldo6h AS SaldoMisto, v.Saldo6h AS SaldoVolume,
       v.Saldo6h-m.Saldo6h AS ReducaoSaldo, v.Chegam24h-m.Chegam24h AS Reducao24h,
       m.EsperaP1-v.EsperaP1 AS VariacaoEsperaP1,
       ROUND(100.0*(m.Impacto/NULLIF(v.Impacto,0)-1),3) AS VariacaoImpactoPct,
       CASE WHEN v.Impacto<=0 THEN 'Revisar'
            WHEN m.Impacto<=v.Impacto*1.02 THEN 'Dentro' ELSE 'Acima' END AS Margem2pct
FROM Cenarios m JOIN Cenarios v ON m.Equipes=v.Equipes
WHERE m.Regra='mista' AND v.Regra='volume' ORDER BY m.Equipes;
