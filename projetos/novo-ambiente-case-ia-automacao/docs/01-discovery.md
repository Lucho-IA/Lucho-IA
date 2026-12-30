# 1. Discovery — como eu faria

## Objetivo
Antes de automatizar, provar onde está o trabalho manual, quanto custa e onde o erro nasce. A automação só entra depois de medir o processo atual (AS-IS) e desenhar o futuro (TO-BE) com dono, métrica e critério de aceite.

## Quem entrevistar (e o que perguntar)
| Pessoa/área | O que eu quero descobrir |
|---|---|
| Quem hoje confere e digita (operação) | Passo a passo real, tempo por tabela, onde trava, retrabalho, planilhas paralelas, "jeitinhos" que viraram regra |
| Compras | Quantos fornecedores, frequência, formatos (PDF texto, escaneado, foto, Excel), vigência, negociação e quem aprova preço novo |
| Comercial/lojas (RJ e SP) | Como o preço chega à venda, prazo aceitável de atualização, impacto de preço errado no orçamento e na margem |
| Financeiro | IPI, frete, desconto à vista, sinal, condições que mudam o preço final e conferência com nota/pedido |
| Estoque/expedição/montagem | Como código/variação/medida são usados na operação; erro de variação vira erro de entrega |
| TI/sistemas | ERP/CRM/WMS atuais, API disponível, onde a tabela oficial deve morar, acessos, LGPD e backup |
| Gestor patrocinador | Meta de ganho, prazo, risco aceitável e o que significa "pronto" |

Método: entrevista curta + acompanhar 2 ou 3 tabelas reais de ponta a ponta (shadowing), sem interromper. Eu registro fluxo, tempos e exceções no ato — exceção é onde a automação quebra.

## O que medir (antes de automatizar)
- **Volume:** tabelas/mês, fornecedores, páginas e itens por tabela, % escaneado/foto.
- **Tempo:** minutos por tabela e por item; tempo de espera até o preço estar disponível para venda.
- **Erro:** % de itens corrigidos depois, preço divergente em orçamento/pedido, retrabalho e custo do erro (desconto, troca, cancelamento).
- **Exceções:** correção impressa, promoção com validade, "sob consulta", item fora de linha, grade indisponível, outlier/erro de digitação do fornecedor.
- **Qualidade da entrada:** PDF com texto, escaneado, foto torta, tabela em duas colunas, produto herdado na linha seguinte.
- **Custo:** horas/mês da digitação e conferência; custo por tabela processada.

## Hipóteses para validar
1. O gargalo não é digitar: é conferir exceção e decidir qual preço vale.
2. 80% dos itens seguem padrão e podem ser automáticos; 20% concentram o risco e precisam de humano.
3. Sem fila de revisão com motivo, a IA só troca erro de digitação por erro silencioso em escala.

## Critério de sucesso do piloto
Processar 1 fornecedor real por 1 ciclo mensal medindo: tempo antes/depois, % automático sem toque, % enviado à revisão, erro que escapou e ganho em horas. Só escala se erro que escapa for menor que o processo manual.

## Revisão: condições gerais

Financeiro e operações devem validar as condições gerais como regras do pedido: IPI de 5% na nota, frete fora do Rio à parte, produção de 45 dias úteis após confirmação e sinal, pagamento com 30% de sinal, desconto de 3% à vista, tecido do cliente COM com Grade 1 + 8%, medidas em cm com variação de até 2 cm e tabela vigente na data do pedido.
