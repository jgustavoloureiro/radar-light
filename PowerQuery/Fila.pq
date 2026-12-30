let
    Arquivo = File.Contents(PastaDados & "Fila.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Codigo", type text}, {"Zona", type text}, {"Bairro", type text}, {"UC", Int64.Type}, {"Espera", Int64.Type}, {"Essencial", type text}, {"Repeticoes", Int64.Type}, {"Duracao", Int64.Type}, {"MinAviso", Int64.Type}, {"Impedimento", type text}, {"Prioridade", type text}, {"Impacto", Int64.Type}}, "en-US")
in
    Tipado