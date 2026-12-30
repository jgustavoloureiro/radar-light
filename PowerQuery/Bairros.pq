let
    Arquivo = File.Contents(PastaDados & "Bairros.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Bairro", type text}, {"UC", Int64.Type}, {"Origem", type text}, {"Fonte", Int64.Type}}, "en-US")
in
    Tipado