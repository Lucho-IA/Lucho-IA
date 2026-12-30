# O caminho do código, passo a passo

Este documento mostra o código de verdade, na ordem em que ele roda. Cada bloco diz: **o que entra, o que a sintaxe significa e o que sai.**

## Passo 0 — O maestro chama todo mundo (`main`, linhas 384 a 434)
```python
pages = extract_pages(args.pdf)              # 1. lê o PDF
items = (parse_grade_table(pages, fonte)     # 2. interpreta tabelas de grades
         + parse_dotted(dotted_blocks)       #    interpreta linhas pontilhadas
         + parse_simple_lines(pages, fonte)) #    interpreta linhas do OCR
corrections = apply_corrections(pages, unique)  # 3. aplica correções do documento
flag_outliers(unique)                           #    sinaliza preço estranho
write_outputs(unique, args.out, {...})          # 4. gera planilha e dashboard
print(f"{len(unique)} itens extraídos · {review} para revisão humana")
```
Sintaxe: `def main(...)` cria uma função; cada linha chama outra função pelo nome. É o índice do programa inteiro.

## Passo 1 — Importei o PDF aqui (`extract_pages`, linhas 61 a 75)
```python
def extract_pages(pdf: Path) -> list[str]:
    try:
        import pdfplumber
        with pdfplumber.open(pdf) as doc:
            return [(page.extract_text() or "") for page in doc.pages]
    except ImportError:
        # plano B: comando pdftotext
```
Sintaxe: `import` traz uma biblioteca pronta; `with ... as doc` abre o arquivo e fecha sozinho no fim; a lista entre colchetes pega o texto de todas as páginas de uma vez. **Sai:** uma lista com o texto de cada página.

## Passo 2 — Interpretei produto, variação e preço (linhas 25 a 59 e 88 a 270)
```python
GRADES = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Couro"]   # linha 25
CODE_RE = re.compile(r"\b([A-Z]{3}-\d{2,3})\b")                  # linha 26: acha JAT-01
PRICE_RE = re.compile(r"(?:R\$\s*)?(\d{1,3}(?:\.\d{3})*,\d{2}|...)")  # linha 27: acha 12.950,00

def parse_brl(raw: str) -> float | None:                          # linha 51
    if not raw or raw in {"—", "-"} or "consulta" in raw.lower():
        return None                                               # sem preço, sem inventar
    return float(Decimal(raw.replace(".", "").replace(",", "."))) # "12.950,00" -> 12950.0
```
Sintaxe: `re.compile` cria um "desenho" de texto para procurar no PDF; `if` é a decisão "se acontecer isso, faça aquilo"; `return` devolve o resultado. **Sai:** cada item vira uma fichinha (`class Item`, linha 38) com código, produto, variação, preço, página e status.

## Passo 3 — Corrigi o preço ali (`apply_corrections`, linhas 272 a 294)
```python
for m in re.finditer(r"\(([A-Z]{3}-\d{2,3})\)[^:\n]*:\s*R\$\s*([\d.,]+)", full):
    code, new_raw = m.group(1), m.group(2)     # acha "(CAM-01), couro: R$ 7.940,00"
    for item in items:
        if item.codigo == code and "Couro" in item.variacao:
            old = item.preco_original
            item.preco_brl = parse_brl(new_raw)
            item.preco_original = f"{old} -> {new_raw} (correção)"
            item.status = "revisar"
```
Sintaxe: `for` repete para cada ocorrência; `f"..."` monta texto com variáveis dentro. **Decisão:** aplica a correção que o próprio PDF manda, mas guarda o antes/depois e manda para revisão humana.

## Passo 4 — Decidi o que é estranho (`flag_outliers`, linhas 296 a 315)
```python
median = prices[len(prices) // 2]              # preço do meio do mesmo produto
if item.preco_brl and item.preco_brl < 0.5 * median:
    item.status = "revisar"                    # Jatobá R$ 1.389,00: NÃO corrige, sinaliza
```
Sintaxe: `//` é divisão inteira; `<` compara. **Decisão:** preço abaixo da metade dos irmãos provavelmente é erro de digitação do fornecedor; quem confirma é a pessoa.

## Passo 5 — Dashboard e planilha (`write_outputs`, linhas 317 a 382)
```python
dump_csv(out_dir / "prices.csv", items_sorted)          # todos os itens
review = [i for i in items_sorted if i.status != "ok"]  # só exceções
dump_csv(out_dir / "human_review.csv", review)
(out_dir / "summary.json").write_text(json.dumps({
    "total_itens": len(items_sorted),                   # dashboard em números
    "fila_revisao": len(review),
    "por_status": {...}}))
from openpyxl import Workbook                           # planilha Excel formatada
```
Sintaxe: a lista com `if` dentro filtra só o que interessa; `len()` conta; `json.dumps` transforma números em arquivo de dashboard. **Sai:** `prices.xlsx` (abas Preços, Revisão humana e Leia-me), CSVs e `summary.json`.

## Resumo do caminho
`PDF → extract_pages → parse_* → apply_corrections → flag_outliers → write_outputs → planilha + dashboard`

## Caminho completo

PDF -> Python -> planilha -> SQL -> dashboard/Power BI. Em cada etapa, status e condições gerais acompanham o item para não perder origem, vigência nem exceção.
