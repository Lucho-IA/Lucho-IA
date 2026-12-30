// Power Query (M) — tratamento da tabela de preços
let
    Source = Csv.Document(File.Contents("prices.csv"), [Delimiter=",", Encoding=65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"code", type text}, {"product", type text}, {"variation", type text},
        {"price_brl", type number}, {"status", type text}, {"page", Int64.Type}}),
    WithPriceBand = Table.AddColumn(Typed, "price_band", each
        if [price_brl] = null then "Sem preço"
        else if [price_brl] < 2000 then "Até R$ 2 mil"
        else if [price_brl] < 6000 then "R$ 2 mil a 6 mil"
        else if [price_brl] < 12000 then "R$ 6 mil a 12 mil"
        else "Acima de R$ 12 mil", type text),
    WithReviewFlag = Table.AddColumn(WithPriceBand, "needs_review", each [status] <> "ok", type logical)
in
    WithReviewFlag
