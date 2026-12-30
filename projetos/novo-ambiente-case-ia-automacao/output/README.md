# Saídas do protótipo

- `prices.csv`: arquivo geral importado com 104 itens produto/variação/preço/status.
- `human_review.csv`: 14 exceções para decisão humana.
- `summary.json`: resumo da extração.
- `prices.xlsx.b64`: planilha Excel codificada em base64 para envio pelo conector do GitHub, que aceita arquivos de texto. Para recuperar o Excel: `base64 -d prices.xlsx.b64 > prices.xlsx`.

A planilha Excel contém as abas Preços, Revisão humana, Leia-me, Regras de decisão, Condições gerais e Dicionário.
