let
    Arquivo = File.Contents(PastaDados & "Pares.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Rodada", Int64.Type}, {"Variacao", type number}, {"Reducao6h", Int64.Type}, {"Reducao24h", Int64.Type}}, "en-US")
in
    Tipado