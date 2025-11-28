CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_customers_updated_at
    BEFORE UPDATE ON customers
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_products_updated_at
    BEFORE UPDATE ON products
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_sales_updated_at
    BEFORE UPDATE ON sales
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_employees_updated_at
    BEFORE UPDATE ON employees
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE OR REPLACE FUNCTION update_stock_quantity()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE products
        SET stock_quantity = stock_quantity - NEW.quantity
        WHERE id = NEW.product_id;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE products
        SET stock_quantity = stock_quantity + OLD.quantity
        WHERE id = OLD.product_id;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_stock_after_sale
    AFTER INSERT OR DELETE ON sale_details
    FOR EACH ROW
    EXECUTE FUNCTION update_stock_quantity();

CREATE OR REPLACE FUNCTION check_expiry_date()
RETURNS TRIGGER AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM categories c
        WHERE c.id = NEW.category_id AND LOWER(c.name) = 'gıda'
    ) AND NEW.expiry_date IS NULL THEN
        RAISE EXCEPTION 'Gıda ürünleri için son kullanma tarihi zorunludur';
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER enforce_expiry_date
    BEFORE INSERT OR UPDATE ON products
    FOR EACH ROW
    EXECUTE FUNCTION check_expiry_date();

CREATE OR REPLACE VIEW expiring_products AS
SELECT
    p.id,
    p.code,
    p.name,
    p.expiry_date,
    c.name as category_name,
    p.stock_quantity,
    CURRENT_DATE as current_date,
    (p.expiry_date - CURRENT_DATE) as days_until_expiry
FROM
    products p
    JOIN categories c ON p.category_id = c.id
WHERE
    p.expiry_date IS NOT NULL
    AND p.expiry_date - CURRENT_DATE <= 1
    AND p.stock_quantity > 0;

CREATE OR REPLACE VIEW sales_statistics AS
SELECT
    p.category_id,
    c.name as category_name,
    p.id as product_id,
    p.name as product_name,
    SUM(sd.quantity) as total_quantity_sold,
    SUM(sd.total_price) as total_revenue,
    DATE_TRUNC('day', s.sale_date) as sale_date
FROM
    sale_details sd
    JOIN products p ON sd.product_id = p.id
    JOIN categories c ON p.category_id = c.id
    JOIN sales s ON sd.sale_id = s.id
GROUP BY
    p.category_id, c.name, p.id, p.name, DATE_TRUNC('day', s.sale_date);
