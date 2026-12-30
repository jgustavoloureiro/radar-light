let
    Arquivo = File.Contents(PastaDados & "Cenarios.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Equipes", Int64.Type}, {"Regra", type text}, {"Impacto", type number}, {"Saldo6h", Int64.Type}, {"Chegam24h", Int64.Type}, {"EsperaP1", type number}, {"Fim", type number}}, "en-US")
in
    Tipado