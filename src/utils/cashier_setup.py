"""
Kasiyer kurulum fonksiyonları
"""
from datetime import date
from src.models.employee import Employee
from src.config.database import test_connection


# Varsayılan kasiyerler
DEFAULT_CASHIERS = [
    {
        'name': 'Gülse',
        'phone': '',
        'email': '',
        'address': '',
        'position': 'Kasiyer',
        'salary': 0,
        'hire_date': date.today(),
        'username': 'gülse',
        'password': 'birgulse'
    },
    {
        'name': 'Mustafa',
        'phone': '',
        'email': '',
        'address': '',
        'position': 'Kasiyer',
        'salary': 0,
        'hire_date': date.today(),
        'username': 'mustafa',
        'password': 'mustafa'
    }
]


def create_default_cashiers():
    """Varsayılan kasiyerleri oluştur"""
    if not test_connection():
        return False, "Veritabanına bağlanılamıyor!"

    results = []
    for cashier in DEFAULT_CASHIERS:
        try:
            cashier_id = Employee.create_cashier(
                name=cashier['name'],
                username=cashier['username'],
                password=cashier['password'],
                phone=cashier['phone'] or None,
                email=cashier['email'] or None,
                address=cashier['address'] or None,
                position=cashier['position'],
                salary=cashier['salary'],
                hire_date=cashier['hire_date']
            )
            results.append((cashier['name'], True, cashier_id, None))
        except Exception as e:
            error_msg = str(e)
            if 'kullanılıyor' in error_msg.lower():
                results.append((cashier['name'], False, None, "Kullanıcı adı zaten mevcut"))
            else:
                results.append((cashier['name'], False, None, error_msg))

    return results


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

