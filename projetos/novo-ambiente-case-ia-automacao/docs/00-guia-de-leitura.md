# Guia de leitura — comece aqui

Você não precisa ler tudo de uma vez. Siga esta ordem:

## 1. Entenda o case em 2 minutos
Leia o `README.md` da pasta do projeto. Ele resume o problema, as entregas e o resultado: 104 itens extraídos, 90 prontos e 14 para revisão humana.

## 2. Resposta 1 do case — discovery
Arquivo: `docs/01-discovery.md`
Responde: quem entrevistar, o que medir e como provar o ganho antes de automatizar.

## 3. Resposta 2 do case — desenho da solução
Arquivo: `docs/02-desenho-solucao.md`
Responde: onde entra a IA, onde entra a conferência humana e como o fluxo funciona de ponta a ponta.

## 4. Resposta 3 do case — protótipo
Arquivo: `src/extract_prices.py`
É o script em Python que lê o PDF e gera a planilha. Você não precisa decorar o código: saiba explicar a entrada (PDF), o processamento (leitura, normalização e validação) e a saída (planilha com fila de revisão).

## 5. Resultado para conferir
Pasta: `output/`
- `prices.csv` — todos os itens produto/variação/preço.
- `human_review.csv` — só o que precisa de conferência, com o motivo.
- `summary.json` — contadores do processamento.

## 6. Para apresentar
Arquivo: `docs/03-apresentacao-20min.md`
Roteiro minuto a minuto da entrevista com o gestor.

## 7. Carta
Arquivo: `docs/carta-apresentacao.md`
Carta no seu modelo, adaptada para esta vaga.

## Frase que resume tudo
"A IA lê e organiza; a regra valida; a pessoa decide a exceção. Assim a gente ganha velocidade sem publicar preço errado em escala."


Documento de apoio com todas as etapas explicadas: `docs/08-etapas-explicadas.md`.
