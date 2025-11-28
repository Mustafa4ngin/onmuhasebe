from datetime import datetime
from src.config.database import get_connection

class Product:
    def __init__(self, id=None, code=None, name=None, description=None, unit_price=0,
                 stock_quantity=0, min_stock_level=0, category_id=None, expiry_date=None):
        self.id = id
        self.code = code
        self.name = name
        self.description = description
        self.unit_price = unit_price
        self.stock_quantity = stock_quantity
        self.min_stock_level = min_stock_level
        self.category_id = category_id
        self.expiry_date = expiry_date
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    @staticmethod
    def create(code, name, description=None, unit_price=0, stock_quantity=0,
            min_stock_level=0, category=None, expiry_date=None):
        conn, cur = get_connection()
        try:
            # Önce kategoriyi oluştur veya var olanı al
            if category:
                cur.execute("""
                    WITH ins AS (
                        INSERT INTO categories (name)
                        VALUES (%s)
                        ON CONFLICT (name) DO NOTHING
                        RETURNING id
                    )
                    SELECT id FROM ins
                    UNION ALL
                    SELECT id FROM categories WHERE name = %s
                    LIMIT 1
                """, (category, category))
                result = cur.fetchone()
                category_id = result['id'] if result else None
            else:
                category_id = None

            # Ürünü ekle
            cur.execute("""
                INSERT INTO products
                (code, name, description, unit_price, stock_quantity,
                min_stock_level, category_id, expiry_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (code, name, description, unit_price, stock_quantity,
                min_stock_level, category_id, expiry_date))

            product_id = cur.fetchone()['id']
            conn.commit()
            return product_id
        except Exception as e:
            conn.rollback()
            raise Exception(f"Ürün eklenirken hata oluştu: {str(e)}")
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_all():
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                ORDER BY p.name
            """)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_by_id(product_id):
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.id = %s
            """, (product_id,))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def update(product_id, code, name, description=None, unit_price=0,
              stock_quantity=0, min_stock_level=0, category=None, expiry_date=None):
        conn, cur = get_connection()
        try:
            # Kategori yönetimi
            if category:
                cur.execute("""
                    WITH ins AS (
                        INSERT INTO categories (name)
                        VALUES (%s)
                        ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                        RETURNING id
                    )
                    SELECT id FROM ins
                    UNION ALL
                    SELECT id FROM categories WHERE name = %s
                    LIMIT 1
                """, (category, category))
                result = cur.fetchone()
                category_id = result['id'] if result else None
            else:
                category_id = None

            cur.execute("""
                UPDATE products
                SET code = %s, name = %s, description = %s, unit_price = %s,
                    stock_quantity = %s, min_stock_level = %s, category_id = %s,
                    expiry_date = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (code, name, description, unit_price, stock_quantity,
                 min_stock_level, category_id, expiry_date, product_id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def delete(product_id):
        conn, cur = get_connection()
        try:
            cur.execute("DELETE FROM products WHERE id = %s", (product_id,))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def search(query):
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.code ILIKE %s OR p.name ILIKE %s OR c.name ILIKE %s
                ORDER BY p.name
            """, (f'%{query}%', f'%{query}%', f'%{query}%'))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_low_stock_products():
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT p.*, c.name as category_name
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.stock_quantity <= p.min_stock_level
                ORDER BY p.name
            """)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_expiring_products():
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT p.*, c.name as category_name,
                       (p.expiry_date - CURRENT_DATE) as days_until_expiry
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                WHERE p.expiry_date IS NOT NULL
                AND p.expiry_date - CURRENT_DATE <= 1
                AND p.stock_quantity > 0
                ORDER BY p.expiry_date
            """)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def create_category(name, description=None):
        conn, cur = get_connection()
        try:
            cur.execute("""
                INSERT INTO categories (name, description)
                VALUES (%s, %s)
                RETURNING id
            """, (name, description))
            result = cur.fetchone()
            if not result:
                raise Exception("Kategori oluşturulamadı")
            category_id = result['id'] if isinstance(result, dict) else result[0]
            conn.commit()
            return category_id
        except Exception as e:
            conn.rollback()
            raise Exception(f"Kategori eklenirken hata oluştu: {str(e)}")
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def update_category(category_id, name, description=None):
        conn, cur = get_connection()
        try:
            cur.execute("""
                UPDATE categories
                SET name = %s, description = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (name, description, category_id))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise Exception(f"Kategori güncellenirken hata oluştu: {str(e)}")
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def delete_category(category_id):
        conn, cur = get_connection()
        try:
            # Önce kategoriye ait ürünleri kontrol et
            cur.execute("SELECT COUNT(*) FROM products WHERE category_id = %s", (category_id,))
            result = cur.fetchone()
            count = result[0] if isinstance(result, (dict, tuple, list)) else (result.get('count') if isinstance(result, dict) else result)
            if count and count > 0:
                raise Exception("Bu kategoriye ait ürünler var. Önce ürünleri silmelisiniz.")

            cur.execute("DELETE FROM categories WHERE id = %s", (category_id,))
            conn.commit()
            return True
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_category_by_id(category_id):
        conn, cur = get_connection()
        try:
            cur.execute("SELECT * FROM categories WHERE id = %s", (category_id,))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_category_statistics():
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT
                    c.id as category_id,
                    c.name as category_name,
                    c.description,
                    COUNT(p.id) as total_products,
                    COALESCE(SUM(p.stock_quantity), 0) as total_stock,
                    COUNT(DISTINCT sd.sale_id) as total_sales,
                    COALESCE(SUM(sd.quantity), 0) as total_quantity_sold,
                    COALESCE(SUM(sd.total_price), 0) as total_revenue
                FROM categories c
                LEFT JOIN products p ON c.id = p.category_id
                LEFT JOIN sale_details sd ON p.id = sd.product_id
                LEFT JOIN sales s ON sd.sale_id = s.id AND s.status = 'completed'
                GROUP BY c.id, c.name, c.description
                ORDER BY c.name
            """)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def search_categories(query):
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT
                    c.*,
                    COUNT(p.id) as total_products,
                    COALESCE(SUM(p.stock_quantity), 0) as total_stock
                FROM categories c
                LEFT JOIN products p ON c.id = p.category_id
                WHERE c.name ILIKE %s OR c.description ILIKE %s
                GROUP BY c.id
                ORDER BY c.name
            """, (f'%{query}%', f'%{query}%'))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_product_sales_statistics():
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT
                    p.id as product_id,
                    p.name as product_name,
                    c.name as category_name,
                    COUNT(DISTINCT sd.sale_id) as total_sales,
                    COALESCE(SUM(sd.quantity), 0) as total_quantity_sold,
                    COALESCE(SUM(sd.total_price), 0) as total_revenue,
                    MAX(s.sale_date) as last_sale_date
                FROM products p
                LEFT JOIN categories c ON p.category_id = c.id
                LEFT JOIN sale_details sd ON p.id = sd.product_id
                LEFT JOIN sales s ON sd.sale_id = s.id AND s.status = 'completed'
                GROUP BY p.id, p.name, c.name
                ORDER BY total_revenue DESC
            """)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_periodic_sales_statistics(period_type='day'):
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT
                    DATE_TRUNC(%s, s.sale_date) as period,
                    COUNT(*) as total_sales,
                    SUM(s.total_amount) as total_revenue,
                    COUNT(DISTINCT s.customer_id) as unique_customers,
                    COUNT(DISTINCT sd.product_id) as unique_products
                FROM sales s
                LEFT JOIN sale_details sd ON s.id = sd.sale_id
                WHERE s.status = 'completed'
                GROUP BY DATE_TRUNC(%s, s.sale_date)
                ORDER BY period DESC
            """, (period_type, period_type))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_sales_statistics(period='day'):
        # Türkçe period değerlerini İngilizce'ye çevir
        period_map = {
            'günlük': 'day',
            'haftalık': 'week',
            'aylık': 'month',
            'yıllık': 'year'
        }

        # Eğer Türkçe değer varsa İngilizce'ye çevir
        period = period_map.get(period.lower(), period)

        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT
                    DATE_TRUNC(%s, s.sale_date) as period,
                    COUNT(DISTINCT s.id) as total_sales,
                    COALESCE(SUM(s.total_amount), 0) as total_revenue,
                    COUNT(DISTINCT s.customer_id) as unique_customers,
                    COUNT(DISTINCT sd.product_id) as unique_products
                FROM sales s
                LEFT JOIN sale_details sd ON s.id = sd.sale_id
                WHERE s.status = 'completed'
                GROUP BY DATE_TRUNC(%s, s.sale_date)
                ORDER BY period DESC
            """, (period, period))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_category_sales_statistics():
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT
                    c.id as category_id,
                    c.name as category_name,
                    COUNT(DISTINCT p.id) as total_products,
                    COALESCE(SUM(p.stock_quantity), 0) as total_stock,
                    COUNT(DISTINCT sd.sale_id) as total_sales,
                    COALESCE(SUM(sd.quantity), 0) as total_quantity_sold,
                    COALESCE(SUM(sd.total_price), 0) as total_revenue
                FROM categories c
                LEFT JOIN products p ON c.id = p.category_id
                LEFT JOIN sale_details sd ON p.id = sd.product_id
                LEFT JOIN sales s ON sd.sale_id = s.id AND s.status = 'completed'
                GROUP BY c.id, c.name
                ORDER BY c.name
            """)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_categories():
        conn, cur = get_connection()
        try:
            cur.execute("SELECT * FROM categories ORDER BY name")
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()
