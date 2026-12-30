let
    Arquivo = File.Contents(PastaDados & "Capital.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Ordem", Int64.Type}, {"Instante", type text}, {"Momento", type text}, {"Dia", type text}, {"Precisao", type text}, {"UC", Int64.Type}, {"Acima24h", Int64.Type}, {"Acima48h", Int64.Type}, {"Acima72h", Int64.Type}, {"Ocorrencias", Int64.Type}, {"Concessao", Int64.Type}, {"DoisBairros", Int64.Type}, {"Fonte", Int64.Type}, {"Veiculo", type text}, {"FonteTotal", Int64.Type}, {"FonteBairros", Int64.Type}, {"FonteEventos", Int64.Type}}, "en-US")
in
    Tipado