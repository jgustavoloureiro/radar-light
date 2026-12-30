let
    Arquivo = File.Contents(PastaDados & "Concessao.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Momento", type text}, {"Instante", type text}, {"Total", Int64.Type}, {"LimiteInferior", Int64.Type}, {"Acima24h", Int64.Type}, {"Acima48h", Int64.Type}, {"Leitura", type text}, {"Fonte", Int64.Type}}, "en-US")
in
    Tipado