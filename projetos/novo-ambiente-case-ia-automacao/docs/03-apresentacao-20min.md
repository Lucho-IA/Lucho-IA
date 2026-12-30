# Apresentação do case — 20 minutos

## Fio da apresentação

O e-mail pediu três coisas: discovery, desenho da solução e protótipo que lê o PDF e gera planilha com produto, variação e preço. As condições gerais entram como regra de negócio em todas as etapas, porque preço de tabela não é preço final.

Frase central: **a IA lê e organiza; a regra valida; a pessoa decide a exceção.**

## 1. Problema — 2 minutos

Todo mês chegam tabelas de preço de fornecedores em PDF, cada uma em um formato. Hoje alguém confere e digita os preços. O risco não é só tempo: é publicar preço errado, perder correção impressa, ignorar promoção com validade ou tratar sob consulta como preço.

No PDF de exemplo, a tabela nº 27 tem 5 páginas, página em duas colunas, página escaneada, correção, outlier, promoção, item fora de linha, sob consulta, grade indisponível e condições gerais.

## 2. Discovery — 4 minutos

Quem eu entrevistaria: compras, comercial/orçamento, financeiro, operação/estoque e quem hoje digita a tabela.

O que eu mediria: quantas tabelas chegam por mês, quantos itens por tabela, tempo de digitação e conferência, taxa de erro, retrabalho, exceções mais comuns, impacto de preço errado no orçamento e tempo até a tabela ficar utilizável.

Pergunta de discovery que amarra as condições gerais: quando o preço sai da tabela e vira pedido, quem aplica IPI, frete, sinal, desconto, tecido COM, prazo de produção e vigência?

## 3. Desenho da solução — 4 minutos

Fluxo: PDF chega -> Python lê texto, coordenadas e página escaneada -> regras interpretam produto, variação e preço -> validações separam pronto de exceção -> pessoa decide a fila de revisão -> base validada alimenta Excel, SQL, dashboard e Power BI.

Onde entra IA: leitura de layout novo, OCR/visão da página escaneada, classificação e sinalização de preço fora do padrão.

Onde entra regra: correção impressa, promoção com validade, sob consulta, grade indisponível, outlier, vigência e condições gerais.

Onde entra pessoa: aprovar exceção, confirmar correção, decidir outlier, consultar fornecedor e liberar publicação.

## 4. Condições gerais como regra — 2 minutos

1. Preço em R$, por unidade, sem IPI. IPI de 5% é camada separada na nota.
2. Preço para entrega no Rio. Fora do Rio, frete é cotado à parte.
3. Produção de 45 dias úteis só após confirmação do pedido e pagamento do sinal.
4. Pagamento: 30% de sinal, restante na entrega. Desconto de 3% à vista é regra do pedido, não da tabela.
5. Tecido do cliente COM: Grade 1 + 8%, com envio de 10% a mais de tecido.
6. Medidas em cm, largura x profundidade x altura, variação de até 2 cm.
7. Vale a tabela vigente na data do pedido. Por isso a base guarda vigência e histórico.

Regra de ouro: nenhuma ferramenta sobrescreve o preço de tabela. IPI, frete, desconto, sinal e COM são cálculos ou alertas separados.

## 5. Protótipo e código — 6 minutos

### Etapa A — Python lê o PDF

Arquivo: `src/extract_prices.py`.

O que mostrar na tela: `extract_pages` lê texto e coordenadas com pdfplumber; `extract_column_blocks` separa a página em duas colunas; a página 5 escaneada entra por OCR/visão e fica marcada para conferência.

Fala simples: primeiro eu transformo PDF em texto organizado, sem ainda decidir preço.

### Etapa B — Python interpreta produto, variação e preço

Funções: `parse_grade_table`, `parse_dotted`, `parse_simple_lines`, `split_product_config` e `parse_brl`.

O que mostrar: grade vira variação, produto herdado é reaproveitado nas linhas seguintes, preço brasileiro vira número, traço vira grade indisponível e sob consulta fica sem preço inventado.

### Etapa C — Regra valida e separa exceção

Funções: `apply_corrections` e `flag_outliers`.

Exemplos para mostrar: CAM-01 couro corrigido de R$ 7.490,00 para R$ 7.940,00; JAT-02 Grade 2 a R$ 1.389,00 sinalizado como outlier; ALE-65 em promoção até 31/01/2027; QUA-45 fora de linha; IPE-01 e ARD-160 sob consulta.

Resultado: 104 itens, 90 prontos e 14 em revisão humana.

### Etapa D — CSV geral e Excel de decisão

Arquivo geral importado: `output/prices.csv`. Ele alimenta Excel, SQL, Power BI e dashboard. Se a decisão falhar ali, falha em tudo.

Excel: `output/prices.xlsx`, com Preços, Revisão humana, Leia-me, Regras de decisão, Condições gerais e Dicionário.

Status decide a publicação: `ok` publica; `review` pessoa decide; `promotion` publica com validade; `on_request` consulta fornecedor; `unavailable` não publica preço.

### Etapa E — scikit-learn e matplotlib

Arquivo: `src/ml_analysis.py`. Saída: `output/ml-analysis.md` e gráficos em `output/`.

matplotlib gera os gráficos de status e preço médio por grade que aparecem na dashboard.

scikit-learn entra como apoio de revisão, não como decisão automática. O `IsolationForest` compara cada preço com a mediana do próprio produto e sinaliza preço fora do padrão. Ele encontrou JAT-02 a R$ 1.389,00, além de CAM-01 e JUC-01 em couro, já em revisão. A regressão linear estima que cada grade acima soma em média R$ 1.189,88 ao preço.

Fala simples: o ML levanta a mão e diz “olha isso aqui”; quem decide continua sendo a pessoa.

### Etapa F — SQL organiza para consulta

Pasta: `sql/`, com `schema.sql`, `load_prices.py` e `queries.sql`.

O SQL guarda fornecedor, produto, item de preço, condições gerais, fila de revisão e histórico. Chaves primárias, chaves estrangeiras, `UNIQUE` e `CHECK` preservam a origem e impedem duplicidade ou preço em branco sem status que explique.

Consulta principal: preço vigente na data do pedido, com status e exceção separados.

### Etapa G — Dashboard HTML e Power BI

Dashboard: `dashboard/index.html`, publicada no GitHub Pages. Ela mostra fonte do PDF, 104 itens, 90 prontos, 14 em revisão, exceções, condições gerais e gráficos.

Power BI é variante separada em `powerbi/`: Power Query trata o CSV, DAX cria medidas e o relatório mostra a mesma regra de decisão sem misturar com Python.

## 6. Ganho, piloto e próximos passos — 2 minutos

Piloto com um fornecedor por um ciclo: medir tempo antes/depois, percentual automático, erro que escapou, exceções por tipo e custo por tabela.

Próximos passos: entrada por e-mail/Drive com n8n, Make ou Power Automate; tela de aprovação da fila humana; publicação por API no ERP/CRM; monitoramento de nova tabela e mudança de preço; treinamento da equipe.

Fechamento: eu não automatizei só a digitação. Eu organizei a regra do negócio para ganhar velocidade sem publicar preço errado em escala.


Documento de apoio com todas as etapas explicadas: `docs/08-etapas-explicadas.md`.


## JSON como recibo da execução

O `summary.json` entra na apresentação porque prova fonte, vigência, resultado 104/90/14, regra de decisão, condições gerais, exceções e ferramentas. CSV é a base geral; JSON é a ata da rodada.

## Código explicado dentro da apresentação

A parte de protótipo e código explicado é uma coisa só: etapa, função, entrada, saída e decisão. Python lê PDF, interpreta produto/variação/preço, valida exceção e gera CSV, Excel e JSON.
