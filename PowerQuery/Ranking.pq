let
    Arquivo = File.Contents(PastaDados & "Ranking.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Ano", Int64.Type}, {"Posicao", Int64.Type}, {"Sigla", type text}, {"Regiao", type text}, {"Indice", type number}, {"Empresa", type text}, {"Fonte", Int64.Type}}, "en-US")
in
    Tipado