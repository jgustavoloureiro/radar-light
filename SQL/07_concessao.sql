-- Não divida ou estime a variação dos totais quando só se conhece o limite inferior.
SELECT c.Momento,c.Leitura,c.Total,c.LimiteInferior,c.Acima24h,c.Acima48h,
       ROUND(100.0*c.Acima48h/NULLIF(c.Acima24h,0),2) AS Percentual48Sobre24,
       f.Veiculo, f.Endereco
FROM Concessao c JOIN Fontes f USING(Fonte) ORDER BY c.Instante;
