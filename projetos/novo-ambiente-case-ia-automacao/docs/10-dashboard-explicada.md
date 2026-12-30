# Dashboard explicada

## Por que a dashboard existe

A dashboard é a vitrine visual do case. Ela não substitui o PDF, a planilha, o SQL nem o código. Ela mostra, em uma página, o resultado para decidir: fonte, indicadores, calculadora, condições gerais, exceções e tabela de preços com regras aplicadas.

## Começo da página

O topo responde três perguntas:

1. Qual é o problema? Tabelas de preço em PDF chegam todo mês em formatos diferentes e hoje são digitadas manualmente.
2. Qual é a solução? A IA lê e organiza; a regra valida; a pessoa decide a exceção.
3. Qual foi o resultado? 104 itens, 90 prontos, 14 em decisão humana e 86,5% de automação inicial.

## Fonte

A fonte é o PDF fictício da Oficina Modelo Móveis, tabela nº 27, vigência a partir de 04/01/2027, com 5 páginas. A página 5 é escaneada, foi lida por OCR/visão e ficou marcada para conferência.

## Calculadora

A calculadora permite escolher produto/variação e aplicar as regras do fornecedor: IPI de 5%, desconto à vista de 3%, COM Grade 1 + 8% e frete fora do Rio à parte. Ela mostra preço base, preço final, sinal de 30%, saldo, frete e prazo.

## Condições gerais

Preço base não é preço final. IPI, frete, prazo, sinal, desconto, COM, medidas e vigência são camadas separadas. Nenhuma regra sobrescreve o preço de tabela.

## Exceções

Status em linguagem simples:

- ok: pronto para publicar.
- review: pessoa decide.
- promotion: preço com validade.
- on_request: sob consulta.
- unavailable: grade indisponível.

## Tabela final

A tabela mostra os 104 itens com preço base, com IPI, à vista, sinal de 30%, COM e status. É a ponte entre áreas: compras, financeiro, comercial e operação olham a mesma base.

## Páginas de apoio

- Dados e decisão: fila humana e regra de status.
- SQL visual: modelo, cardinalidades e processo.
- Power BI visual: modelo, DAX e desenho do relatório.
- scikit-learn e matplotlib: gráficos e sinalização de preço fora do padrão.


## Por que o clique muda o preço

Cada botão aplica uma regra do fornecedor sobre a mesma base: IPI soma 5%, à vista reduz 3%, COM troca a referência para Grade 1 + 8%, fora do Rio sinaliza frete à parte. Sinal de 30% e saldo recalculam sobre o preço final. A calculadora existe para comercial, financeiro e operação enxergarem a mesma decisão.
