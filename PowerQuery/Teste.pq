let
    Arquivo = File.Contents(PastaDados & "Teste.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Margem", type number}, {"Pares", Int64.Type}, {"Dentro", Int64.Type}, {"MenorSaldo", Int64.Type}, {"SemPiora24h", Int64.Type}, {"Aprovacoes", Int64.Type}, {"Taxa", type number}}, "en-US")
in
    Tipado