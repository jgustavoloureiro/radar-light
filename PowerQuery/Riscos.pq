let
    Arquivo = File.Contents(PastaDados & "Riscos.csv"),
    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),
    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),
    Tipado = Table.TransformColumnTypes(Limpo, {{"Codigo", type text}, {"Risco", type text}, {"P", Int64.Type}, {"I", Int64.Type}, {"Palvo", Int64.Type}, {"Ialvo", Int64.Type}, {"G", Int64.Type}, {"U", Int64.Type}, {"T", Int64.Type}, {"O", Int64.Type}, {"D", Int64.Type}, {"Exposicao", Int64.Type}, {"Residual", Int64.Type}, {"GUT", Int64.Type}, {"NPR", Int64.Type}, {"Dono", type text}, {"Acao", type text}, {"Prazo", Int64.Type}, {"Horas", Int64.Type}, {"Tarifa", Int64.Type}, {"Extras", Int64.Type}, {"Custo", Int64.Type}, {"Evidencia", type text}, {"Indicador", type text}, {"Meta", type number}}, "en-US")
in
    Tipado