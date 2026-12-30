# Condições gerais monitoradas e case SQL

## Revisão de Luiz Carlos

As condições gerais do PDF não são rodapé. Elas mudam preço final, prazo, pagamento e decisão de pedido. Por isso foram transformadas em regras monitoradas em todas as etapas: discovery, desenho da solução, código, planilha, dashboard, Power BI e SQL.

## Regras extraídas do PDF

1. Preços em R$, por unidade, sem IPI. IPI de 5% destacado na nota fiscal.
2. Preços para entrega na cidade do Rio de Janeiro. Outras cidades: frete cotado à parte.
3. Produção: 45 dias úteis após confirmação do pedido e pagamento do sinal.
4. Pagamento: 30% de sinal e restante na entrega. Desconto de 3% para pagamento à vista.
5. Tecido do cliente COM: usar preço da Grade 1 e somar 8%. Cliente envia 10% a mais de tecido.
6. Medidas em centímetros, com variação de até 2 cm.
7. Preços sujeitos a alteração sem aviso. Vale a tabela vigente na data do pedido.

## Como cada etapa trata a regra

- Discovery: financeiro valida IPI, frete, sinal, desconto e tabela vigente; operações valida prazo, tecido COM e tolerância de medida.
- Desenho da solução: preço de tabela nunca é sobrescrito por IPI, desconto ou frete. Cada condição vira cálculo ou alerta separado.
- Código Python: extrai produto, variação, preço, status e observação; exceções vão para revisão humana.
- Planilha: 104 itens produto/variação/preço; 90 prontos e 14 em revisão humana.
- Dashboard: mostra itens, exceções, promoção, correção, outlier, sob consulta, indisponível e condições gerais.
- Power BI: analisa a mesma base separadamente, com Power Query e DAX.
- SQL: organiza a base para consulta, histórico, vigência e simulação de pedido.

## Por que 104 itens

São 24 produtos e 104 combinações de produto + variação + preço. A fila de revisão humana tem 14 itens. Preço em branco aparece quando o documento diz "sob consulta" ou marca grade indisponível com "—"; nesses casos o status explica o branco.

## Case SQL

Arquivos:

- `sql/schema.sql`: tabelas de fornecedor, produtos, itens de preço, condições gerais e fila de revisão humana.
- `sql/load_prices.py`: carrega `output/prices.csv` para `output/prices.db`.
- `sql/queries.sql`: consultas de resumo, revisão humana, IPI separado, tecido COM, simulação de pagamento, preços em branco explicados e condições gerais.

Consultas principais:

- resumo por status;
- fila de revisão humana;
- preço com IPI calculado separadamente;
- preço COM a partir da Grade 1 + 8%;
- simulação de sinal de 30%, saldo na entrega e desconto de 3% à vista;
- preços em branco agrupados por status;
- condições gerais como regras monitoradas.

## Conclusão da revisão

Para o case, o protótipo estava completo. Para operação, faltavam condições gerais calculáveis e camada SQL. Essa revisão fecha essa lacuna localmente, sem alterar a entrega já enviada e sem publicar no GitHub sem aprovação de Luiz Carlos.
