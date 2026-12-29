CREATE TABLE IF NOT EXISTS pickups (
    ticket varchar(12) PRIMARY KEY,
    picked_at timestamptz NOT NULL DEFAULT now()
);
