# Etapas explicadas do projeto

Este documento amarra o e-mail do case, as condições gerais do PDF e todas as ferramentas criadas. A ideia é simples: cada etapa tem entrada, código ou arquivo, regra de decisão e saída. Nada fica solto.

## O que foi pedido

Problema: todo mês chegam tabelas de preço de fornecedores em PDF, cada uma em um formato. Hoje alguém confere e digita os preços.

Pedidos do e-mail:

1. Discovery: quem entrevistar e o que medir.
2. Desenho da solução: onde entra IA e onde entra conferência humana.
3. Protótipo: ler o PDF de exemplo e gerar planilha com produto, variação e preço.

## Condições gerais que viram regra

1. Preços em R$, por unidade, sem IPI. IPI de 5% destacado na nota.
2. Preços para entrega no Rio de Janeiro. Outras cidades: frete cotado à parte.
3. Produção de 45 dias úteis após confirmação do pedido e pagamento do sinal.
4. Pagamento: 30% de sinal e restante na entrega. Desconto de 3% à vista.
5. Tecido do cliente COM: Grade 1 + 8%. Cliente envia 10% a mais de tecido.
6. Medidas em cm, largura x profundidade x altura, variação de até 2 cm.
7. Preços sujeitos a alteração sem aviso. Vale a tabela vigente na data do pedido.

Regra de ouro: preço de tabela nunca é sobrescrito. IPI, frete, desconto, sinal e COM são camadas separadas de cálculo, alerta ou decisão.

## Etapa 1 — Discovery

Arquivo: `docs/01-discovery.md`.

Entrada: processo manual atual. Saída: quem entrevistar, o que medir e onde automatizar primeiro.

Quem entrevistar: compras, comercial/orçamento, financeiro, operação/estoque e quem digita a tabela.

O que medir: volume de tabelas, itens por tabela, tempo de digitação, tempo de conferência, erro, retrabalho, exceção, impacto no orçamento e tempo até publicar.

Como explicar: antes de automatizar, eu descubro onde o erro nasce e quanto custa.

## Etapa 2 — Desenho da solução

Arquivo: `docs/02-desenho-solucao.md`.

Entrada: discovery. Saída: fluxo com IA, regra e pessoa.

Fluxo: PDF -> leitura -> interpretação -> validação -> revisão humana -> base validada -> Excel, SQL, dashboard e Power BI.

IA entra na leitura de layout, OCR/visão e sinalização. Regra entra em correção, promoção, sob consulta, outlier, vigência e condições gerais. Pessoa decide exceção e libera publicação.

## Etapa 3 — Python lê o PDF

Arquivo: `src/extract_prices.py`.

Entrada: `data/tabela-precos-exemplo.pdf` e `data/pagina-5-ocr.txt`.

Código principal:

```python
def extract_pages(pdf_path):
    # lê texto e coordenadas com pdfplumber
    ...

def extract_column_blocks(words):
    # separa página em duas colunas pelas coordenadas
    ...
```

O que acontece: páginas com texto são lidas por pdfplumber; a página em duas colunas é separada por coordenada; a página 5 escaneada entra por OCR/visão e fica marcada para conferência.

Saída: texto organizado por página e bloco, ainda sem publicar preço.

## Etapa 4 — Python interpreta produto, variação e preço

Arquivo: `src/extract_prices.py`.

Código principal:

```python
def parse_brl(text):
    # transforma preço brasileiro em número
    ...

def parse_grade_table(lines):
    # transforma grades em variações do mesmo produto
    ...

def parse_dotted(lines):
    # lê linhas com pontilhado entre item e preço
    ...
```

O que acontece: produto herdado é reaproveitado, grade vira variação, preço vira número, traço vira grade indisponível e sob consulta fica sem preço inventado.

Saída: itens estruturados com código, produto, variação, medidas, preço, página e fonte.

## Etapa 5 — Regra valida e separa exceção

Arquivo: `src/extract_prices.py`.

Código principal:

```python
def apply_corrections(items):
    # aplica correção impressa e marca saída de linha
    ...

def flag_outliers(items):
    # sinaliza preço fora do padrão sem corrigir sozinho
    ...
```

Exemplos: CAM-01 couro corrigido para R$ 7.940,00; JAT-02 Grade 2 sinalizado a R$ 1.389,00; ALE-65 em promoção; QUA-45 fora de linha; sob consulta e grade indisponível sem preço.

Saída: 104 itens, 90 prontos e 14 em revisão humana.

## Etapa 6 — CSV geral importado

Arquivo: `output/prices.csv`.

Este é o arquivo geral que alimenta as outras ferramentas. Ele carrega produto, variação, preço, status, observação, página e fonte.

Regra de decisão pelo status:

- `ok`: publica.
- `review`: pessoa decide.
- `promotion`: publica com validade.
- `on_request`: consulta fornecedor.
- `unavailable`: não publica preço.

Se a decisão falhar no CSV, falha no Excel, SQL, Power BI e dashboard. Por isso status e observação fazem parte do dado, não são enfeite.

## Etapa 7 — Excel para decisão humana

Arquivo: `output/prices.xlsx`.

Abas: Preços, Revisão humana, Leia-me, Regras de decisão, Condições gerais e Dicionário.

Como explicar: o Excel é a mesa de decisão. A pessoa vê o item, o motivo da exceção, a regra aplicável e decide sem apagar a origem do dado.

## Etapa 7B — JSON como recibo da execução

Arquivo: `output/summary.json`.

O JSON não é só um resumo de contagem. Ele é o recibo legível por máquina da execução: fonte do PDF, vigência, resultado 104/90/14, regra de decisão por status, condições gerais, exceções encontradas, ferramentas usadas e motivo de cada camada.

Por quê: outro sistema, auditoria ou pessoa consegue conferir o que aconteceu sem abrir a planilha. Se o CSV é a base geral importada, o JSON é a ata da rodada.

## Etapa 8 — scikit-learn e matplotlib

Arquivo: `src/ml_analysis.py`. Saída: `output/ml-analysis.md`, `output/chart-status.png` e `output/chart-price-by-grade.png`.

matplotlib gera gráficos de itens por status e preço médio por grade.

scikit-learn usa `IsolationForest` para comparar cada preço com a mediana do próprio produto:

```python
X = [[price / median_price_of_product]]
model = IsolationForest(contamination=0.03, random_state=42)
labels = model.fit_predict(X)
```

Resultado: 100 itens com preço analisados; outliers sinalizados em CAM-01 couro, JAT-02 Grade 2 e JUC-01 couro. Regressão linear estima R$ 1.189,88 a mais por grade.

Como explicar: o ML não decide preço. Ele levanta a mão para a pessoa olhar.

## Etapa 9 — SQL organiza e protege a base

Pasta: `sql/`.

Arquivos: `schema.sql` cria tabelas e constraints; `load_prices.py` carrega o CSV; `queries.sql` organiza consultas por pergunta de negócio.

Tabelas: fornecedores, produtos, itens de preço, condições gerais, fila de revisão humana e histórico de preços.

Proteções: chave primária, chave estrangeira, `UNIQUE`, `CHECK`, status controlado, preço positivo, moeda BRL, medidas em cm e tolerância de 2 cm.

Consulta principal: qual preço vale na data do pedido, com vigência, status e exceção separados.

## Etapa 10 — Dashboard HTML

Arquivo: `dashboard/index.html`.

A dashboard mostra a fonte do PDF, tabela nº 27, vigência, 104 itens, 90 prontos, 14 em revisão, exceções, condições gerais e gráficos.

Como explicar: dashboard é vitrine de decisão, não fonte da verdade. A fonte é o PDF; a base validada é o CSV/SQL.

## Etapa 11 — Power BI separado

Pasta: `powerbi/`.

Arquivos: `power-query.m` trata o CSV, `measures.dax` cria medidas, `dashboard.md` desenha o relatório e `00-caminho-do-power-bi.md` explica o caminho.

Power BI não substitui Python. Python lê e valida; Power BI apresenta indicadores para gestão.

## Etapa 12 — Apresentação de 20 minutos

Arquivo: `docs/03-apresentacao-20min.md`.

Ordem: problema, discovery, desenho, condições gerais, protótipo com código por etapa, ganho, piloto e próximos passos.

Fechamento: a IA lê e organiza; a regra valida; a pessoa decide a exceção.
