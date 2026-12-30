let
    Arquivo = File.Contents(PastaDados & "Fontes.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Fonte", Int64.Type}, {"Veiculo", type text}, {"Referencia", type text}, {"Nota", type text}, {"Endereco", type text}}, "en-US")
in
    Tipado