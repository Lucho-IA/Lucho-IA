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
