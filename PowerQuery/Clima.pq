let
    Arquivo = File.Contents(PastaDados & "Clima.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Dia", type text}, {"Maxima", type number}, {"Tipo", type text}, {"Estacao", type text}, {"Fonte", Int64.Type}}, "en-US")
in
    Tipado