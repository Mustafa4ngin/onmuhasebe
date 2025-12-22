from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from src.config.database import get_connection

class Sale:
    def __init__(self):
        self.conn = None
        self.cur = None

    @staticmethod
    def create(customer_id: Optional[int], sale_items: List[Dict], payment_method: str,
               paid_amount: float, employee_id: Optional[int] = None, notes: Optional[str] = None, status: str = 'completed') -> int:
        if not sale_items or len(sale_items) == 0:
            raise ValueError("Satış öğeleri boş olamaz")

        if not payment_method or not payment_method.strip():
            payment_method = 'Nakit'

        if paid_amount is None:
            paid_amount = 0.0

        if paid_amount < 0:
            raise ValueError("Ödenen tutar negatif olamaz")

        conn, cur = None, None
        try:
            conn, cur = get_connection()

            # Toplam tutarı hesapla
            total_amount = 0.0
            for item in sale_items:
                if not item:
                    continue
                try:
                    quantity = int(item.get('quantity', 0))
                    unit_price = float(item.get('unit_price', 0))
                    discount_rate = float(item.get('discount_rate', 0))

                    if quantity <= 0 or unit_price < 0 or discount_rate < 0:
                        raise ValueError(f"Geçersiz satış öğesi: {item}")

                    total_price = quantity * unit_price * (1 - discount_rate/100)
                    total_amount += total_price
                except (KeyError, ValueError, TypeError) as e:
                    raise ValueError(f"Satış öğesi işlenirken hata: {str(e)}")

            if total_amount <= 0:
                raise ValueError("Toplam tutar 0'dan büyük olmalıdır")

            if not employee_id:
                raise ValueError("Satış yapabilmek için kasiyer girişi zorunludur!")

            cur.execute("""
                INSERT INTO sales
                (customer_id, employee_id, total_amount, paid_amount, payment_method, notes, sale_date, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (customer_id, employee_id, total_amount, paid_amount, payment_method.strip(), notes or None, datetime.now(), status))

            result = cur.fetchone()
            if not result:
                raise Exception("Satış oluşturulamadı")

            sale_id = result[0] if isinstance(result, dict) else result[0]

            # Satış detaylarını ekle
            for item in sale_items:
                if not item:
                    continue
                try:
                    product_id = item.get('product_id')
                    if not product_id:
                        raise ValueError("Ürün ID boş olamaz")

                    quantity = int(item.get('quantity', 0))
                    unit_price = float(item.get('unit_price', 0))
                    discount_rate = float(item.get('discount_rate', 0))
                    total_price = quantity * unit_price * (1 - discount_rate/100)

                    cur.execute("""
                        INSERT INTO sale_details
                        (sale_id, product_id, quantity, unit_price, discount_rate, total_price)
                        VALUES (%s, %s, %s, %s, %s, %s)
                    """, (sale_id, product_id, quantity, unit_price, discount_rate, total_price))
                except (KeyError, ValueError, TypeError) as e:
                    raise ValueError(f"Satış detayı eklenirken hata: {str(e)}")

            # Borç kaydı oluştur
            if customer_id and paid_amount < total_amount:
                remaining = total_amount - paid_amount
                due_date = datetime.now() + timedelta(days=30)

                cur.execute("""
                    INSERT INTO customer_debts
                    (customer_id, sale_id, original_amount, remaining_amount, due_date)
                    VALUES (%s, %s, %s, %s, %s)
                """, (customer_id, sale_id, total_amount, remaining, due_date))

            conn.commit()
            return sale_id

        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if cur:
                try:
                    cur.close()
                except:
                    pass
            if conn:
                try:
                    conn.close()
                except:
                    pass

    @staticmethod
    def get_all():
        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("""
                SELECT
                    id,
                    customer_id,
                    sale_date,
                    total_amount,
                    paid_amount,
                    (total_amount - paid_amount) as remaining_amount,
                    payment_method,
                    status,
                    notes,
                    COALESCE((SELECT name FROM customers WHERE id = sales.customer_id), '-') as customer_name
                FROM sales
                ORDER BY sale_date DESC;
            """)
            results = cur.fetchall()
            return results or []
        except Exception as e:
            print(f"Hata detayı: {str(e)}")
            return []
        finally:
            if cur:
                try:
                    cur.close()
                except:
                    pass
            if conn:
                try:
                    conn.close()
                except:
                    pass

    @staticmethod
    def get_by_id(sale_id: int):
        if not sale_id:
            return None

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("""
                SELECT
                    s.id,
                    s.customer_id,
                    s.sale_date,
                    s.total_amount,
                    s.paid_amount,
                    (s.total_amount - s.paid_amount) as remaining_amount,
                    s.payment_method,
                    s.status,
                    s.notes,
                    c.name as customer_name,
                    c.phone as customer_phone
                FROM sales s
                LEFT JOIN customers c ON s.customer_id = c.id
                WHERE s.id = %s
            """, (sale_id,))

            sale = cur.fetchone()
            if sale:
                cur.execute("""
                    SELECT
                        sd.*,
                        p.name as product_name,
                        p.code as product_code
                    FROM sale_details sd
                    JOIN products p ON sd.product_id = p.id
                    WHERE sd.sale_id = %s
                """, (sale_id,))
                details = cur.fetchall()
                if isinstance(sale, dict):
                    sale['details'] = details or []
                else:
                    # DictCursor kullanılmıyorsa
                    sale_dict = dict(sale)
                    sale_dict['details'] = details or []
                    sale = sale_dict
                return sale
            return None
        except Exception as e:
            raise Exception(f"Satış bilgisi alınırken hata: {str(e)}")
        finally:
            if cur:
                try:
                    cur.close()
                except:
                    pass
            if conn:
                try:
                    conn.close()
                except:
                    pass

    @staticmethod
    def get_daily_sales(date=None):
        conn, cur = get_connection()
        try:
            date = date or datetime.now().date()
            cur.execute("""
                SELECT
                    s.id,
                    s.customer_id,
                    s.sale_date,
                    s.total_amount,
                    s.paid_amount,
                    (s.total_amount - s.paid_amount) as remaining_amount,
                    s.payment_method,
                    s.status,
                    s.notes,
                    c.name as customer_name
                FROM sales s
                LEFT JOIN customers c ON s.customer_id = c.id
                WHERE DATE(s.sale_date) = %s
                ORDER BY s.sale_date DESC
            """, (date,))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_period_sales(period):
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT s.*, c.name as customer_name
                FROM sales s
                LEFT JOIN customers c ON s.customer_id = c.id
                WHERE DATE_TRUNC(%s, s.sale_date) = DATE_TRUNC(%s, CURRENT_DATE)
                ORDER BY s.sale_date DESC
            """, (period, period))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_sales_summary(period=None):
        conn, cur = get_connection()
        try:
            query = """
                SELECT
                    COUNT(*) as total_sales,
                    COALESCE(SUM(total_amount), 0) as total_revenue,
                    COALESCE(SUM(total_amount - paid_amount), 0) as total_debt
                FROM sales
                WHERE status = 'completed'
            """

            if period:
                query += " AND DATE_TRUNC(%s, sale_date) = DATE_TRUNC(%s, CURRENT_DATE)"
                cur.execute(query, (period, period))
            else:
                cur.execute(query)

            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def cancel_sale(sale_id: int):
        conn, cur = get_connection()
        try:
            cur.execute("SELECT * FROM sales WHERE id = %s", (sale_id,))
            sale = cur.fetchone()

            if not sale:
                raise Exception("Satış bulunamadı")

            cur.execute("""
                UPDATE sales
                SET status = 'cancelled',
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (sale_id,))

            cur.execute("""
                UPDATE products p
                SET stock_quantity = p.stock_quantity + sd.quantity
                FROM sale_details sd
                WHERE sd.sale_id = %s AND sd.product_id = p.id
            """, (sale_id,))

            cur.execute("""
                UPDATE customer_debts
                SET status = 'cancelled',
                    updated_at = CURRENT_TIMESTAMP
                WHERE sale_id = %s
            """, (sale_id,))

            conn.commit()
            return True

        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_product_sales_statistics():
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT
                    p.id,
                    p.name,
                    c.name as category_name,
                    COUNT(DISTINCT sd.sale_id) as total_sales,
                    SUM(sd.quantity) as total_quantity,
                    SUM(sd.total_price) as total_revenue
                FROM products p
                JOIN categories c ON p.category_id = c.id
                JOIN sale_details sd ON p.id = sd.product_id
                JOIN sales s ON sd.sale_id = s.id
                WHERE s.status = 'completed'
                GROUP BY p.id, p.name, c.name
                ORDER BY total_revenue DESC
            """)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_sales_by_period(period_type='day', start_date=None, end_date=None):
        conn, cur = get_connection()
        try:
            query = """
                SELECT
                    DATE_TRUNC(%s, sale_date) as period,
                    COUNT(*) as total_sales,
                    SUM(total_amount) as total_revenue
                FROM sales
                WHERE status = 'completed'
            """
            params = [period_type]

            if start_date:
                query += " AND sale_date >= %s"
                params.append(start_date)
            if end_date:
                query += " AND sale_date <= %s"
                params.append(end_date)

            query += " GROUP BY DATE_TRUNC(%s, sale_date) ORDER BY period"
            params.append(period_type)

            cur.execute(query, params)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

