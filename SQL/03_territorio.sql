-- Participação entre os grupos às 9h08 de 29/12.
SELECT Bairro, Origem, UC, ROUND(100.0*UC/NULLIF(SUM(UC) OVER (),0),2) AS ParticipacaoPct, Fonte
FROM Bairros ORDER BY UC DESC;
