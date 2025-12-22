from datetime import datetime
from src.config.database import get_connection

class Employee:
    def __init__(self, id=None, name=None, phone=None, email=None, address=None,
                 position=None, salary=None, hire_date=None):
        self.id = id
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
        self.position = position
        self.salary = salary
        self.hire_date = hire_date or datetime.now().date()
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    @staticmethod
    def create(name, phone=None, email=None, address=None, position=None,
              salary=None, hire_date=None):
        if not name or not name.strip():
            raise ValueError("Çalışan adı boş olamaz")

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("""
                INSERT INTO employees
                (name, phone, email, address, position, salary, hire_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (name.strip(), phone or None, email or None, address or None,
                 position or None, salary, hire_date or datetime.now().date()))
            result = cur.fetchone()
            if not result:
                raise Exception("Çalışan oluşturulamadı")
            employee_id = result[0] if isinstance(result, dict) else result[0]
            conn.commit()
            return employee_id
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
            cur.execute("SELECT * FROM employees ORDER BY name")
            result = cur.fetchall()
            return result or []
        except Exception as e:
            raise Exception(f"Çalışanlar yüklenirken hata: {str(e)}")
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
    def get_by_id(employee_id):
        if not employee_id:
            return None

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("SELECT * FROM employees WHERE id = %s", (employee_id,))
            return cur.fetchone()
        except Exception as e:
            raise Exception(f"Çalışan bilgisi alınırken hata: {str(e)}")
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
    def update(employee_id, name, phone=None, email=None, address=None,
               position=None, salary=None, hire_date=None, password=None):
        if not employee_id:
            raise ValueError("Çalışan ID boş olamaz")
        if not name or not name.strip():
            raise ValueError("Çalışan adı boş olamaz")

        conn, cur = None, None
        try:
            conn, cur = get_connection()

            # Eğer şifre güncellenecekse
            if password:
                # Çalışanın bir kasiyer olup olmadığını kontrol et
                cur.execute("SELECT username FROM employees WHERE id = %s", (employee_id,))
                employee_data = cur.fetchone()
                if employee_data and employee_data.get('username'):
                    # Admin şifresini sormadan direkt şifreyi sıfırlıyoruz.
                    # Bu, EmployeeDialog içindeki şifre kutucuğundan yapılan güncellemeler için.
                    Employee.reset_password(employee_id, password)
                else:
                    # Kasiyer değilse şifre güncellemeyi engelle veya hata ver
                    raise Exception("Sadece kasiyer çalışanların şifresi güncellenebilir.")

            cur.execute("""
                UPDATE employees
                SET name = %s, phone = %s, email = %s, address = %s,
                    position = %s, salary = %s, hire_date = %s
                WHERE id = %s
            """, (name.strip(), phone or None, email or None, address or None,
                 position or None, salary, hire_date, employee_id))
            if cur.rowcount == 0:
                raise Exception("Güncellenecek çalışan bulunamadı")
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
    def update_employee_details(employee_id, name, phone=None, email=None, address=None,
              position=None, salary=None, hire_date=None):
        if not employee_id:
            raise ValueError("Çalışan ID boş olamaz")
        if not name or not name.strip():
            raise ValueError("Çalışan adı boş olamaz")

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("""
                UPDATE employees
                SET name = %s, phone = %s, email = %s, address = %s,
                    position = %s, salary = %s, hire_date = %s
                WHERE id = %s
            """, (name.strip(), phone or None, email or None, address or None,
                 position or None, salary, hire_date, employee_id))
            if cur.rowcount == 0:
                raise Exception("Güncellenecek çalışan bulunamadı")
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
    def delete(employee_id):
        if not employee_id:
            raise ValueError("Çalışan ID boş olamaz")

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("DELETE FROM employees WHERE id = %s", (employee_id,))
            if cur.rowcount == 0:
                raise Exception("Silinecek çalışan bulunamadı")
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
            return Employee.get_all()

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            search_term = f'%{query.strip()}%'
            cur.execute("""
                SELECT * FROM employees
                WHERE name ILIKE %s OR phone ILIKE %s OR email ILIKE %s OR position ILIKE %s
                ORDER BY name
            """, (search_term, search_term, search_term, search_term))
            result = cur.fetchall()
            return result or []
        except Exception as e:
            raise Exception(f"Çalışan arama hatası: {str(e)}")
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
    def get_by_position(position):
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT * FROM employees
                WHERE LOWER(position) = LOWER(%s)
                ORDER BY name
            """, (position,))
            return cur.fetchall()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def authenticate(username, password):
        """
        Kasiyer giriş doğrulama - stored procedure kullanır
        """
        if not username or not username.strip():
            return {'success': False, 'message': 'Kullanıcı adı boş olamaz'}
        if not password:
            return {'success': False, 'message': 'Şifre boş olamaz'}

        conn, cur = None, None
        try:
            conn, cur = get_connection()
            cur.execute("""
                SELECT * FROM authenticate_cashier(%s, %s)
            """, (username.strip(), password))
            result = cur.fetchone()
            if result:
                is_authenticated = result.get('is_authenticated') if isinstance(result, dict) else result[4] # Index changed
                if is_authenticated:
                    employee_id = result.get('employee_id') if isinstance(result, dict) else result[0]
                    employee_name = result.get('employee_name') if isinstance(result, dict) else result[1]
                    position = result.get('employee_position') if isinstance(result, dict) else result[2]
                    role = result.get('employee_role') if isinstance(result, dict) else result[3] # New line for role
                    return {
                        'success': True,
                        'employee_id': employee_id,
                        'name': employee_name,
                        'position': position,
                        'role': role # Add role to the returned dictionary
                    }
            return {'success': False, 'message': 'Kullanıcı adı veya şifre hatalı'}
        except Exception as e:
            return {'success': False, 'message': f'Giriş hatası: {str(e)}'}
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
    def create_cashier(name, username, password, phone=None, email=None,
                       address=None, position='Kasiyer', salary=None, hire_date=None):
        """
        Kasiyer oluşturma - stored procedure kullanır
        """
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT create_cashier(%s, %s, %s, %s, %s, %s, %s, %s, %s) as employee_id
            """, (name, username, password, phone, email, address,
                  position, salary, hire_date or datetime.now().date()))
            employee_id = cur.fetchone()['employee_id']
            conn.commit()
            return employee_id
        except Exception as e:
            conn.rollback()
            raise Exception(f"Kasiyer oluşturulurken hata: {str(e)}")
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def update_password(employee_id, old_password, new_password):
        """
        Kasiyer şifre güncelleme - stored procedure kullanır
        """
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT update_cashier_password(%s, %s, %s) as success
            """, (employee_id, old_password, new_password))
            result = cur.fetchone()
            conn.commit()
            return result['success']
        except Exception as e:
            conn.rollback()
            raise Exception(f"Şifre güncellenirken hata: {str(e)}")
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def reset_password(employee_id, new_password):
        """
        Admin tarafından şifre sıfırlama - stored procedure kullanır
        """
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT reset_cashier_password(%s, %s) as success
            """, (employee_id, new_password))
            result = cur.fetchone()
            conn.commit()
            return result['success']
        except Exception as e:
            conn.rollback()
            raise Exception(f"Şifre sıfırlanırken hata: {str(e)}")
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def update_status(employee_id, is_active):
        """
        Kasiyer aktiflik durumu güncelleme - stored procedure kullanır
        """
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT update_cashier_status(%s, %s) as success
            """, (employee_id, is_active))
            result = cur.fetchone()
            conn.commit()
            return result['success']
        except Exception as e:
            conn.rollback()
            raise Exception(f"Durum güncellenirken hata: {str(e)}")
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def get_by_username(username):
        """
        Kullanıcı adına göre çalışan getir
        """
        conn, cur = get_connection()
        try:
            cur.execute("""
                SELECT * FROM employees WHERE username = %s
            """, (username,))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    @staticmethod
    def is_admin(role):
        return role and role.lower() == 'admin'
