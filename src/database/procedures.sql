-- Stored Procedure'lar için SQL dosyası

-- pgcrypto extension'ını etkinleştir (şifreleme için gerekli)
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Şifre hash'leme fonksiyonu (SHA256)
CREATE OR REPLACE FUNCTION hash_password(password_text TEXT)
RETURNS TEXT AS $$
BEGIN
    -- SHA256 ile hash'le (salt kullanmadan)
    RETURN encode(digest(password_text, 'sha256'), 'hex');
END;
$$ LANGUAGE plpgsql;

-- Şifre doğrulama fonksiyonu
CREATE OR REPLACE FUNCTION verify_password(password_text TEXT, password_hash TEXT)
RETURNS BOOLEAN AS $$
BEGIN
    -- Hash'lenmiş şifreyi kontrol et
    RETURN hash_password(password_text) = password_hash;
END;
$$ LANGUAGE plpgsql;

-- Kasiyer giriş doğrulama stored procedure
CREATE OR REPLACE FUNCTION authenticate_cashier(
    p_username VARCHAR,
    p_password TEXT
)
RETURNS TABLE(
    employee_id INTEGER,
    employee_name VARCHAR,
    employee_position VARCHAR,
    employee_role VARCHAR,
    is_authenticated BOOLEAN
) AS $$
DECLARE
    v_employee_id INTEGER;
    v_employee_name VARCHAR;
    v_position VARCHAR;
    v_role VARCHAR;
    v_password_hash TEXT;
    v_is_active BOOLEAN;
BEGIN
    -- Kullanıcı adı ve aktiflik kontrolü
    SELECT e.id, e.password_hash, e.is_active, e.name, e.position, e.role
    INTO v_employee_id, v_password_hash, v_is_active, v_employee_name, v_position, v_role
    FROM employees e
    WHERE e.username = p_username;

    -- Kullanıcı bulunamadı
    IF v_employee_id IS NULL THEN
        RETURN QUERY SELECT NULL::INTEGER, NULL::VARCHAR, NULL::VARCHAR, NULL::VARCHAR, FALSE::BOOLEAN;
        RETURN;
    END IF;

    -- Kullanıcı aktif değil
    IF NOT v_is_active THEN
        RETURN QUERY SELECT v_employee_id, v_employee_name, v_position AS employee_position, v_role AS employee_role, FALSE::BOOLEAN;
        RETURN;
    END IF;

    -- Şifre kontrolü
    IF verify_password(p_password, v_password_hash) THEN
        RETURN QUERY SELECT v_employee_id, v_employee_name, v_position AS employee_position, v_role AS employee_role, TRUE::BOOLEAN;
    ELSE
        RETURN QUERY SELECT v_employee_id, v_employee_name, v_position AS employee_position, v_role AS employee_role, FALSE::BOOLEAN;
    END IF;
END;
$$ LANGUAGE plpgsql;

-- Kasiyer şifre güncelleme stored procedure
CREATE OR REPLACE FUNCTION update_cashier_password(
    p_employee_id INTEGER,
    p_old_password TEXT,
    p_new_password TEXT
)
RETURNS BOOLEAN AS $$
DECLARE
    v_current_hash TEXT;
    v_is_authenticated BOOLEAN;
BEGIN
    -- Mevcut şifreyi al
    SELECT password_hash INTO v_current_hash
    FROM employees
    WHERE id = p_employee_id;

    -- Çalışan bulunamadı
    IF v_current_hash IS NULL THEN
        RAISE EXCEPTION 'Çalışan bulunamadı';
    END IF;

    -- Eski şifre kontrolü
    IF NOT verify_password(p_old_password, v_current_hash) THEN
        RAISE EXCEPTION 'Eski şifre hatalı';
    END IF;

    -- Yeni şifre güncelle
    UPDATE employees
    SET password_hash = hash_password(p_new_password),
        updated_at = CURRENT_TIMESTAMP
    WHERE id = p_employee_id;

    RETURN TRUE;
END;
$$ LANGUAGE plpgsql;

-- Admin tarafından kasiyer şifre sıfırlama stored procedure
CREATE OR REPLACE FUNCTION reset_cashier_password(
    p_employee_id INTEGER,
    p_new_password TEXT
)
RETURNS BOOLEAN AS $$
BEGIN
    -- Çalışan var mı kontrol et
    IF NOT EXISTS (SELECT 1 FROM employees WHERE id = p_employee_id) THEN
        RAISE EXCEPTION 'Çalışan bulunamadı';
    END IF;

    -- Şifreyi sıfırla
    UPDATE employees
    SET password_hash = hash_password(p_new_password),
        updated_at = CURRENT_TIMESTAMP
    WHERE id = p_employee_id;

    RETURN TRUE;
END;
$$ LANGUAGE plpgsql;

-- Kasiyer oluşturma stored procedure
CREATE OR REPLACE FUNCTION create_cashier(
    p_name VARCHAR(100),
    p_username VARCHAR(100),
    p_password TEXT,
    p_phone VARCHAR(20) DEFAULT NULL,
    p_email VARCHAR(100) DEFAULT NULL,
    p_address TEXT DEFAULT NULL,
    p_position VARCHAR(50) DEFAULT 'Kasiyer',
    p_salary DECIMAL(10,2) DEFAULT NULL,
    p_hire_date DATE DEFAULT CURRENT_DATE
)
RETURNS INTEGER AS $$
DECLARE
    v_employee_id INTEGER;
BEGIN
    -- Kullanıcı adı kontrolü
    IF EXISTS (SELECT 1 FROM employees WHERE username = p_username) THEN
        RAISE EXCEPTION 'Bu kullanıcı adı zaten kullanılıyor';
    END IF;

    -- Çalışan oluştur
    INSERT INTO employees (
        name, username, password_hash, phone, email, address,
        position, salary, hire_date, is_active
    )
    VALUES (
        p_name, p_username, hash_password(p_password), p_phone, p_email, p_address,
        p_position, p_salary, p_hire_date, TRUE
    )
    RETURNING id INTO v_employee_id;

    RETURN v_employee_id;
END;
$$ LANGUAGE plpgsql;

-- Kasiyer aktiflik durumu güncelleme stored procedure
CREATE OR REPLACE FUNCTION update_cashier_status(
    p_employee_id INTEGER,
    p_is_active BOOLEAN
)
RETURNS BOOLEAN AS $$
BEGIN
    -- Çalışan var mı kontrol et
    IF NOT EXISTS (SELECT 1 FROM employees WHERE id = p_employee_id) THEN
        RAISE EXCEPTION 'Çalışan bulunamadı';
    END IF;

    -- Durumu güncelle
    UPDATE employees
    SET is_active = p_is_active,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = p_employee_id;

    RETURN TRUE;
END;
$$ LANGUAGE plpgsql;

-- Günlük satış özeti stored procedure
CREATE OR REPLACE FUNCTION get_daily_sales_summary(
    p_sale_date DATE DEFAULT CURRENT_DATE
)
RETURNS TABLE(
    total_sales_count BIGINT,
    total_revenue DECIMAL(10,2),
    total_debt DECIMAL(10,2),
    unique_customers BIGINT,
    unique_products BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(DISTINCT s.id)::BIGINT as total_sales_count,
        COALESCE(SUM(s.total_amount), 0)::DECIMAL(10,2) as total_revenue,
        COALESCE(SUM(s.total_amount - s.paid_amount), 0)::DECIMAL(10,2) as total_debt,
        COUNT(DISTINCT s.customer_id)::BIGINT as unique_customers,
        COUNT(DISTINCT sd.product_id)::BIGINT as unique_products
    FROM sales s
    LEFT JOIN sale_details sd ON s.id = sd.sale_id
    WHERE DATE(s.sale_date) = p_sale_date
    AND s.status = 'completed';
END;
$$ LANGUAGE plpgsql;

-- Müşteri borç özeti stored procedure
CREATE OR REPLACE FUNCTION get_customer_debt_summary(
    p_customer_id INTEGER DEFAULT NULL
)
RETURNS TABLE(
    customer_id INTEGER,
    customer_name VARCHAR(100),
    total_debt DECIMAL(10,2),
    debt_count BIGINT,
    oldest_debt_date DATE
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        c.id::INTEGER as customer_id,
        c.name::VARCHAR(100) as customer_name,
        COALESCE(SUM(cd.remaining_amount), 0)::DECIMAL(10,2) as total_debt,
        COUNT(cd.id)::BIGINT as debt_count,
        MIN(cd.due_date)::DATE as oldest_debt_date
    FROM customers c
    LEFT JOIN customer_debts cd ON c.id = cd.customer_id AND cd.status = 'active'
    WHERE (p_customer_id IS NULL OR c.id = p_customer_id)
    GROUP BY c.id, c.name
    HAVING COALESCE(SUM(cd.remaining_amount), 0) > 0
    ORDER BY total_debt DESC;
END;
$$ LANGUAGE plpgsql;

-- Stok uyarıları stored procedure
CREATE OR REPLACE FUNCTION get_stock_alerts()
RETURNS TABLE(
    product_id INTEGER,
    product_name VARCHAR(100),
    current_stock INTEGER,
    min_stock_level INTEGER,
    stock_status VARCHAR(20)
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        p.id::INTEGER as product_id,
        p.name::VARCHAR(100) as product_name,
        p.stock_quantity::INTEGER as current_stock,
        p.min_stock_level::INTEGER as min_stock_level,
        CASE
            WHEN p.stock_quantity = 0 THEN 'Tükendi'::VARCHAR
            WHEN p.stock_quantity <= p.min_stock_level THEN 'Düşük Stok'::VARCHAR
            ELSE 'Normal'::VARCHAR
        END as stock_status
    FROM products p
    WHERE p.stock_quantity <= p.min_stock_level
    ORDER BY p.stock_quantity ASC, p.name;
END;
$$ LANGUAGE plpgsql;

