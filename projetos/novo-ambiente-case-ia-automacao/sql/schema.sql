-- Novo Ambiente price table case: SQL layer
-- Goal: organize extracted PDF prices as queryable business data.

CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id INTEGER PRIMARY KEY,
    supplier_name TEXT NOT NULL,
    price_table_number TEXT,
    valid_from DATE,
    currency TEXT NOT NULL DEFAULT 'BRL',
    price_basis TEXT NOT NULL DEFAULT 'per_unit_without_ipi'
);

CREATE TABLE IF NOT EXISTS products (
    product_code TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    measurements_cm TEXT
);

CREATE TABLE IF NOT EXISTS price_items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_code TEXT NOT NULL REFERENCES products(product_code),
    variation TEXT NOT NULL,
    price_brl NUMERIC(12,2),
    original_price TEXT,
    status TEXT NOT NULL CHECK (status IN ('ok','review','promotion','on_request','unavailable')),
    note TEXT,
    source_page INTEGER,
    source_type TEXT,
    valid_from DATE NOT NULL DEFAULT '2027-01-04',
    UNIQUE(product_code, variation, valid_from)
);

CREATE TABLE IF NOT EXISTS general_conditions (
    condition_id INTEGER PRIMARY KEY,
    condition_key TEXT NOT NULL UNIQUE,
    condition_text TEXT NOT NULL,
    rule_type TEXT NOT NULL,
    numeric_value NUMERIC(12,4),
    applies_to TEXT NOT NULL,
    monitoring_action TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS human_review_queue (
    review_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_code TEXT NOT NULL,
    variation TEXT NOT NULL,
    reason TEXT NOT NULL,
    suggested_action TEXT NOT NULL,
    decision_status TEXT NOT NULL DEFAULT 'pending'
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
