DROP TABLE IF EXISTS rejected CASCADE;
DROP TABLE IF EXISTS price_history CASCADE;
DROP TABLE IF EXISTS load_log CASCADE;
DROP TABLE IF EXISTS books CASCADE;

CREATE TABLE books (
    upc         TEXT PRIMARY KEY,
    title       TEXT NOT NULL,
    category    TEXT,
    price       NUMERIC(10,2),
    rating      SMALLINT,
    stock       INTEGER,
    url         TEXT,
    first_seen  TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_seen   TIMESTAMPTZ NOT NULL DEFAULT now(),
    is_active   BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE price_history (
    id           BIGSERIAL PRIMARY KEY,
    upc          TEXT NOT NULL REFERENCES books(upc) ON DELETE CASCADE,
    price        NUMERIC(10,2) NOT NULL,
    snapshot_at  TIMESTAMPTZ NOT NULL,
    UNIQUE (upc, snapshot_at)
);

CREATE TABLE load_log (
    id           BIGSERIAL PRIMARY KEY,
    started_at   TIMESTAMPTZ NOT NULL,
    finished_at  TIMESTAMPTZ,
    snapshot_at  TIMESTAMPTZ NOT NULL,
    found        INTEGER DEFAULT 0,
    inserted     INTEGER DEFAULT 0,
    updated      INTEGER DEFAULT 0,
    rejected     INTEGER DEFAULT 0,
    errors       INTEGER DEFAULT 0,
    status       TEXT NOT NULL DEFAULT 'running'
);

CREATE TABLE rejected (
    id           BIGSERIAL PRIMARY KEY,
    upc          TEXT,
    raw_price    TEXT,
    reason       TEXT NOT NULL,
    snapshot_at  TIMESTAMPTZ NOT NULL
);