let
    Arquivo = File.Contents(PastaDados & "Historico.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Ano", Int64.Type}, {"Participantes", Int64.Type}, {"Light", type number}, {"EnelRJ", type number}, {"Mediana", type number}, {"Lugar", Int64.Type}, {"Fonte", Int64.Type}}, "en-US")
in
    Tipado