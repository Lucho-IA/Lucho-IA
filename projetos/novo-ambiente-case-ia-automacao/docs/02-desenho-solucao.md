# 2. Desenho da solução — onde entra IA, onde entra humano

## Fluxo proposto (TO-BE)
```
E-mail/Drive/WhatsApp do fornecedor
        │
        ▼
[1] Ingestão (n8n/Make/Power Automate) — salva original, registra fornecedor, data e vigência
        │
        ▼
[2] Leitura — PDF com texto: parser por coordenadas | escaneado/foto: OCR ou modelo de visão
        │
        ▼
[3] IA de estruturação — identifica produto, variação, medida e preço em layout novo;
    propõe mapeamento para o cadastro interno (nunca publica sozinha)
        │
        ▼
[4] Validação determinística (regras, sem IA) — formato BRL, correção explícita,
    promoção/validade, sob consulta, indisponível, outlier, duplicidade, variação de preço vs. mês anterior
        │
        ├── passou ──────────────► [6] Publicação aprovada
        └── exceção ──► [5] Fila de revisão humana (planilha/tela com motivo, página e valor original)
                              │ aprova/corrige com registro de quem e quando
                              ▼
                        [6] Publicação — planilha oficial e/ou API para ERP/CRM, com versão e vigência
        │
        ▼
[7] Monitoramento — tempo, % automático, erro que escapou, custo por tabela; alerta se fornecedor mudar layout
```

## Onde entra IA
- Ler página escaneada/foto e layout nunca visto; sugerir produto/variação/preço com confiança.
- Classificar exceção e resumir a diferença para o revisor ("preço caiu 90%, provável dígito faltante").
- Sugerir mapeamento de código/variação do fornecedor para o cadastro interno.
- Responder consulta interna sobre a tabela vigente (agente com RAG sobre a base aprovada, citando vigência).

## Onde entra conferência humana (obrigatória)
- Outlier, correção impressa, promoção, sob consulta, item fora de linha e qualquer variação de preço acima do limite combinado com Compras.
- Primeiro mês de cada fornecedor novo e toda vez que o layout mudar.
- Publicação final: humano aprova a versão; a IA prepara, a regra valida, a pessoa decide.

## O que o protótipo já faz
Python + pdfplumber lê texto e coordenadas (separa a página em duas colunas), aceita texto OCR da página escaneada, normaliza BRL, aplica a correção explícita do documento, sinaliza outlier/promoção/sob consulta/indisponível e gera planilha com abas **Preços**, **Revisão humana** e **Leia-me**. No PDF de exemplo: 104 itens, 90 prontos, 14 para revisão.

## Produção, qualidade e custo
- Testes com tabelas antigas de cada fornecedor antes de ligar; conjunto de avaliação (evals) com gabarito conferido por humano.
- Registro de origem por linha: arquivo, página, fonte (texto/OCR/correção) e quem aprovou — rastreabilidade para auditoria.
- LGPD: tabela de fornecedor é dado comercial; acesso por perfil, original guardado, sem enviar dado interno ao modelo além do necessário.
- Custo controlado: parser determinístico primeiro (grátis); IA só na página difícil. Medir custo por tabela junto com o ganho.
- Treinamento da equipe e acompanhamento até virar rotina, com canal de exceção claro.

## Riscos e mitigação
| Risco | Mitigação |
|---|---|
| IA inventar preço | Preço só sai de regra ou aprovação; original sempre visível ao lado |
| Fornecedor mudar layout | Alerta de queda de confiança + volta para revisão total daquele fornecedor |
| Promoção vencida publicada | Validade como campo; publicação bloqueia item vencido |
| Erro do fornecedor (outlier) | Fila de revisão e confirmação com Compras/fornecedor, sem correção silenciosa |

## Revisão: regras calculáveis e SQL

Preço de tabela, IPI, frete, desconto e tecido COM são camadas separadas. A solução organiza os 104 itens em SQL para consulta por vigência, histórico, fila de revisão humana e simulação de pedido sem sobrescrever o preço original do PDF.
