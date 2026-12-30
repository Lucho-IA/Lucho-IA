# Orientações do case — Novo Ambiente

## A vaga
**Analista de IA e Automação de Processos.** A Novo Ambiente vende mobiliário de alto padrão para residências, escritórios de arquitetura e empresas, com lojas e centros de distribuição no Rio de Janeiro e em São Paulo. Já usa agentes de IA no comercial e na gestão e quer levar automação a compras, estoque, expedição, montagem, financeiro e atendimento.

Busca uma pessoa que descubra onde está o trabalho manual, construa a automação ou o agente de IA que resolve e meça o ganho.

### Atividades da vaga
- Entrevistar as áreas e acompanhar a operação para mapear processos, medir volume, tempo e erro, e priorizar o que automatizar.
- Construir automações com n8n, Make ou Power Automate e integrações por API entre sistemas, planilhas, e-mail e WhatsApp.
- Criar agentes com modelos de linguagem que consultam dados da empresa por MCP ou RAG.
- Colocar em produção com qualidade: testes, avaliação das respostas, revisão humana nos pontos críticos, monitoramento e controle de custo.
- Medir o antes e o depois com dados e mostrar o ganho de cada entrega.
- Treinar as equipes e acompanhar o uso até a automação virar rotina.

### Requisitos e desejáveis
Automações ou agentes de IA em uso numa empresa, com resultado demonstrável; ferramentas de automação e APIs REST, webhooks e JSON; Python ou JavaScript e SQL; mapeamento de processos com as áreas; pelo menos 3 anos de experiência profissional; superior completo ou em andamento em área correlata; comunicação escrita e presença na operação; viagens periódicas a São Paulo. Desejável: MCP, RAG e evals, painéis de indicadores, integração com ERP/WMS/CRM, varejo/distribuição/logística, LGPD em integrações e inglês para documentação técnica. Contrato PJ, remuneração de R$ 9.000 a R$ 12.000 por mês conforme experiência.

## O case prático (e-mail recebido em 28/12/2026)
**O problema.** Todo mês chegam tabelas de preço de fornecedores em PDF, cada uma num formato. Hoje alguém confere e digita os preços.

**O que foi pedido, em até 3 dias do recebimento:**
1. Como você faria o discovery desse processo: quem entrevistar e o que medir.
2. O desenho da solução, mostrando onde entra a IA e onde entra a conferência humana.
3. Um protótipo que leia o PDF de exemplo e gere uma planilha com produto, variação e preço.

O PDF de exemplo é uma tabela de preços fictícia; os dados foram inventados e não são de nenhum fornecedor real. Ferramentas, modelos de IA e linguagem são de livre escolha.

**Entrega:** pelo link do teste enviado no e-mail, informando a planilha gerada pelo protótipo, o material de apresentação, o link do código ou do fluxo e um resumo das ferramentas usadas. Quem seguir no processo apresenta o case em 20 minutos na entrevista com o gestor.

## Onde está cada resposta neste repositório
| Pedido | Arquivo |
|---|---|
| 1. Discovery | `docs/01-discovery.md` |
| 2. Desenho da solução | `docs/02-desenho-solucao.md` |
| 3. Protótipo em Python | `src/extrair_precos.py` |
| Planilha gerada | `output/precos.csv` e `output/revisao_humana.csv` |
| Material de apresentação | `docs/03-apresentacao-20min.md` |
| Resumo das ferramentas | `README.md` |
| PDF de exemplo | `data/` (ver `data/README.md`) |
