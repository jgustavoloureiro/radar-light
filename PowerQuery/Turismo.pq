let
    Arquivo = File.Contents(PastaDados & "Turismo.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Virada", type text}, {"Visitantes", Int64.Type}, {"Tipo", type text}, {"Fonte", Int64.Type}}, "en-US")
in
    Tipado