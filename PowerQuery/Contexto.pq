let
    Arquivo = File.Contents(PastaDados & "Contexto.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Referencia", type text}, {"Indicador", type text}, {"Valor", type number}, {"Fonte", Int64.Type}}, "en-US")
in
    Tipado