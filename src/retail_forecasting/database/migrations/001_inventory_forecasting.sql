CREATE TABLE IF NOT EXISTS retailers (
    retailer_id VARCHAR(100) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS products (
    retailer_id VARCHAR(100) NOT NULL,
    product_id VARCHAR(100) NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    unit_of_measure VARCHAR(50),
    selling_price NUMERIC(14,4),
    purchase_cost NUMERIC(14,4),
    minimum_order_quantity NUMERIC(14,4) DEFAULT 0,
    order_multiple NUMERIC(14,4) DEFAULT 1,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (retailer_id, product_id),
    FOREIGN KEY (retailer_id) REFERENCES retailers(retailer_id)
);

CREATE TABLE IF NOT EXISTS daily_sales (
    retailer_id VARCHAR(100) NOT NULL,
    product_id VARCHAR(100) NOT NULL,
    sales_date DATE NOT NULL,
    units_sold NUMERIC(14,4),
    units_returned NUMERIC(14,4) NOT NULL DEFAULT 0,
    selling_price NUMERIC(14,4),
    discount NUMERIC(14,4) DEFAULT 0,
    sales_status VARCHAR(50),
    data_complete BOOLEAN NOT NULL DEFAULT FALSE,
    stockout_indicator BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (retailer_id, product_id, sales_date),
    FOREIGN KEY (retailer_id, product_id) REFERENCES products(retailer_id, product_id)
);
CREATE INDEX IF NOT EXISTS idx_daily_sales_retailer_date ON daily_sales(retailer_id, sales_date);

CREATE TABLE IF NOT EXISTS inventory_daily (
    retailer_id VARCHAR(100) NOT NULL,
    product_id VARCHAR(100) NOT NULL,
    inventory_date DATE NOT NULL,
    opening_stock NUMERIC(14,4),
    received_qty NUMERIC(14,4),
    closing_stock NUMERIC(14,4),
    damaged_qty NUMERIC(14,4),
    reserved_stock NUMERIC(14,4),
    stockout_hours NUMERIC(8,2),
    stockout_indicator BOOLEAN NOT NULL DEFAULT FALSE,
    inventory_complete BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (retailer_id, product_id, inventory_date),
    FOREIGN KEY (retailer_id, product_id) REFERENCES products(retailer_id, product_id)
);

CREATE TABLE IF NOT EXISTS calendar_events (
    event_id BIGSERIAL PRIMARY KEY,
    retailer_id VARCHAR(100),
    event_date DATE NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    event_name VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS model_registry (
    retailer_id VARCHAR(100) NOT NULL,
    model_version VARCHAR(100) NOT NULL,
    method VARCHAR(100) NOT NULL,
    artifact_path TEXT NOT NULL,
    metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
    active BOOLEAN NOT NULL DEFAULT FALSE,
    registered_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (retailer_id, model_version),
    FOREIGN KEY (retailer_id) REFERENCES retailers(retailer_id)
);
