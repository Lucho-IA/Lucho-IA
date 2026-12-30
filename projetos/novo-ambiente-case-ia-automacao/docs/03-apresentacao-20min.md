# Apresentação do case — roteiro de 20 minutos

1. **Problema (2 min)** — tabela mensal em PDF, cada fornecedor num formato, digitação e conferência manual; erro vira orçamento errado.
2. **Discovery (4 min)** — quem eu entrevistaria, shadowing de tabelas reais e métricas AS-IS: volume, tempo, erro, exceção e custo.
3. **Desenho (4 min)** — fluxo ingestão → leitura → IA estrutura → regra valida → humano decide exceção → publicação versionada.
4. **Protótipo ao vivo (6 min)** — rodar o script no PDF de exemplo: 104 itens, planilha gerada, aba de revisão com as armadilhas (correção CAM-01, outlier JAT-02, promoção ALE-65, sob consulta, página escaneada).
5. **Ganho e piloto (3 min)** — medir antes/depois em 1 fornecedor por 1 ciclo: tempo, % automático, erro que escapou e custo por tabela.
6. **Próximos passos (1 min)** — integrar e-mail/Drive via n8n, publicar no ERP/CRM por API e treinar a equipe.

Frase de fechamento: "A IA lê e organiza; a regra valida; a pessoa decide a exceção. É assim que a gente ganha velocidade sem publicar preço errado em escala."

## Condições gerais na apresentação

Citar em uma frase: preço de tabela é separado de IPI, frete, sinal, desconto e tecido COM. A automação monitora essas regras sem sobrescrever o preço original.
