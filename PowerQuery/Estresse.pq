let
    Arquivo = File.Contents(PastaDados & "Estresse.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Regra", type text}, {"Rodada", Int64.Type}, {"Equipes", Int64.Type}, {"Novos", Int64.Type}, {"Dispersao", Int64.Type}, {"Atraso", Int64.Type}, {"Impacto", type number}, {"Saldo6h", Int64.Type}, {"Chegam24h", Int64.Type}, {"Fim", type number}}, "en-US")
in
    Tipado