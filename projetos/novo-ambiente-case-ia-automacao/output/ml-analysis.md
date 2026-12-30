# scikit-learn e matplotlib — o que foi feito e por quê

## Por que esta etapa existe

A regra determinística já separa exceção conhecida: correção impressa, promoção, sob consulta, grade indisponível e página escaneada. O scikit-learn entra para uma pergunta diferente: existe algum preço que parece fora do padrão mesmo sem aviso no PDF?

Ele não decide preço, não corrige tabela e não publica nada. Ele sinaliza para revisão humana.

## Dados usados

Entrada: `output/prices.csv`, o arquivo geral gerado pelo Python.

Foram analisados 100 itens com preço. Itens sob consulta e grade indisponível ficam fora porque não têm preço numérico.

## matplotlib — gráficos

Arquivo: `src/ml_analysis.py`.

- `output/chart-status.png`: quantidade de itens por status.
- `output/chart-price-by-grade.png`: preço médio por grade de tecido e couro.

Por quê: gráfico ajuda a enxergar se a automação está saudável e se a progressão de preço por grade faz sentido.

## scikit-learn — IsolationForest

Modelo: `IsolationForest(contamination=0.03, random_state=42)`.

Feature usada: preço do item dividido pela mediana de preço do próprio produto.

Por quê essa feature: um sofá caro não é outlier só por ser caro. O sinal importante é quando uma variação destoa das outras variações do mesmo produto, como dígito faltando.

Resultado: 3 itens sinalizados.

- CAM-01 Poltrona Cambará · Única · Couro: R$ 7.940,00, status review.
- JAT-02 Sofá Jatobá · 3 lugares · Grade 2: R$ 1.389,00, status review.
- JUC-01 Poltrona Juçara · Única · Couro: R$ 7.350,00, status review.

Leitura correta: JAT-02 é o outlier clássico, porque Grade 1 custa R$ 12.950,00 e Grade 3 custa R$ 15.210,00. CAM-01 e JUC-01 aparecem porque couro destoa das grades de tecido e já estavam em revisão.

## scikit-learn — regressão linear

Modelo: `LinearRegression` com grade como variável de entrada e preço como saída.

Resultado: cada grade acima soma em média R$ 1.189,88 ao preço.

Por quê: serve como régua de sanidade. Se uma grade superior vier mais barata que a inferior sem promoção ou correção, a automação deve sinalizar.

Limite: é uma estimativa simples para apoio de revisão, não uma regra de precificação.

## Como explicar na apresentação

Eu usei scikit-learn como segunda opinião estatística. A regra trata o que o PDF declara; o modelo procura preço estranho que o PDF não avisou. Quem decide continua sendo a pessoa.
