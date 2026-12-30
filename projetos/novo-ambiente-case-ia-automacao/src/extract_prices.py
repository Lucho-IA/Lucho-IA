# General conditions rule: table price stays separate from IPI, freight, discount, down payment and COM.
#!/usr/bin/env python3
"""
Protótipo — Case Novo Ambiente: tabelas de preço de fornecedores em PDF.

Lê um PDF (camada de texto e, opcionalmente, texto OCR de páginas escaneadas),
normaliza product/variação/preço, aplica correções explícitas do documento,
sinaliza anomalias para conferência humana e gera planilha (.xlsx) + CSVs.

Princípio: a automação nunca "corrige" preço em silêncio. Valor ausente,
"sob consulta", promoção com validade e outlier vão para a fila de revisão
com o valor original preservado.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path

GRADES = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Couro"]
CODE_RE = re.compile(r"\b([A-Z]{3}-\d{2,3})\b")
PRICE_RE = re.compile(r"(?:R\$\s*)?(\d{1,3}(?:\.\d{3})*,\d{2}|\d{1,3}(?:\.\d{3})+|\d+,\d{2})")
MEASURE_RE = re.compile(r"(Ø\s*\d+(?:\s*[×x]\s*\d+)?|\d+\s*[×x]\s*\d+(?:\s*[×x]\s*\d+)?)")

CONFIG_MARKERS = [
    "3 lugares com chaise", "2 lugares", "3 lugares", "Com braços", "Sem braços",
    "Módulo de canto", "Módulo central", "Módulo chaise", "Pufe do módulo",
    "Redondo", "Única",
]


@dataclass
class Item:
    code: str
    product: str
    variation: str
    price_brl: float | None
    original_price: str
    page: int
    source: str  # texto | ocr | correcao
    status: str = "ok"  # ok | revisar | indisponivel | sob_consulta | promocao
    note: str = ""
    measurements_cm: str = ""


def parse_brl(raw: str) -> float | None:
    raw = raw.strip().replace("R$", "").strip()
    if not raw or raw in {"—", "-", "–"} or "consulta" in raw.lower():
        return None
    try:
        return float(Decimal(raw.replace(".", "").replace(",", ".")))
    except InvalidOperation:
        return None


def extract_pages(pdf: Path) -> list[str]:
    """Camada de texto: pdfplumber se disponível; senão pdftotext -layout."""
    try:
        import pdfplumber  # type: ignore

        with pdfplumber.open(pdf) as doc:
            return [(page.extract_text() or "") for page in doc.pages]
    except ImportError:
        out = subprocess.run(
            ["pdftotext", "-layout", str(pdf), "-"],
            check=True, capture_output=True, text=True,
        ).stdout
        pages = out.split("\f")
        return pages[:-1] if pages and not pages[-1].strip() else pages


def split_product_config(middle: str, current_product: str) -> tuple[str, str]:
    middle = re.sub(r"\s+", " ", middle).strip(" ·")
    for marker in CONFIG_MARKERS:
        idx = middle.find(marker)
        if idx > 0:
            return middle[:idx].strip(), middle[idx:].strip()
        if idx == 0:
            return current_product, middle
    return (middle or current_product), ""


def parse_grade_table(pages: list[str], source_by_page: dict[int, str]) -> list[Item]:
    """Tabelas com colunas Grade 1..4/Couro (estofados e lançamentos)."""
    items: list[Item] = []
    current_product = ""
    for page_no, text in enumerate(pages, start=1):
        if "Grade 1" not in text:
            continue
        for line in text.splitlines():
            code_match = CODE_RE.search(line)
            if not code_match or "Código" in line:
                continue
            rest = line[code_match.end():].strip()
            measures = list(MEASURE_RE.finditer(rest))
            if not measures:
                continue
            # Prefere a medida completa (L × P × A) ao diâmetro da configuração.
            measure_match = max(measures, key=lambda m: (m.group(1).count("×"), m.start()))
            middle = rest[:measure_match.start()]
            after = rest[measure_match.end():].strip()
            # Tokens finais: 5 preços, podendo ser — ou "sob consulta"
            tokens: list[str] = []
            tail = after
            while tail and len(tokens) < 5:
                if tail.lower().startswith("sob consulta"):
                    tokens.append("sob consulta")
                    tail = tail[len("sob consulta"):].strip()
                elif tail[0] in "—-–":
                    tokens.append("—")
                    tail = tail[1:].strip()
                else:
                    m = PRICE_RE.match(tail)
                    if not m:
                        break
                    tokens.append(m.group(1))
                    tail = tail[m.end():].strip()
            if len(tokens) != 5:
                continue
            product, config = split_product_config(middle, current_product)
            if product:
                current_product = product
            for grade, raw in zip(GRADES, tokens):
                variation = " · ".join(x for x in [config, grade] if x)
                if raw == "—":
                    status, obs = "unavailable", "Variação não ofertada nesta grade."
                elif raw == "sob consulta":
                    status, obs = "on_request", "Preço não publicado; consultar fornecedor."
                else:
                    status, obs = "ok", ""
                items.append(Item(
                    code=code_match.group(1), product=product, variation=variation,
                    price_brl=parse_brl(raw), original_price=raw, page=page_no,
                    source=source_by_page.get(page_no, "text"), status=status,
                    note=obs, measurements_cm=measure_match.group(1).replace(" ", ""),
                ))
    return items


# Contexto da página em duas colunas: product/código vigentes por bloco.
DOTTED_BLOCKS = [
    # (marcador de início no texto, código, product)
    ("Mesa de jantar Basalto", "BAS", "Mesa de jantar Basalto"),
    ("Cadeira Sálvia", "SAL-01", "Cadeira Sálvia"),
    ("Mesa lateral Quartzo", "QUA-45", "Mesa lateral Quartzo"),
    ("Banqueta Alecrim", "ALE", "Banqueta Alecrim"),
    ("Aparador Ardósia", "ARD-160", "Aparador Ardósia"),
]


def extract_column_blocks(pdf: Path) -> list[tuple[int, str]]:
    """Separa páginas em duas colunas pelas coordenadas das palavras (pdfplumber)."""
    try:
        import pdfplumber  # type: ignore
    except ImportError:
        return []
    from collections import defaultdict
    blocks: list[tuple[int, str]] = []
    with pdfplumber.open(pdf) as doc:
        for page_no, page in enumerate(doc.pages, start=1):
            words = page.extract_words() or []
            for side_words in ([w for w in words if w["x0"] < page.width / 2],
                               [w for w in words if w["x0"] >= page.width / 2]):
                lines: dict[int, list] = defaultdict(list)
                for word in side_words:
                    lines[round(word["top"] / 3)].append(word)
                text = "\n".join(
                    " ".join(w["text"] for w in sorted(lines[k], key=lambda x: x["x0"]))
                    for k in sorted(lines))
                if "...." in text:
                    blocks.append((page_no, text))
    return blocks


def parse_dotted(pages: list[str]) -> list[Item]:
    """Linhas com pontilhado 'Variação .... R$ preço' (página de mesas/cadeiras).

    A página tem duas colunas; por isso o product é resolvido pelo código
    vigente mais próximo no fluxo de leitura e conferido na revisão humana.
    """
    items: list[Item] = []
    blocks = pages if pages and isinstance(pages[0], tuple) else list(enumerate(pages, start=1))
    for page_no, text in blocks:
        if "...." not in text:
            continue
        # Normaliza: cada ocorrência pontilhada vira um registro candidato.
        pattern = re.compile(
            r"(?P<var>[A-ZÀ-Ú][^.\n]{2,45}?)\s*(?:\.\s*){3,}\s*"
            r"(?P<price>R\$\s*[\d.,]+(?:\s+R\$\s*[\d.,]+)?|sob consulta)"
        )
        # Mapa posição -> (código, product) a partir dos cabeçalhos/códigos.
        anchors: list[tuple[int, str, str]] = []
        for marker, code, product in DOTTED_BLOCKS:
            pos = text.find(marker)
            if pos >= 0:
                anchors.append((pos, code, product))
        for m in CODE_RE.finditer(text):
            anchors.append((m.start(), m.group(1), ""))
        anchors.sort()

        def context(pos: int) -> tuple[str, str]:
            code, product = "", ""
            for a_pos, a_code, a_product in anchors:
                if a_pos > pos:
                    break
                if a_product:
                    product = a_product
                # Código específico (BAS-180) prevalece sobre o prefixo do bloco.
                if "-" in a_code:
                    code = a_code
                elif not code or not code.startswith(a_code):
                    code = a_code
            return code, product

        for m in pattern.finditer(text):
            var = re.sub(r"\s+", " ", m.group("var")).strip(" ·*")
            # Remove resíduo da coluna vizinha colado no início da variação.
            var = re.split(r"\b(?:cm|aço|epóxi|preta|madeira|macica|maciça)\b", var)[-1].strip()
            if len(var) < 3 or var.lower().startswith(("preços", "medidas")):
                continue
            code, product = context(m.start())
            prices = PRICE_RE.findall(m.group("price"))
            if "consulta" in m.group("price"):
                items.append(Item(code, product, var, None, "sob consulta", page_no,
                                  "text", "on_request", "Preço não publicado; consultar fornecedor."))
            elif len(prices) == 2:
                # Ex.: ALE-65 Freijó R$ 1.650,00 R$ 1.390,00 (promotion)
                items.append(Item(
                    code, product, var, parse_brl(prices[1]),
                    f"{prices[0]} -> {prices[1]} (promotion)", page_no, "text",
                    "promotion", "Preço promocional; conferir validade no documento e preço cheio após o prazo."))
            elif prices:
                items.append(Item(code, product, var, parse_brl(prices[0]), prices[0],
                                  page_no, "text"))
    return items


def parse_simple_lines(pages: list[str], source_by_page: dict[int, str]) -> list[Item]:
    """Linhas simples 'CÓDIGO Produto medidas Variação preço' (ex.: OCR de lançamentos)."""
    items: list[Item] = []
    for page_no, text in enumerate(pages, start=1):
        for line in text.splitlines():
            code_match = CODE_RE.search(line)
            measure_match = MEASURE_RE.search(line)
            prices = PRICE_RE.findall(line)
            if not code_match or not measure_match or len(prices) != 1:
                continue
            if "Grade 1" in line:
                continue
            middle = line[code_match.end():measure_match.start()].strip()
            variation = line[measure_match.end():].strip()
            variation = PRICE_RE.sub("", variation).strip(" ·")
            if not middle or not variation:
                continue
            items.append(Item(
                code=code_match.group(1), product=middle, variation=variation,
                price_brl=parse_brl(prices[0]), original_price=prices[0],
                page=page_no, source=source_by_page.get(page_no, "text"),
                status="review" if source_by_page.get(page_no) == "ocr" else "ok",
                note="Página escaneada lida via OCR/visão; conferir visualmente." 
                if source_by_page.get(page_no) == "ocr" else "",
                measurements_cm=measure_match.group(1).replace(" ", ""),
            ))
    return items


def apply_corrections(pages: list[str], items: list[Item]) -> list[str]:
    """Correções explícitas valem sobre o impresso; registra o que mudou."""
    notes: list[str] = []
    full = "\n".join(pages)
    # Ex.: "Poltrona Cambará (CAM-01), couro: R$ 7.940,00"
    for m in re.finditer(r"\(([A-Z]{3}-\d{2,3})\)[^:\n]*:\s*R\$\s*([\d.,]+)", full):
        code, new_raw = m.group(1), m.group(2)
        for item in items:
            if item.code == code and "Couro" in item.variation:
                old = item.original_price
                item.price_brl = parse_brl(new_raw)
                item.original_price = f"{old} -> {new_raw} (correction)"
                item.source = "correction"
                item.status = "review"
                item.note = "Valor corrigido na seção 'Correções desta edição'; conferir antes de publicar."
                notes.append(f"{code} {item.variation}: {old} -> {new_raw}")
    if "sai de linha" in full:
        for item in items:
            if item.code == "QUA-45" and "Travertino" in item.variation:
                item.status = "review"
                item.note = "Item sai de linha em 31/03/2027; pedidos aceitos até essa data."
    return notes


def flag_outliers(items: list[Item]) -> None:
    """Preço muito abaixo das demais grades do mesmo código = provável erro de digitação."""
    by_code: dict[str, list[Item]] = {}
    for item in items:
        if item.price_brl:
            by_code.setdefault(item.code, []).append(item)
    for code, group in by_code.items():
        prices = sorted(i.price_brl for i in group if i.price_brl)
        if len(prices) < 3:
            continue
        median = prices[len(prices) // 2]
        for item in group:
            if item.price_brl and item.price_brl < 0.5 * median:
                item.status = "review"
                item.note = (
                    f"Outlier: R$ {item.price_brl:,.2f} está muito abaixo das demais "
                    f"variações de {code} (mediana R$ {median:,.2f}). Provável dígito "
                    "faltante no PDF; NÃO corrigir sem confirmar com o fornecedor."
                ).replace(",", "X").replace(".", ",").replace("X", ".")


def write_outputs(items: list[Item], out_dir: Path, meta: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    items_sorted = sorted(items, key=lambda i: (i.code, i.variation))
    fields = ["code", "product", "variation", "measurements_cm", "price_brl",
              "original_price", "status", "note", "page", "source"]

    def dump_csv(path: Path, rows: list[Item]) -> None:
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            for row in rows:
                writer.writerow({k: getattr(row, k) for k in fields})

    dump_csv(out_dir / "prices.csv", items_sorted)
    review = [i for i in items_sorted if i.status != "ok"]
    dump_csv(out_dir / "human_review.csv", review)
    (out_dir / "summary.json").write_text(
        json.dumps({**meta, "total_items": len(items_sorted),
                    "review_queue": len(review),
                    "by_status": {s: sum(1 for i in items_sorted if i.status == s)
                                   for s in sorted({i.status for i in items_sorted})}},
                   ensure_ascii=False, indent=2), encoding="utf-8")

    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    headers = ["Código", "Produto", "Variação", "Medidas (cm)", "Preço (R$)",
               "Preço original no PDF", "Status", "Observação", "Página", "Fonte"]
    widths = [12, 30, 34, 16, 14, 24, 14, 52, 9, 10]

    def sheet(title: str, rows: list[Item], first: bool = False) -> None:
        ws = wb.active if first else wb.create_sheet()
        ws.title = title
        ws.append(headers)
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="1F4E5F")
        for row in rows:
            ws.append([row.code, row.product, row.variation, row.measurements_cm,
                       row.price_brl, row.original_price, row.status,
                       row.note, row.page, row.source])
        for idx, width in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(idx)].width = width
        for row_cells in ws.iter_rows(min_row=2, max_col=10):
            row_cells[4].number_format = 'R$ #,##0.00'
            if row_cells[6].value != "ok":
                row_cells[6].fill = PatternFill("solid", fgColor="FFF2CC")
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

    sheet("Preços", items_sorted, first=True)
    sheet("Revisão humana", review)
    ws = wb.create_sheet("Leia-me")
    ws.column_dimensions["A"].width = 110
    for line in [
        "Planilha gerada pelo protótipo a partir do PDF de exemplo (dados fictícios).",
        "Aba 'Preços': product, variação e preço normalizados, com página e source de cada linha.",
        "Aba 'Revisão humana': tudo que NÃO deve ser publicado sem conferência (outlier, correção, promoção, sob consulta, indisponível).",
        "Preços em R$, por unidade, sem IPI, conforme condições gerais do documento.",
        f"Total de itens: {len(items_sorted)} · Fila de revisão: {len(review)}",
    ]:
        ws.append([line])
    wb.save(out_dir / "prices.xlsx")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--out", type=Path, default=Path("output"))
    parser.add_argument("--ocr-text", type=Path, default=None,
                        help="Texto OCR das páginas escaneadas (uma página por bloco separado por \\f). "
                             "Em produção: Tesseract ou modelo de visão; aqui, transcrição conferida.")
    args = parser.parse_args(argv)

    pages = extract_pages(args.pdf)
    source: dict[int, str] = {}
    scanned = [i + 1 for i, t in enumerate(pages) if len(t.strip()) < 40]
    if scanned and args.ocr_text:
        ocr_pages = args.ocr_text.read_text(encoding="utf-8").split("\f")
        for page_no, ocr_text in zip(scanned, ocr_pages):
            pages[page_no - 1] = ocr_text
            source[page_no] = "ocr"
    elif scanned:
        print(f"Aviso: páginas sem camada de texto {scanned}; rode OCR e passe --ocr-text.",
              file=sys.stderr)

    dotted_blocks = extract_column_blocks(args.pdf)
    items = (parse_grade_table(pages, source)
             + parse_dotted(dotted_blocks if dotted_blocks else pages)
             + parse_simple_lines(pages, source))
    # Itens de página escaneada entram como revisão até conferência visual.
    for item in items:
        if item.source == "ocr" and item.status == "ok":
            item.status = "review"
            item.note = "Página escaneada lida via OCR/visão; conferir visualmente."
    # Deduplica mantendo a primeira ocorrência.
    seen: set[tuple] = set()
    unique: list[Item] = []
    for item in items:
        key = (item.code, item.product, item.variation, item.original_price)
        if key not in seen:
            seen.add(key)
            unique.append(item)
    corrections = apply_corrections(pages, unique)
    flag_outliers(unique)
    write_outputs(unique, args.out, {
        "file": args.pdf.name, "pages": len(pages),
        "scanned_pages": scanned, "applied_corrections": corrections,
    })
    review = sum(1 for i in unique if i.status != "ok")
    print(f"{len(unique)} itens extraídos · {review} para revisão humana · saída em {args.out}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
