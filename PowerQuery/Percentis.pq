let
    Arquivo = File.Contents(PastaDados & "Percentis.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Regra", type text}, {"Turnos", Int64.Type}, {"ImpactoP50", type number}, {"ImpactoP90", type number}, {"SaldoP90", Int64.Type}, {"AntigosP90", Int64.Type}, {"FimP90", type number}}, "en-US")
in
    Tipado