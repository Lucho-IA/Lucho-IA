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
