from datetime import datetime
from src.config.database import get_connection

class Payment:
    def __init__(self, id=None, sale_id=None, amount=0, payment_date=None,
                 payment_method=None, reference_number=None, notes=None):
        self.id = id
        self.sale_id = sale_id
        self.amount = amount
        self.payment_date = payment_date or datetime.now()
        self.payment_method = payment_method
        self.reference_number = reference_number
        self.notes = notes
        self.created_at = datetime.now()

    @staticmethod
    def create(sale_id, amount, payment_method='cash', reference_number=None, notes=None):
        conn, cur = get_connection()
        try:
            cur.execute("""
                INSERT INTO payments
                (sale_id, amount, payment_method, reference_number, notes)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """, (sale_id, amount, payment_method, reference_number, notes))
            result = cur.fetchone()
            if not result:
                raise Exception("Ödeme oluşturulamadı")
            payment_id = result['id'] if isinstance(result, dict) else result[0]
            conn.commit()
            return payment_id
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_all():
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT p.*, s.total_amount as sale_total, c.name as customer_name
                FROM payments p
                JOIN sales s ON p.sale_id = s.id
                LEFT JOIN customers c ON s.customer_id = c.id
                ORDER BY p.payment_date DESC
            """)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_by_sale_id(sale_id):
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT * FROM payments
                WHERE sale_id = %s
                ORDER BY payment_date DESC
            """, (sale_id,))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_daily_payments(date=None):
        conn, cur = get_connection()
        try:
            date = date or datetime.now().date()
            cur.execute("""
                SELECT p.*, s.total_amount as sale_total, c.name as customer_name
                FROM payments p
                JOIN sales s ON p.sale_id = s.id
                LEFT JOIN customers c ON s.customer_id = c.id
                WHERE DATE(p.payment_date) = %s
                ORDER BY p.payment_date DESC
            """, (date,))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_payment_summary(start_date=None, end_date=None):
        conn, cur = get_connection()
        try:
            query = """
                SELECT
                    payment_method,
                    COUNT(*) as count,
                    SUM(amount) as total_amount
                FROM payments
                WHERE 1=1
            """
            params = []

            if start_date:
                query += " AND payment_date >= %s"
                params.append(start_date)
            if end_date:
                query += " AND payment_date <= %s"
                params.append(end_date)

            query += " GROUP BY payment_method ORDER BY total_amount DESC"

            cur.execute(query, params)
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()
