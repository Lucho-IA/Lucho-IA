# Guia de leitura — comece aqui

Este guia mostra a ordem certa para entender o projeto sem misturar temas. Cada parte tem uma função: pedido, discovery, desenho, código, dados, SQL, dashboard e apresentação.

## 1. Entenda o pedido

Arquivo: `docs/00-orientacoes-do-case.md`

Problema: tabelas de preço em PDF chegam todo mês em formatos diferentes e hoje são conferidas e digitadas manualmente.

Pedido: discovery, desenho da solução e protótipo que lê o PDF e gera planilha com produto, variação e preço.

## 2. Discovery

Arquivo: `docs/01-discovery.md`

Quem entrevistar, o que medir e como provar ganho antes de automatizar.

## 3. Desenho da solução

Arquivo: `docs/02-desenho-solucao.md`

Arquitetura do fluxo: PDF → leitura → interpretação → validação → revisão humana → base validada.

## 4. Condições gerais como regra de negócio

Arquivos: `docs/03-apresentacao-20min.md` e `docs/06-condicoes-gerais-e-sql.md`

IPI, frete, prazo, sinal, desconto, COM, medidas e vigência são regras separadas do preço base.

## 5. Protótipo e código explicado

Arquivos: `src/extract_prices.py`, `docs/04-codigo-explicado.md` e `docs/05-caminho-do-codigo.md`

Leia como uma coisa só: etapa, função, entrada, saída e decisão. Python lê o PDF, interpreta produto/variação/preço, valida exceção e gera os arquivos.

## 6. Dados gerados

Pasta: `output/`

- `prices.csv`: base geral importada.
- `prices_enriched.csv`: preço base com regras aplicadas.
- `human_review.csv`: exceções para decisão humana.
- `prices.xlsx`: mesa de decisão.
- `summary.json`: recibo da execução.

## 7. SQL e modelo

Arquivos: `sql/` e `docs/07-tabelas-codigo-modelo.md`

Modelo, tabelas, chaves, constraints, cardinalidades, processo e consultas.

## 8. Etapas explicadas

Arquivo: `docs/08-etapas-explicadas.md`

Resumo das funções e ferramentas sem repetir o código inteiro.

## 9. Revisão final

Arquivo: `docs/09-revisao-final-e-apresentacao.md`

Revisão do que foi montado, do que mudou, das ferramentas usadas e da dashboard aplicada.

## 10. Dashboard e painel

Arquivos: `dashboard/index.html`, `dashboard/painel/index.html` e `docs/10-dashboard-explicada.md`

Dashboard é a vitrine visual de decisão: fonte, gráficos, calculadora, condições gerais, exceções e tabela final.

## 11. Apresentação final

Arquivos: `docs/03-apresentacao-20min.md` e `output/apresentacao-final-novo-ambiente.pptx`

Fio: problema → discovery → desenho → condições gerais → protótipo → resultado → exceções → calculadora → áreas → arquitetura → piloto → fechamento.

## Frase central

A IA lê e organiza; a regra valida; a pessoa decide a exceção.
