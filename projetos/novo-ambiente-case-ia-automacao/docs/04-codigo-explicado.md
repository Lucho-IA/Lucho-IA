# Código explicado para leigos — como no VS Code

Abra `src/extract_prices.py` no VS Code e acompanhe pelos números de linha. O programa tem 434 linhas, mas a ideia cabe em 4 etapas:

```
PDF ──► 1. LER ──► 2. INTERPRETAR ──► 3. DECIDIR ──► 4. MOSTRAR (planilha/dashboard)
```

## Etapa 1 — Ler o PDF (linhas 61 a 75 e 156 a 178)
- `extract_pages` (linha 61): abre o PDF com a biblioteca **pdfplumber** e pega o texto de cada página. Se a biblioteca não estiver instalada, usa o comando `pdftotext`.
- `extract_column_blocks` (linha 156): a página 4 tem **duas colunas**. Esta função usa as coordenadas de cada palavra para separar coluna esquerda e direita, senão os produtos se misturam.
- Página escaneada (página 5) não tem texto: o programa detecta isso na linha 399 e pede o texto de OCR, que entra pela opção `--ocr-text`.

## Etapa 2 — Interpretar (linhas 25 a 59, 77 a 144, 180 a 270)
Antes de ler, o programa aprende os "desenhos" que procura (linhas 25 a 35):
- linha 25: as grades de tecido (Grade 1, 2, 3, 4 e Couro);
- linha 26: como é um código de produto, ex.: `JAT-01`;
- linha 27: como é um preço brasileiro, ex.: `12.950,00`;
- linha 28: como é uma medida, ex.: `220 × 95 × 80`.

Depois, três leitores especializados:
- `parse_grade_table` (linha 88): lê as tabelas de estofados. Para cada código, separa produto, configuração, medida e os 5 preços. Se a linha seguinte não repete o nome do produto, ele **herda** o nome anterior (`split_product_config`, linha 77).
- `parse_dotted` (linha 180): lê as linhas com pontilhado, ex.: `Freijó ........ R$ 6.850,00`, resolvendo a qual produto cada variação pertence.
- `parse_simple_lines` (linha 243): lê linhas simples vindas do OCR da página escaneada.
- `parse_brl` (linha 51): transforma o texto `12.950,00` no número `12950.0` que a planilha entende. Se estiver `—` ou `sob consulta`, devolve "sem preço" em vez de inventar valor.
- `class Item` (linha 38): é a fichinha de cada linha da planilha — código, produto, variação, preço, página de origem e status.

## Etapa 3 — Decidir (linhas 272 a 315) — aqui mora a segurança
- `apply_corrections` (linha 272): se o próprio PDF traz uma correção ("vale sobre o impresso"), o programa aplica e **registra o antes e o depois**. Ex.: Cambará couro R$ 7.490,00 → R$ 7.940,00.
- `flag_outliers` (linha 296): compara cada preço com os irmãos do mesmo produto. Se um preço estiver abaixo da metade da mediana, marca como **revisar**. Ex.: Jatobá Grade 2 a R$ 1.389,00 entre R$ 12.950,00 e R$ 15.210,00 — provável dígito faltante. O programa **não corrige**: quem decide é a pessoa.
- Promoção com validade, "sob consulta", grade indisponível e item fora de linha também vão para a fila de revisão, cada um com o motivo escrito.

Regra de ouro do programa: **a máquina lê e organiza; a regra valida; a pessoa decide a exceção.**

## Etapa 4 — Mostrar: planilha e dashboard (linhas 317 a 382)
`write_outputs` (linha 317) gera:
- `prices.xlsx` com 3 abas: **Preços** (tudo), **Revisão humana** (só exceções, destacadas em amarelo) e **Leia-me**;
- `prices.csv` e `human_review.csv` para outros sistemas consumirem;
- `summary.json`, o "dashboard" em números: total de itens, quantos prontos, quantos em revisão e quais correções foram aplicadas.

## Quem comanda tudo (linhas 384 a 434)
`main` (linha 384) é o maestro: recebe o PDF, chama ler → interpretar → decidir → mostrar, remove duplicidades e imprime o placar final:

```
104 itens extraídos · 14 para revisão humana
```

## Dashboard do resultado no PDF de exemplo
| Indicador | Valor |
|---|---|
| Páginas lidas | 5 (1 escaneada, via OCR) |
| Itens produto/variação/preço | 104 |
| Prontos sem toque humano | 90 |
| Fila de revisão humana | 14 |
| Correções aplicadas do documento | 1 |
| Outliers sinalizados | 1 |
| Promoções com validade | 1 |
| Sob consulta / indisponível | 2 / 2 |

## Regra em todo o código

Python extrai e valida; SQL guarda com constraints; dashboard e Power BI mostram. IPI, frete, desconto, sinal e COM são camadas separadas do preço de tabela.
