# Dashboard Power BI — desenho das páginas

## Página 1 · Visão geral
- Cartões no topo: Total de Itens (104), Itens Prontos (90), Fila de Revisao (14), Pct Automatico (86,5%).
- Barras por status: ok, revisar, promocao, sob_consulta, indisponivel.
- Barras por faixa_preco e por página do PDF (mostra onde a exceção nasce).
- Segmentadores: produto, status e fonte (texto, OCR, correção).

## Página 2 · Revisão humana
- Tabela com código, produto, variação, preço, preço original, status, observação e página.
- Formatação condicional: revisar em amarelo, promoção em azul, sob consulta em cinza.
- É a tela que Compras usa para aprovar ou corrigir antes de publicar.

## Página 3 · Preços por produto
- Matriz produto × variação com preço, filtro por código e grade.
- Cartões de Preco Medio, Minimo e Maximo conforme o filtro.
- Comparativo entre grades do mesmo produto para enxergar outlier.

## Leitura para leigos
Verde/pronto é o que a automação resolveu sozinha. Amarelo é onde a pessoa decide. O dashboard não publica preço: ele mostra, com motivo, o que precisa de conferência.

## Precisão da fonte

Fonte: PDF fictício da tabela nº 27, vigência 04/01/2027. Base com 104 itens, 90 prontos e 14 em revisão humana. Branco significa sob consulta ou grade indisponível.
