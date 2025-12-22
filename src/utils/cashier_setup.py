"""
Kasiyer kurulum fonksiyonları
"""
from datetime import date
from src.models.employee import Employee
from src.config.database import test_connection



def create_custom_cashier(name, username, password, phone=None, email=None,
                          address=None, position='Kasiyer', salary=None):
    """Özel kasiyer oluştur"""
    if not test_connection():
        return False, "Veritabanına bağlanılamıyor!"

    try:
        cashier_id = Employee.create_cashier(
            name=name,
            username=username,
            password=password,
            phone=phone,
            email=email,
            address=address,
            position=position,
            salary=salary,
            hire_date=date.today()
        )
        return True, cashier_id
    except Exception as e:
        return False, str(e)

