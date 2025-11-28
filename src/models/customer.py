from datetime import datetime
from src.config.database import get_connection

class Customer:
    def __init__(self, id=None, name=None, phone=None, email=None, address=None, tax_number=None):
        self.id = id
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
        self.tax_number = tax_number
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    @staticmethod
    def create(name, phone=None, email=None, address=None, tax_number=None,
               customer_type=None, discount_rate=None):
        if not name or not name.strip():
            raise ValueError("Müşteri adı boş olamaz")

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("""
                INSERT INTO customers (name, phone, email, address, tax_number, customer_type, discount_rate)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (name.strip(), phone or None, email or None, address or None,
                  tax_number or None, customer_type or None, discount_rate or None))
            result = cur.fetchone()
            if not result:
                raise Exception("Müşteri oluşturulamadı")
            customer_id = result[0] if isinstance(result, dict) else result[0]
            conn.commit()
            return customer_id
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
            cur.execute("SELECT * FROM customers ORDER BY name")
            result = cur.fetchall()
            return result or []
        except Exception as e:
            raise Exception(f"Müşteriler yüklenirken hata: {str(e)}")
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
    def get_by_id(customer_id):
        if not customer_id:
            return None

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("SELECT * FROM customers WHERE id = %s", (customer_id,))
            return cur.fetchone()
        except Exception as e:
            raise Exception(f"Müşteri bilgisi alınırken hata: {str(e)}")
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
    def update(customer_id, name, phone=None, email=None, address=None, tax_number=None):
        if not customer_id:
            raise ValueError("Müşteri ID boş olamaz")
        if not name or not name.strip():
            raise ValueError("Müşteri adı boş olamaz")

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("""
                UPDATE customers
                SET name = %s, phone = %s, email = %s, address = %s, tax_number = %s
                WHERE id = %s
            """, (name.strip(), phone or None, email or None, address or None, tax_number or None, customer_id))
            if cur.rowcount == 0:
                raise Exception("Güncellenecek müşteri bulunamadı")
            conn.commit()
            return True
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
    def delete(customer_id):
        if not customer_id:
            raise ValueError("Müşteri ID boş olamaz")

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("DELETE FROM customers WHERE id = %s", (customer_id,))
            if cur.rowcount == 0:
                raise Exception("Silinecek müşteri bulunamadı")
            conn.commit()
            return True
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
    def search(query):
        if not query or not query.strip():
            return Customer.get_all()

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            search_term = f'%{query.strip()}%'
            cur.execute("""
                SELECT * FROM customers
                WHERE name ILIKE %s OR phone ILIKE %s OR email ILIKE %s
                ORDER BY name
            """, (search_term, search_term, search_term))
            result = cur.fetchall()
            return result or []
        except Exception as e:
            raise Exception(f"Müşteri arama hatası: {str(e)}")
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
