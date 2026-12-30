# Revisão final e apresentação

## Revisão por linguagem/ferramenta

### Python — `src/extract_prices.py`
Lê PDF com pdfplumber, separa duas colunas por coordenadas, usa OCR/visão na página escaneada, interpreta produto/variação/preço, aplica correção impressa, sinaliza outlier e gera CSV, Excel, JSON e fila humana. Testes unitários passam.

### Python ML — `src/ml_analysis.py`
matplotlib gera gráficos. scikit-learn usa IsolationForest para sinalizar preço fora do padrão e regressão linear como régua de sanidade por grade. Não decide nem corrige preço.

### CSV/Excel/JSON
`prices.csv` é a base geral importada. `prices_enriched.csv` acrescenta preço com IPI, à vista, sinal, saldo, COM e regras de frete/prazo/vigência. `prices.xlsx` é a mesa de decisão. `summary.json` é o recibo da execução.

### SQL — `sql/`
Schema com chaves, constraints, condições gerais, fila humana e histórico. Loader carrega 104 itens e 14 exceções. Queries respondem pronto, revisão, vigência, histórico e regra comercial.

### Power BI — `powerbi/`
Variante separada: Power Query trata CSV, DAX cria medidas e dashboard mostra gestão. Não substitui Python.

### HTML dashboard — `dashboard/index.html`
Vitrine visual pública com fonte, gráficos, alterações, condições gerais aplicadas e tabela de preço base com regras calculadas.

## Apresentação final de 20 minutos

1. Problema: PDF mensal em formatos diferentes e digitação manual.
2. Discovery: entrevistar compras, comercial, financeiro, operação e quem digita; medir volume, tempo, erro, exceção e custo.
3. Desenho: IA lê e organiza; regra valida; pessoa decide exceção.
4. Condições gerais: IPI, frete, prazo, sinal, desconto, COM, medidas e vigência como camadas separadas.
5. Protótipo: Python lê PDF, interpreta produto/variação/preço e gera planilha.
6. Resultado: 104 itens, 90 prontos, 14 em revisão humana.
7. Exceções: correção, outlier, promoção, fora de linha, sob consulta, indisponível e página escaneada.
8. Tabela aplicada: preço base, com IPI, à vista, sinal, COM e status.
9. scikit-learn: segunda opinião estatística, sem decidir preço.
10. SQL/Power BI/dashboard: organizar, consultar e visualizar para decisão.
11. Piloto: um fornecedor, um ciclo, medir tempo, automação, erro e custo.
12. Fechamento: velocidade sem publicar preço errado em escala.


## Revisão do que foi montado e mudado

Montado: discovery, desenho, protótipo Python, CSV geral, Excel de decisão, JSON recibo, SQL com cardinalidades, Power BI separado, scikit-learn/matplotlib, dashboard limpa com gráficos e calculadora, painel explicado e PowerPoint final.

Mudado após revisão de Luiz Carlos: condições gerais aplicadas na tabela, COM Grade 1 + 8%, dashboard reconstruída limpa, gráficos visíveis, status em linguagem simples, Power BI/SQL/ML visuais e apresentação como venda de sistema novo.
