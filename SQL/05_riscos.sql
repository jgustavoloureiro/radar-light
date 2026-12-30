-- Proposta de piloto. Exposição residual e metas dependem de validação.
SELECT Codigo, Risco, Dono, Acao, Prazo, P*I AS Antes, Palvo*Ialvo AS Alvo,
       G*U*T AS GUT, I*O*D AS NPR, Horas*Tarifa+Extras AS CustoEstimado, Indicador, Meta, Evidencia
FROM Riscos ORDER BY GUT DESC, NPR DESC, Codigo;
