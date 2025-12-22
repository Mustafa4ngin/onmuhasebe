DROP TABLE IF EXISTS payments CASCADE;
DROP TABLE IF EXISTS customer_debts CASCADE;
DROP TABLE IF EXISTS sale_details CASCADE;
DROP TABLE IF EXISTS sales CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS employees CASCADE;
DROP TABLE IF EXISTS categories CASCADE;
DROP VIEW IF EXISTS customer_statistics CASCADE;

CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT,
    tax_number VARCHAR(20),
    customer_type VARCHAR(50),
    discount_rate DECIMAL(5,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) UNIQUE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    unit_price DECIMAL(10,2) NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    min_stock_level INTEGER DEFAULT 0,
    category_id INTEGER REFERENCES categories(id),
    expiry_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS employees (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    username VARCHAR(100) UNIQUE,
    password_hash TEXT,
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT,
    position VARCHAR(50),
    role VARCHAR(50) DEFAULT 'Kasiyer',
    salary DECIMAL(10,2),
    hire_date DATE DEFAULT CURRENT_DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sales (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    employee_id INTEGER REFERENCES employees(id),
    sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10,2) NOT NULL DEFAULT 0,
    paid_amount DECIMAL(10,2) NOT NULL DEFAULT 0,
    payment_method VARCHAR(20),
    status VARCHAR(20) DEFAULT 'completed',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sale_details (
    id SERIAL PRIMARY KEY,
    sale_id INTEGER REFERENCES sales(id) ON DELETE CASCADE,
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    discount_rate DECIMAL(5,2) DEFAULT 0,
    total_price DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS customer_debts (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER REFERENCES customers(id),
    sale_id INTEGER REFERENCES sales(id),
    original_amount DECIMAL(10,2) NOT NULL,
    remaining_amount DECIMAL(10,2) NOT NULL,
    due_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS payments (
    id SERIAL PRIMARY KEY,
    sale_id INTEGER REFERENCES sales(id),
    amount DECIMAL(10,2) NOT NULL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    payment_method VARCHAR(20) DEFAULT 'cash',
    reference_number VARCHAR(50),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE OR REPLACE VIEW customer_statistics AS
SELECT
    c.id,
    c.name,
    c.phone,
    c.discount_rate,
    c.created_at as registration_date,
    COUNT(DISTINCT s.id) as total_sales,
    COALESCE(SUM(s.total_amount), 0) as total_spent,
    COALESCE(SUM(cd.remaining_amount), 0) as total_debt,
    MAX(s.sale_date) as last_purchase_date
FROM
    customers c
    LEFT JOIN sales s ON c.id = s.customer_id
    LEFT JOIN customer_debts cd ON c.id = cd.customer_id AND cd.status = 'active'
GROUP BY
    c.id, c.name, c.phone, c.discount_rate, c.created_at;

-- Ürün satış istatistikleri view'ı
CREATE OR REPLACE VIEW product_sales_statistics AS
SELECT
    p.id as product_id,
    p.name as product_name,
    c.name as category_name,
    COUNT(DISTINCT sd.sale_id) as total_sales,
    SUM(sd.quantity) as total_quantity_sold,
    SUM(sd.total_price) as total_revenue,
    MAX(s.sale_date) as last_sale_date
FROM
    products p
    LEFT JOIN categories c ON p.category_id = c.id
    LEFT JOIN sale_details sd ON p.id = sd.product_id
    LEFT JOIN sales s ON sd.sale_id = s.id AND s.status = 'completed'
GROUP BY
    p.id, p.name, c.name;

-- Kategori satış istatistikleri view'ı
CREATE OR REPLACE VIEW category_sales_statistics AS
SELECT
    c.id as category_id,
    c.name as category_name,
    COUNT(DISTINCT p.id) as total_products,
    SUM(p.stock_quantity) as total_stock,
    COUNT(DISTINCT sd.sale_id) as total_sales,
    SUM(sd.quantity) as total_quantity_sold,
    SUM(sd.total_price) as total_revenue
FROM
    categories c
    LEFT JOIN products p ON c.id = p.category_id
    LEFT JOIN sale_details sd ON p.id = sd.product_id
    LEFT JOIN sales s ON sd.sale_id = s.id AND s.status = 'completed'
GROUP BY
    c.id, c.name;
