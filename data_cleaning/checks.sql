-- Health checks. Each query counts bad rows, so every answer should be 0.

-- name: reviews without a rating from 1 to 5
SELECT COUNT(*) FROM reviews WHERE rating IS NULL OR rating NOT BETWEEN 1 AND 5;

-- name: reviews without text
SELECT COUNT(*) FROM reviews WHERE body IS NULL OR TRIM(body) = '';

-- name: dates that are not UTC timestamps or lie in the future
SELECT COUNT(*) FROM reviews
WHERE reviewed_at NOT GLOB '[12][0-9][0-9][0-9]-[01][0-9]-[0-3][0-9]T[0-2][0-9]:[0-5][0-9]:[0-5][0-9]Z'
   OR reviewed_at > STRFTIME('%Y-%m-%dT%H:%M:%SZ', 'now', '+1 day');

-- name: reviews stored more than once
SELECT COUNT(*) FROM (SELECT 1 FROM reviews GROUP BY business_id, external_id HAVING COUNT(*) > 1);

-- name: long texts repeated word for word within one business
SELECT COUNT(*) FROM (SELECT 1 FROM reviews WHERE LENGTH(body) >= 60 GROUP BY business_id, body HAVING COUNT(*) > 1);

-- name: leftover HTML, invisible or broken characters
SELECT COUNT(*) FROM reviews
WHERE body LIKE '%<br%' OR body LIKE '%<p>%' OR body LIKE '%&amp;%' OR body GLOB '*&#[0-9x]*' OR body LIKE '%&quot;%'
   OR INSTR(body, CHAR(8203)) OR INSTR(body, CHAR(65533)) OR INSTR(body, CHAR(10)) OR INSTR(body, 'â€');

-- name: email addresses left in the text
SELECT COUNT(*) FROM reviews WHERE body GLOB '*[A-Za-z0-9]@[A-Za-z]*' OR title GLOB '*[A-Za-z0-9]@[A-Za-z]*';

-- name: product reviews without a product
SELECT COUNT(*) FROM reviews WHERE review_type = 'product' AND product_id IS NULL;

-- name: reviews linked to another business's product
SELECT COUNT(*) FROM reviews r JOIN products p USING (product_id) WHERE p.business_id <> r.business_id;

-- name: rows pointing at something that does not exist
SELECT COUNT(*) FROM pragma_foreign_key_check;

-- name: businesses without a category
SELECT COUNT(*) FROM businesses WHERE category = 'unknown';
