// Power Query (M) — tratamento da tabela de preços
let
    Fonte = Csv.Document(File.Contents("precos.csv"), [Delimiter=",", Encoding=65001]),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cabecalhos, {
        {"codigo", type text}, {"produto", type text}, {"variacao", type text},
        {"preco_brl", type number}, {"status", type text}, {"pagina", Int64.Type}}),
    ComFaixa = Table.AddColumn(Tipos, "faixa_preco", each
        if [preco_brl] = null then "Sem preço"
        else if [preco_brl] < 2000 then "Até R$ 2 mil"
        else if [preco_brl] < 6000 then "R$ 2 mil a 6 mil"
        else if [preco_brl] < 12000 then "R$ 6 mil a 12 mil"
        else "Acima de R$ 12 mil", type text),
    ComAlerta = Table.AddColumn(ComFaixa, "precisa_revisao", each [status] <> "ok", type logical)
in
    ComAlerta
