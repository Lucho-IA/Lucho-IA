# Case Novo Ambiente — automação de tabelas de preço com IA

Eu construí este protótipo para o case de Analista de IA e Automação de Processos: tabelas de preço chegam em PDF, cada uma em um formato, e hoje alguém confere e digita os preços.

A solução responde às três perguntas do e-mail: discovery, desenho da solução com IA e conferência humana, e protótipo que lê o PDF e gera planilha com produto, variação e preço.

Princípio: **a IA lê e organiza; a regra valida; a pessoa decide a exceção.**

## Ferramentas que usei

- **Python**: leitura do PDF, interpretação, validação e geração da planilha.
- **pdfplumber**: texto e coordenadas do PDF.
- **OCR/visão**: página escaneada marcada para conferência.
- **openpyxl**: planilha Excel.
- **scikit-learn e matplotlib**: preço fora do padrão e gráficos.
- **SQL/SQLite**: base organizada com chaves, constraints, vigência, histórico e revisão humana.
- **Power BI**: variante separada com Power Query e DAX.
- **HTML/GitHub Pages**: dashboard pública.

## Fonte e resultado

PDF fictício da tabela nº 27 da Oficina Modelo Móveis, vigência a partir de 04/01/2027. Resultado: 104 itens produto/variação/preço, 90 prontos e 14 em revisão humana. Preço em branco significa sob consulta ou grade indisponível no documento.

## Condições gerais em todas as etapas

Preços em R$ por unidade, sem IPI de 5%. Entrega no Rio; frete fora do Rio à parte. Produção de 45 dias úteis após confirmação e sinal. Pagamento com 30% de sinal, restante na entrega e desconto de 3% à vista. Tecido do cliente COM: Grade 1 + 8%. Medidas em cm, variação de até 2 cm. Vale a tabela vigente na data do pedido. Essas regras aparecem no discovery, desenho, código, planilha, SQL, dashboard e Power BI, sem sobrescrever o preço de tabela.

---

# Case Novo Ambiente — IA e Automação de Processos

Protótipo e planejamento para o case prático de **Analista de IA e Automação de Processos**: todo mês chegam tabelas de preço de fornecedores em PDF, cada uma num formato, e hoje alguém confere e digita os preços.

**Autor:** Luiz Carlos de Sá Peixoto Uchoa Junior

## Comece aqui
Novo no projeto? Leia primeiro o [guia de leitura](docs/00-guia-de-leitura.md): ele mostra a ordem certa para entender tudo sem se perder.

## Entregas
1. **Discovery** — quem entrevistar e o que medir: [`docs/01-discovery.md`](docs/01-discovery.md)
2. **Desenho da solução** — onde entra IA e onde entra conferência humana: [`docs/02-desenho-solucao.md`](docs/02-desenho-solucao.md)
3. **Protótipo em Python** — lê o PDF de exemplo e gera planilha com produto, variação e preço: [`src/extract_prices.py`](src/extract_prices.py)
4. **Apresentação de 20 minutos** (roteiro): [`docs/03-apresentacao-20min.md`](docs/03-apresentacao-20min.md)
5. **scikit-learn e matplotlib**: [`src/ml_analysis.py`](src/ml_analysis.py) e saída em [`output/ml-analysis.md`](output/ml-analysis.md)
6. **SQL**: [`sql/`](sql/) · **Dashboard**: [`dashboard/index.html`](dashboard/index.html) · **Power BI**: [`powerbi/`](powerbi/)
5. **Carta de apresentação** no modelo do candidato: [`docs/carta-apresentacao.md`](docs/carta-apresentacao.md)

## Etapas explicadas

Documento que amarra e-mail, condições gerais, código e ferramentas: [`docs/08-etapas-explicadas.md`](docs/08-etapas-explicadas.md).

## Revisão final e apresentação

[`docs/09-revisao-final-e-apresentacao.md`](docs/09-revisao-final-e-apresentacao.md)

## Dashboard explicada

[`docs/10-dashboard-explicada.md`](docs/10-dashboard-explicada.md)

## Resultado no PDF de exemplo
- **104 itens** produto/variação/preço extraídos das 5 páginas (inclui a página 5 escaneada, lida via OCR/visão e marcada para conferência).
- **90 itens prontos** e **14 na fila de revisão humana** — nada é "corrigido" em silêncio.
- Armadilhas do documento tratadas explicitamente:
  - correção impressa que vale sobre a tabela (CAM-01 couro: R$ 7.490,00 → R$ 7.940,00);
  - outlier provável erro de digitação (JAT-02 Grade 2: R$ 1.389,00 entre R$ 12.950,00 e R$ 15.210,00) — sinalizado, não alterado;
  - promoção com validade (ALE-65 Freijó: R$ 1.390,00 até 31/01/2027; depois R$ 1.650,00);
  - item que sai de linha (QUA-45 Travertino, até 31/03/2027);
  - "sob consulta" e grade indisponível ("—") sem preço inventado;
  - página em duas colunas separada por coordenadas; produto herdado nas linhas seguintes.

## Como rodar
```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/extract_prices.py data/tabela-precos-exemplo.pdf \
  --ocr-text data/pagina-5-ocr.txt --out output
.venv/bin/python -m unittest discover -s tests -v
```
Saídas em `output/`: `prices.xlsx` (abas Preços, Revisão humana e Leia-me), `prices.csv`, `human_review.csv` e `summary.json`.

> O PDF de exemplo tem dados fictícios, criados para o case. Em produção, o `--ocr-text` é substituído por Tesseract ou modelo de visão, e a entrada chega por e-mail/Drive via n8n, Make ou Power Automate (ver desenho da solução).

## Ferramentas usadas
Python, pdfplumber (texto e coordenadas), openpyxl (planilha), OCR/visão para página escaneada, regras determinísticas de validação (correções, outlier, promoção, sob consulta) e fila de revisão humana. IA entra na leitura de layouts novos e na classificação; preço só é publicado após validação por regra ou conferência humana.

## Revisão local: condições gerais e SQL

Após revisão de Luiz Carlos, as condições gerais do PDF foram transformadas em regras monitoradas e foi criada uma camada SQL local em `sql/`, com `schema.sql`, `load_prices.py` e `queries.sql`. A base `output/prices.db` carrega 104 itens e 14 exceções para revisão humana. Documento da revisão: `docs/06-condicoes-gerais-e-sql.md`.
