-- Reviews database. Runs on SQLite; for PostgreSQL see README.md.
-- Times are UTC text like 2026-12-21T19:55:04Z, so they sort correctly.
-- There is no table of reviewers on purpose: names are personal data that
-- sentiment training does not need.

CREATE TABLE IF NOT EXISTS sources (
    source_id  INTEGER PRIMARY KEY,
    name       TEXT NOT NULL UNIQUE               -- okendo, feefo, reviews_io
);

CREATE TABLE IF NOT EXISTS businesses (
    business_id  INTEGER PRIMARY KEY,
    source_id    INTEGER NOT NULL REFERENCES sources(source_id),
    name         TEXT NOT NULL,
    category     TEXT NOT NULL,                   -- clothing, travel, energy...
    UNIQUE (source_id, name)
);

CREATE TABLE IF NOT EXISTS products (
    product_id   INTEGER PRIMARY KEY,
    business_id  INTEGER NOT NULL REFERENCES businesses(business_id),
    external_id  TEXT NOT NULL,                   -- the source's own product ID
    name         TEXT,
    UNIQUE (business_id, external_id)
);

CREATE TABLE IF NOT EXISTS reviews (
    review_id        INTEGER PRIMARY KEY,
    business_id      INTEGER NOT NULL REFERENCES businesses(business_id),
    product_id       INTEGER REFERENCES products(product_id),   -- empty for service reviews
    external_id      TEXT NOT NULL,               -- the source's own review ID
    review_type      TEXT NOT NULL CHECK (review_type IN ('product', 'service')),
    rating           INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    title            TEXT,
    body             TEXT NOT NULL CHECK (body <> ''),
    language         TEXT NOT NULL,               -- en, fr...
    reviewed_at      TEXT NOT NULL,
    updated_at       TEXT NOT NULL,               -- same as reviewed_at if never edited
    is_verified      BOOLEAN,                     -- the source says it is a real customer; empty = not stated
    is_incentivized  BOOLEAN,                     -- the reviewer got something for it; empty = not stated
    fetched_at       TEXT NOT NULL,
    UNIQUE (business_id, external_id)             -- the same review can never be stored twice
);

-- What every collection run did, one row per business and job.
CREATE TABLE IF NOT EXISTS collection_runs (
    run_id           TEXT NOT NULL,
    business_id      INTEGER NOT NULL REFERENCES businesses(business_id),
    view             TEXT NOT NULL,               -- which slice: latest, low_rated, from_2_star...
    pages            INTEGER NOT NULL,
    new_records      INTEGER NOT NULL,
    stopped_because  TEXT,
    error            TEXT,
    PRIMARY KEY (run_id, business_id, view)
);

CREATE INDEX IF NOT EXISTS idx_reviews_rating  ON reviews(rating);
CREATE INDEX IF NOT EXISTS idx_reviews_date    ON reviews(reviewed_at);
CREATE INDEX IF NOT EXISTS idx_reviews_product ON reviews(product_id);
