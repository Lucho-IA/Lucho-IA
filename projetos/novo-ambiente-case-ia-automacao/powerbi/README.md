# Variante Power BI — mesmo case, outra ferramenta

O pedido do case é o mesmo: ler a tabela de preços, organizar produto/variação/preço e mostrar onde precisa de conferência humana. Aqui a entrega é refeita como **dashboard em Power BI**, para quem prefere analisar visualmente em vez de planilha.

> **Python e Power BI são análises separadas:** Python lê o PDF e gera a base confiável; Power BI recebe a base e mostra o dashboard. Veja o passo a passo em `00-caminho-do-power-bi.md`.

## Como montar em 10 minutos
1. Abra o Power BI Desktop e importe `dados/precos.csv` e `dados/revisao_humana.csv` (Obter Dados → Texto/CSV).
2. No Power Query, aplique o script de `power-query.m` para tipar preço como moeda e criar as colunas de faixa e alerta.
3. Crie as medidas de `medidas.dax` (Total de itens, Prontos, Fila de revisão, % automático, Preço médio/mínimo/máximo).
4. Monte as páginas conforme `dashboard.md`: visão geral, revisão humana e preços por produto.
5. Publique no Power BI Service e compartilhe o link com Compras e Comercial.

## O que o dashboard mostra
- Cartões: 104 itens, 90 prontos, 14 em revisão, 86,5% automático.
- Gráfico de barras por status (ok, revisar, promoção, sob consulta, indisponível).
- Tabela da fila de revisão com motivo, página do PDF e valor original.
- Preço por produto/variação com filtro por código, grade e faixa de preço.
- Alerta visual para outlier e correção aplicada.

## Arquivos
| Arquivo | Para quê |
|---|---|
| `dados/precos.csv` | Base completa produto/variação/preço |
| `dados/revisao_humana.csv` | Só exceções, com motivo |
| `power-query.m` | Tratamento e tipagem no Power Query |
| `medidas.dax` | Medidas do dashboard |
| `dashboard.md` | Desenho das páginas e visuais |
