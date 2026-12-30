# Tabelas, código e modelo usado
Esta parte fica separada para eu explicar o projeto na apresentação, sem misturar com a dashboard.
## Modelo usado
O modelo é simples: o PDF entra, o Python lê e interpreta, a regra valida, a exceção vai para revisão humana, o SQL organiza para consulta e a dashboard/Power BI mostram o resultado.
```text
PDF do fornecedor
  -> Python lê texto, coordenadas e página escaneada
  -> regras identificam produto, variação, preço e status
  -> 90 itens prontos e 14 em revisão humana
  -> SQL guarda com chaves, constraints, vigência e histórico
  -> dashboard e Power BI consultam a base organizada
```
## Tabelas do SQL
- `suppliers`: fornecedor, número da tabela e vigência.
- `products`: código do produto como chave primária, nome, medidas em cm e tolerância de 2 cm.
- `price_items`: cada produto + variação + preço, com chave estrangeira para produto e fornecedor, status controlado e unicidade por fornecedor/produto/variação/vigência.
- `general_conditions`: condições gerais como regras monitoradas.
- `human_review_queue`: exceções ligadas ao item de preço por chave estrangeira.
- `price_history`: histórico de alteração de preço.
## Constraints que preservam as chaves
- Chave primária em produto, fornecedor, condição e item.
- Chave estrangeira de preço para produto e fornecedor.
- Chave estrangeira da revisão humana para o item de preço.
- `UNIQUE` para não duplicar produto + variação na mesma vigência.
- `CHECK` para status válido, preço positivo, moeda BRL, medida em cm e tolerância de 2 cm.
- Preço em branco só é aceito quando o status explica: sob consulta ou indisponível.
## Código SQL completo
```sql
-- SQL case: price table extracted from supplier PDF
-- Rule: table price is never overwritten by IPI, freight, discount or COM.
-- Each general condition is stored as a monitored business rule.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id INTEGER PRIMARY KEY CHECK (supplier_id > 0),
    supplier_name TEXT NOT NULL CHECK (length(trim(supplier_name)) > 0),
    price_table_number TEXT NOT NULL,
    valid_from DATE NOT NULL,
    currency TEXT NOT NULL DEFAULT 'BRL' CHECK (currency = 'BRL'),
    price_basis TEXT NOT NULL DEFAULT 'per_unit_without_ipi'
        CHECK (price_basis = 'per_unit_without_ipi'),
    UNIQUE (supplier_name, price_table_number, valid_from)
);

CREATE TABLE IF NOT EXISTS products (
    product_code TEXT PRIMARY KEY CHECK (length(trim(product_code)) > 0),
    product_name TEXT NOT NULL CHECK (length(trim(product_name)) > 0),
    measurements_cm TEXT,
    measurement_unit TEXT NOT NULL DEFAULT 'cm' CHECK (measurement_unit = 'cm'),
    measurement_tolerance_cm NUMERIC(5,2) NOT NULL DEFAULT 2
        CHECK (measurement_tolerance_cm = 2)
);

CREATE TABLE IF NOT EXISTS price_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    supplier_id INTEGER NOT NULL DEFAULT 1
        REFERENCES suppliers(supplier_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    product_code TEXT NOT NULL
        REFERENCES products(product_code) ON UPDATE CASCADE ON DELETE RESTRICT,
    variation TEXT NOT NULL CHECK (length(trim(variation)) > 0),
    price_brl NUMERIC(12,2) CHECK (price_brl IS NULL OR price_brl > 0),
    original_price TEXT,
    status TEXT NOT NULL
        CHECK (status IN ('ok','review','promotion','on_request','unavailable')),
    note TEXT,
    source_page INTEGER CHECK (source_page IS NULL OR source_page > 0),
    source_type TEXT CHECK (source_type IS NULL OR source_type IN ('text','ocr','correction')),
    valid_from DATE NOT NULL DEFAULT '2027-01-04',
    CHECK (
        (status IN ('on_request','unavailable') AND price_brl IS NULL)
        OR (status IN ('ok','promotion') AND price_brl IS NOT NULL)
        OR status = 'review'
    ),
    UNIQUE (supplier_id, product_code, variation, valid_from)
);

CREATE INDEX IF NOT EXISTS idx_price_items_status
    ON price_items(status);

CREATE INDEX IF NOT EXISTS idx_price_items_product
    ON price_items(product_code, variation);

CREATE TABLE IF NOT EXISTS general_conditions (
    condition_id INTEGER PRIMARY KEY CHECK (condition_id > 0),
    condition_key TEXT NOT NULL UNIQUE CHECK (length(trim(condition_key)) > 0),
    condition_text TEXT NOT NULL CHECK (length(trim(condition_text)) > 0),
    rule_type TEXT NOT NULL
        CHECK (rule_type IN ('tax','freight','lead_time','payment','discount','pricing_rule','quality','validity')),
    numeric_value NUMERIC(12,4)
        CHECK (numeric_value IS NULL OR numeric_value >= 0),
    applies_to TEXT NOT NULL
        CHECK (applies_to IN ('invoice','order','variation','product','price_lookup')),
    monitoring_action TEXT NOT NULL CHECK (length(trim(monitoring_action)) > 0)
);

CREATE TABLE IF NOT EXISTS human_review_queue (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL UNIQUE
        REFERENCES price_items(item_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    reason TEXT NOT NULL CHECK (length(trim(reason)) > 0),
    suggested_action TEXT NOT NULL CHECK (length(trim(suggested_action)) > 0),
    decision_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (decision_status IN ('pending','approved','rejected','corrected')),
    decided_by TEXT,
    decided_at DATETIME,
    CHECK (
        (decision_status = 'pending' AND decided_at IS NULL)
        OR (decision_status <> 'pending' AND decided_at IS NOT NULL)
    )
);

CREATE TABLE IF NOT EXISTS price_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL
        REFERENCES price_items(item_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    old_price_brl NUMERIC(12,2) CHECK (old_price_brl IS NULL OR old_price_brl > 0),
    new_price_brl NUMERIC(12,2) CHECK (new_price_brl IS NULL OR new_price_brl > 0),
    changed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    change_reason TEXT NOT NULL CHECK (length(trim(change_reason)) > 0)
);

INSERT OR IGNORE INTO suppliers VALUES
(1, 'Oficina Modelo Móveis', '27', '2027-01-04', 'BRL', 'per_unit_without_ipi');

INSERT OR REPLACE INTO general_conditions VALUES
(1,'ipi_rate','Preços em R$, por unidade, sem IPI. IPI de 5% destacado na nota fiscal.','tax',0.05,'invoice','Add IPI only on invoice calculation, never overwrite table price.'),
(2,'freight_outside_rio','Preços para entrega na cidade do Rio de Janeiro. Outras cidades: frete cotado à parte.','freight',NULL,'order','Flag orders outside Rio for freight quote.'),
(3,'production_lead_time_days','Produção: 45 dias úteis após confirmação do pedido e pagamento do sinal.','lead_time',45,'order','Start lead time only after order confirmation and down payment.'),
(4,'down_payment_rate','Pagamento: 30% de sinal e restante na entrega.','payment',0.30,'order','Calculate down payment and balance separately.'),
(5,'cash_discount_rate','Desconto de 3% para pagamento à vista.','discount',0.03,'order','Apply cash discount as order condition, not as table price change.'),
(6,'customer_fabric_markup','Tecido do cliente COM: preço da Grade 1 + 8%. Cliente envia 10% a mais de tecido.','pricing_rule',0.08,'variation','Create COM price from Grade 1 and flag extra fabric requirement.'),
(7,'measurement_tolerance_cm','Medidas em centímetros, variação de até 2 cm.','quality',2,'product','Warn operations about measurement tolerance.'),
(8,'valid_table_on_order_date','Preços sujeitos a alteração sem aviso. Vale a tabela vigente na data do pedido.','validity',NULL,'price_lookup','Always query price by order date and valid_from.');

```
## Consultas organizadas
```sql
-- Organized queries for the SQL case
-- Use each query when you need to answer a specific business question.
-- Rule: never overwrite table price. IPI, freight, discount and COM are separate layers.

-- 1) Summary by status
SELECT status, COUNT(*) AS items
FROM price_items
GROUP BY status
ORDER BY items DESC;

-- 2) Human review queue: exceptions a person must decide
SELECT product_code, variation, price_brl, status, note
FROM price_items
WHERE status <> 'ok'
ORDER BY status, product_code, variation;

-- 3) Ready prices with IPI shown separately
SELECT
    product_code,
    variation,
    price_brl AS table_price_without_ipi,
    ROUND(price_brl * 1.05, 2) AS invoice_price_with_ipi
FROM price_items
WHERE status = 'ok'
ORDER BY product_code, variation;

-- 4) Customer fabric COM price: Grade 1 + 8%
SELECT
    product_code,
    variation,
    price_brl AS grade_1_price,
    ROUND(price_brl * 1.08, 2) AS customer_fabric_com_price
FROM price_items
WHERE variation LIKE '%Grade 1%'
  AND price_brl IS NOT NULL
ORDER BY product_code;

-- 5) Order simulation: down payment, balance and cash discount
SELECT
    product_code,
    variation,
    price_brl,
    ROUND(price_brl * 0.30, 2) AS down_payment_30_percent,
    ROUND(price_brl * 0.70, 2) AS balance_on_delivery,
    ROUND(price_brl * 0.97, 2) AS cash_price_with_3_percent_discount
FROM price_items
WHERE status = 'ok'
ORDER BY product_code, variation
LIMIT 20;

-- 6) Blank prices explained by status
SELECT status, COUNT(*) AS blank_price_items
FROM price_items
WHERE price_brl IS NULL
GROUP BY status;

-- 7) General conditions monitored as rules
SELECT condition_key, condition_text, rule_type, numeric_value, monitoring_action
FROM general_conditions
ORDER BY condition_id;

```
## Código que carrega a planilha para o SQL
```python
"""Load extracted price items into SQLite for the SQL case.

Input: output/prices.csv generated by src/extract_prices.py
Output: output/prices.db
"""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "output" / "prices.csv"
DB_PATH = ROOT / "output" / "prices.db"
SCHEMA_PATH = ROOT / "sql" / "schema.sql"


def main() -> None:
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    connection.execute("DELETE FROM price_history")
    connection.execute("DELETE FROM human_review_queue")
    connection.execute("DELETE FROM price_items")
    connection.execute("DELETE FROM products")

    with CSV_PATH.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    for row in rows:
        connection.execute(
            "INSERT OR IGNORE INTO products (product_code, product_name, measurements_cm) VALUES (?, ?, ?)",
            (row["code"], row["product"], row["measurements_cm"] or None),
        )
        price = float(row["price_brl"]) if row["price_brl"] else None
        connection.execute(
            """
            INSERT INTO price_items
            (product_code, variation, price_brl, original_price, status, note, source_page, source_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["code"],
                row["variation"],
                price,
                row["original_price"],
                row["status"],
                row["note"] or None,
                int(row["page"]) if row["page"] else None,
                row["source"],
            ),
        )
        if row["status"] != "ok":
            item_id = connection.execute(
                "SELECT item_id FROM price_items WHERE product_code = ? AND variation = ?",
                (row["code"], row["variation"]),
            ).fetchone()[0]
            connection.execute(
                """
                INSERT INTO human_review_queue
                (item_id, reason, suggested_action)
                VALUES (?, ?, ?)
                """,
                (
                    item_id,
                    row["note"] or row["status"],
                    "Human decision required before publishing price.",
                ),
            )

    connection.commit()
    total = connection.execute("SELECT COUNT(*) FROM price_items").fetchone()[0]
    review = connection.execute("SELECT COUNT(*) FROM human_review_queue").fetchone()[0]
    print(f"Loaded {total} price items; {review} in human review queue.")
    connection.close()


if __name__ == "__main__":
    main()

```
## Todas as linhas da base
São 104 itens. Cada linha é produto + variação + preço/status.
| Código | Produto | Variação | Medidas cm | Preço BRL | Status | Página | Fonte |
|---|---|---|---|---:|---|---:|---|
| ALE-65 | Banqueta Alecrim | Freijó |  | 1390.0 | promotion | 4 | text |
| ALE-65 | Banqueta Alecrim | Preto fosco |  | 1480.0 | ok | 4 | text |
| ALE-75 | Banqueta Alecrim | Freijó |  | 1720.0 | ok | 4 | text |
| ALE-75 | Banqueta Alecrim | Preto fosco |  | 1560.0 | ok | 4 | text |
| ARD-160 | Aparador Ardósia | Freijó |  | 5980.0 | ok | 4 | text |
| ARD-160 | Aparador Ardósia | Laca colorida |  |  | on_request | 4 | text |
| ARD-160 | Aparador Ardósia | Nogueira |  | 6420.0 | ok | 4 | text |
| ARO-01 | Chaise Aroeira | Única · Couro | 165×70×85 | 9880.0 | ok | 2 | text |
| ARO-01 | Chaise Aroeira | Única · Grade 1 | 165×70×85 | 6120.0 | ok | 2 | text |
| ARO-01 | Chaise Aroeira | Única · Grade 2 | 165×70×85 | 6540.0 | ok | 2 | text |
| ARO-01 | Chaise Aroeira | Única · Grade 3 | 165×70×85 | 7200.0 | ok | 2 | text |
| ARO-01 | Chaise Aroeira | Única · Grade 4 | 165×70×85 | 7690.0 | ok | 2 | text |
| BAS-180 | Mesa de jantar Basalto | Freijó |  | 6850.0 | ok | 4 | text |
| BAS-180 | Mesa de jantar Basalto | Laca off-white |  | 6240.0 | ok | 4 | text |
| BAS-180 | Mesa de jantar Basalto | Nogueira |  | 7320.0 | ok | 4 | text |
| BAS-220 | Mesa de jantar Basalto | Freijó |  | 8190.0 | ok | 4 | text |
| BAS-220 | Mesa de jantar Basalto | Laca off-white |  | 7450.0 | ok | 4 | text |
| BAS-220 | Mesa de jantar Basalto | Nogueira |  | 8760.0 | ok | 4 | text |
| CAL-01 | Mesa de centro Calcário | Freijó | 100×60×35 | 3780.0 | review | 5 | ocr |
| CAL-01 | Mesa de centro Calcário | Travertino | 100×60×35 | 4250.0 | review | 5 | ocr |
| CAM-01 | Poltrona Cambará | Única · Couro | 78×82×95 | 7940.0 | review | 2 | correction |
| CAM-01 | Poltrona Cambará | Única · Grade 1 | 78×82×95 | 4290.0 | ok | 2 | text |
| CAM-01 | Poltrona Cambará | Única · Grade 2 | 78×82×95 | 4580.0 | ok | 2 | text |
| CAM-01 | Poltrona Cambará | Única · Grade 3 | 78×82×95 | 5040.0 | ok | 2 | text |
| CAM-01 | Poltrona Cambará | Única · Grade 4 | 78×82×95 |  | unavailable | 2 | text |
| ING-01 | Poltrona Ingá | Com braços · Couro | 75×80×78 | 5950.0 | ok | 2 | text |
| ING-01 | Poltrona Ingá | Com braços · Grade 1 | 75×80×78 | 3690.0 | ok | 2 | text |
| ING-01 | Poltrona Ingá | Com braços · Grade 2 | 75×80×78 | 3940.0 | ok | 2 | text |
| ING-01 | Poltrona Ingá | Com braços · Grade 3 | 75×80×78 | 4340.0 | ok | 2 | text |
| ING-01 | Poltrona Ingá | Com braços · Grade 4 | 75×80×78 | 4630.0 | ok | 2 | text |
| ING-02 | Poltrona Ingá | Sem braços · Couro | 62×80×78 | 5080.0 | ok | 2 | text |
| ING-02 | Poltrona Ingá | Sem braços · Grade 1 | 62×80×78 | 3150.0 | ok | 2 | text |
| ING-02 | Poltrona Ingá | Sem braços · Grade 2 | 62×80×78 | 3360.0 | ok | 2 | text |
| ING-02 | Poltrona Ingá | Sem braços · Grade 3 | 62×80×78 | 3700.0 | ok | 2 | text |
| ING-02 | Poltrona Ingá | Sem braços · Grade 4 | 62×80×78 | 3950.0 | ok | 2 | text |
| IPE-01 | Sofá Ipê | Módulo de canto · Couro | 100×100×75 |  | on_request | 2 | text |
| IPE-01 | Sofá Ipê | Módulo de canto · Grade 1 | 100×100×75 | 5980.0 | ok | 2 | text |
| IPE-01 | Sofá Ipê | Módulo de canto · Grade 2 | 100×100×75 | 6390.0 | ok | 2 | text |
| IPE-01 | Sofá Ipê | Módulo de canto · Grade 3 | 100×100×75 | 7040.0 | ok | 2 | text |
| IPE-01 | Sofá Ipê | Módulo de canto · Grade 4 | 100×100×75 | 7510.0 | ok | 2 | text |
| IPE-02 | Sofá Ipê | Módulo central · Couro | 90×100×75 | 7860.0 | ok | 2 | text |
| IPE-02 | Sofá Ipê | Módulo central · Grade 1 | 90×100×75 | 4870.0 | ok | 2 | text |
| IPE-02 | Sofá Ipê | Módulo central · Grade 2 | 90×100×75 | 5200.0 | ok | 2 | text |
| IPE-02 | Sofá Ipê | Módulo central · Grade 3 | 90×100×75 | 5730.0 | ok | 2 | text |
| IPE-02 | Sofá Ipê | Módulo central · Grade 4 | 90×100×75 | 6110.0 | ok | 2 | text |
| IPE-03 | Sofá Ipê | Módulo chaise · Couro | 90×160×75 | 10720.0 | ok | 3 | text |
| IPE-03 | Sofá Ipê | Módulo chaise · Grade 1 | 90×160×75 | 6640.0 | ok | 3 | text |
| IPE-03 | Sofá Ipê | Módulo chaise · Grade 2 | 90×160×75 | 7090.0 | ok | 3 | text |
| IPE-03 | Sofá Ipê | Módulo chaise · Grade 3 | 90×160×75 | 7810.0 | ok | 3 | text |
| IPE-03 | Sofá Ipê | Módulo chaise · Grade 4 | 90×160×75 | 8340.0 | ok | 3 | text |
| IPE-04 | Sofá Ipê | Pufe do módulo · Couro | 90×90×42 | 3840.0 | ok | 3 | text |
| IPE-04 | Sofá Ipê | Pufe do módulo · Grade 1 | 90×90×42 | 2380.0 | ok | 3 | text |
| IPE-04 | Sofá Ipê | Pufe do módulo · Grade 2 | 90×90×42 | 2540.0 | ok | 3 | text |
| IPE-04 | Sofá Ipê | Pufe do módulo · Grade 3 | 90×90×42 | 2800.0 | ok | 3 | text |
| IPE-04 | Sofá Ipê | Pufe do módulo · Grade 4 | 90×90×42 | 2990.0 | ok | 3 | text |
| JAT-01 | Sofá Jatobá | 2 lugares · Couro | 180×95×80 | 15900.0 | ok | 2 | text |
| JAT-01 | Sofá Jatobá | 2 lugares · Grade 1 | 180×95×80 | 9870.0 | ok | 2 | text |
| JAT-01 | Sofá Jatobá | 2 lugares · Grade 2 | 180×95×80 | 10540.0 | ok | 2 | text |
| JAT-01 | Sofá Jatobá | 2 lugares · Grade 3 | 180×95×80 | 11620.0 | ok | 2 | text |
| JAT-01 | Sofá Jatobá | 2 lugares · Grade 4 | 180×95×80 | 12380.0 | ok | 2 | text |
| JAT-02 | Sofá Jatobá | 3 lugares · Couro | 220×95×80 | 20850.0 | ok | 2 | text |
| JAT-02 | Sofá Jatobá | 3 lugares · Grade 1 | 220×95×80 | 12950.0 | ok | 2 | text |
| JAT-02 | Sofá Jatobá | 3 lugares · Grade 2 | 220×95×80 | 1389.0 | review | 2 | text |
| JAT-02 | Sofá Jatobá | 3 lugares · Grade 3 | 220×95×80 | 15210.0 | ok | 2 | text |
| JAT-02 | Sofá Jatobá | 3 lugares · Grade 4 | 220×95×80 | 16240.0 | ok | 2 | text |
| JAT-03 | Sofá Jatobá | 3 lugares com chaise · Couro | 280×160×80 | 28140.0 | ok | 2 | text |
| JAT-03 | Sofá Jatobá | 3 lugares com chaise · Grade 1 | 280×160×80 | 17480.0 | ok | 2 | text |
| JAT-03 | Sofá Jatobá | 3 lugares com chaise · Grade 2 | 280×160×80 | 18750.0 | ok | 2 | text |
| JAT-03 | Sofá Jatobá | 3 lugares com chaise · Grade 3 | 280×160×80 | 20530.0 | ok | 2 | text |
| JAT-03 | Sofá Jatobá | 3 lugares com chaise · Grade 4 | 280×160×80 | 21920.0 | ok | 2 | text |
| JUC-01 | Poltrona Juçara | Única · Couro | 80×85×90 | 7350.0 | review | 5 | ocr |
| JUC-01 | Poltrona Juçara | Única · Grade 1 | 80×85×90 | 5290.0 | review | 5 | ocr |
| JUC-01 | Poltrona Juçara | Única · Grade 2 | 80×85×90 | 5640.0 | review | 5 | ocr |
| JUC-01 | Poltrona Juçara | Única · Grade 3 | 80×85×90 | 6180.0 | review | 5 | ocr |
| JUC-01 | Poltrona Juçara | Única · Grade 4 | 80×85×90 |  | unavailable | 5 | ocr |
| PER-01 | Sofá Peroba | 2 lugares · Couro | 170×90×82 | 13960.0 | ok | 3 | text |
| PER-01 | Sofá Peroba | 2 lugares · Grade 1 | 170×90×82 | 8640.0 | ok | 3 | text |
| PER-01 | Sofá Peroba | 2 lugares · Grade 2 | 170×90×82 | 9230.0 | ok | 3 | text |
| PER-01 | Sofá Peroba | 2 lugares · Grade 3 | 170×90×82 | 10170.0 | ok | 3 | text |
| PER-01 | Sofá Peroba | 2 lugares · Grade 4 | 170×90×82 | 10860.0 | ok | 3 | text |
| PER-02 | Sofá Peroba | 3 lugares · Couro | 210×90×82 | 17730.0 | ok | 3 | text |
| PER-02 | Sofá Peroba | 3 lugares · Grade 1 | 210×90×82 | 10980.0 | ok | 3 | text |
| PER-02 | Sofá Peroba | 3 lugares · Grade 2 | 210×90×82 | 11730.0 | ok | 3 | text |
| PER-02 | Sofá Peroba | 3 lugares · Grade 3 | 210×90×82 | 12920.0 | ok | 3 | text |
| PER-02 | Sofá Peroba | 3 lugares · Grade 4 | 210×90×82 | 13800.0 | ok | 3 | text |
| QUA-45 | Mesa lateral Quartzo | Mármore Marquina |  | 2690.0 | ok | 4 | text |
| QUA-45 | Mesa lateral Quartzo | Mármore branco |  | 2480.0 | ok | 4 | text |
| QUA-45 | Mesa lateral Quartzo | Travertino |  | 2350.0 | review | 4 | text |
| SAL-01 | Cadeira Sálvia | Freijó, couro |  | 2380.0 | ok | 4 | text |
| SAL-01 | Cadeira Sálvia | Freijó, tecido Grade 1 |  | 1890.0 | ok | 4 | text |
| SAL-01 | Cadeira Sálvia | Freijó, tecido Grade 2 |  | 2040.0 | ok | 4 | text |
| SAL-01 | Cadeira Sálvia | Nogueira, couro |  | 2480.0 | ok | 4 | text |
| SAL-01 | Cadeira Sálvia | Nogueira, tecido Grade 1 |  | 1990.0 | ok | 4 | text |
| SAL-01 | Cadeira Sálvia | Nogueira, tecido Grade 2 |  | 2140.0 | ok | 4 | text |
| SEI-01 | Pufe Seixo | Redondo Ø 50 · Couro | 50×50×42 | 2010.0 | ok | 3 | text |
| SEI-01 | Pufe Seixo | Redondo Ø 50 · Grade 1 | 50×50×42 | 1240.0 | ok | 3 | text |
| SEI-01 | Pufe Seixo | Redondo Ø 50 · Grade 2 | 50×50×42 | 1320.0 | ok | 3 | text |
| SEI-01 | Pufe Seixo | Redondo Ø 50 · Grade 3 | 50×50×42 | 1460.0 | ok | 3 | text |
| SEI-01 | Pufe Seixo | Redondo Ø 50 · Grade 4 | 50×50×42 | 1560.0 | ok | 3 | text |
| SEI-02 | Pufe Seixo | Redondo Ø 70 · Couro | 70×70×42 | 2730.0 | ok | 3 | text |
| SEI-02 | Pufe Seixo | Redondo Ø 70 · Grade 1 | 70×70×42 | 1690.0 | ok | 3 | text |
| SEI-02 | Pufe Seixo | Redondo Ø 70 · Grade 2 | 70×70×42 | 1800.0 | ok | 3 | text |
| SEI-02 | Pufe Seixo | Redondo Ø 70 · Grade 3 | 70×70×42 | 1990.0 | ok | 3 | text |
| SEI-02 | Pufe Seixo | Redondo Ø 70 · Grade 4 | 70×70×42 | 2120.0 | ok | 3 | text |

## Como eu explico na apresentação
Eu não automatizei só a leitura. Eu organizei a regra do negócio: preço de tabela separado de IPI, frete, desconto e tecido COM; exceção separada para decisão humana; SQL com chaves e constraints para não duplicar nem perder a origem do dado.


## Cardinalidades e modelo conceitual

- suppliers 1:N price_items
- products 1:N price_items
- price_items 1:N human_review_queue
- price_items 1:N price_history
- general_conditions aplica regra sem sobrescrever preço

Processo: PDF → Python → CSV geral → SQL com constraints → consulta por vigência/status → dashboard/Power BI → decisão humana.
