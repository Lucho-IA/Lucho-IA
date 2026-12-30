# O caminho do Power BI, passo a passo

**Importante:** Power BI e Python são análises **separadas** deste case.
- **Python** lê o PDF, interpreta, decide exceção e gera a planilha.
- **Power BI** recebe a base já organizada e transforma em dashboard para Compras e Comercial acompanharem.
Um não substitui o outro: Python produz o dado confiável; Power BI mostra o dado para decidir.

## Etapa 1 — Importar os dados
No Power BI Desktop: **Obter Dados → Texto/CSV** e escolha `dados/precos.csv` e `dados/revisao_humana.csv`.
Sintaxe: não é código, é conexão. A base entra como tabela, igual a uma planilha, mas com tipos controlados.

## Etapa 2 — Tratar no Power Query (linguagem M)
Arquivo: `power-query.m`
```powerquery
let
    Fonte = Csv.Document(File.Contents("precos.csv"), [Delimiter=",", Encoding=65001]),
    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
    Tipos = Table.TransformColumnTypes(Cabecalhos, {
        {"preco_brl", type number}, {"status", type text}}),
    ComFaixa = Table.AddColumn(Tipos, "faixa_preco", each
        if [preco_brl] = null then "Sem preço"
        else if [preco_brl] < 2000 then "Até R$ 2 mil"
        else "Acima de R$ 12 mil", type text)
in
    ComFaixa
```
Sintaxe: `let ... in` é a receita em etapas; cada linha transforma a tabela e passa para a próxima; `each` significa "para cada linha"; `if/then/else` classifica a faixa de preço. **Decisão aqui:** só organização e classificação, nenhum preço é alterado.

## Etapa 3 — Medidas em DAX
Arquivo: `medidas.dax`
```dax
Total de Itens = COUNTROWS(precos)
Itens Prontos = CALCULATE([Total de Itens], precos[status] = "ok")
Fila de Revisao = CALCULATE([Total de Itens], precos[status] <> "ok")
Pct Automatico = DIVIDE([Itens Prontos], [Total de Itens])
Preco Medio = AVERAGE(precos[preco_brl])
```
Sintaxe: DAX é a linguagem de cálculo do Power BI. `COUNTROWS` conta linhas; `CALCULATE` conta com filtro; `<>` significa diferente; `DIVIDE` divide sem dar erro quando o denominador é zero. As medidas recalculam sozinhas conforme o filtro da tela.

## Etapa 4 — Dashboard
Arquivo: `dashboard.md`
- Página 1, visão geral: cartões 104 itens, 90 prontos, 14 em revisão, 86,5% automático; barras por status e faixa de preço.
- Página 2, revisão humana: tabela das exceções com motivo e página do PDF, em amarelo.
- Página 3, preços por produto: matriz produto × variação com preço médio, mínimo e máximo.

## Resumo do caminho
`CSV organizado → Power Query trata → DAX calcula → dashboard mostra`
