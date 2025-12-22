from src.models.employee import Employee
from src.models.customer import Customer
from src.models.product import Product
from datetime import date, timedelta

def populate_sample_data():
    """
    Veritabanına örnek veriler ekler.
    """
    print("→ Örnek veriler ekleniyor...")

    # Çalışanlar (Admin ve Kasiyer)
    try:
        Employee.create_cashier(
            name='Yönetici Admin', username='admin', password='admin123',
            position='Admin', salary=15000.00, hire_date=date(2023, 1, 1)
        )
        print("✓ Admin kullanıcısı oluşturuldu.")
    except Exception as e:
        print(f"⚠ Admin kullanıcısı oluşturulurken hata: {e}")

    try:
        Employee.create_cashier(
            name='Ayşe Yılmaz', username='ayse', password='ayse123',
            position='Kasiyer', salary=8000.00, hire_date=date(2023, 3, 15)
        )
        print("✓ Ayşe Yılmaz (Kasiyer) oluşturuldu.")
    except Exception as e:
        print(f"⚠ Ayşe Yılmaz (Kasiyer) oluşturulurken hata: {e}")
    
    try:
        Employee.create_cashier(
            name='Mehmet Demir', username='mehmet', password='mehmet123',
            position='Kasiyer', salary=7500.00, hire_date=date(2023, 2, 1)
        )
        print("✓ Mehmet Demir (Kasiyer) oluşturuldu.")
    except Exception as e:
        print(f"⚠ Mehmet Demir (Kasiyer) oluşturulurken hata: {e}")

    # Müşteriler
    try:
        Customer.create(name='Ali Can', phone='5551112233', email='ali.can@example.com', address='İstanbul', tax_number='1234567890')
        Customer.create(name='Zeynep Kaya', phone='5554445566', email='zeynep.kaya@example.com', address='Ankara', tax_number='0987654321')
        print("✓ Örnek müşteriler eklendi.")
    except Exception as e:
        print(f"⚠ Örnek müşteriler eklenirken hata: {e}")

    # Kategoriler ve Ürünler
    try:
        # Kategori oluştur (eğer yoksa)
        Product.create_category(name='Elektronik', description='Elektronik ürünler')
        Product.create_category(name='Gıda', description='Gıda ürünleri')
        Product.create_category(name='İçecek', description='İçecekler')
        print("✓ Örnek kategoriler eklendi.")
    except Exception as e:
        print(f"⚠ Örnek kategoriler eklenirken hata: {e}")
    
    # Ürünleri oluştur
    try:
        Product.create(
            code='EL001', name='Laptop', description='Dizüstü bilgisayar',
            unit_price=12000.00, stock_quantity=10, min_stock_level=2,
            category='Elektronik', expiry_date=None
        )
        Product.create(
            code='GD001', name='Süt', description='Günlük süt 1L',
            unit_price=25.50, stock_quantity=50, min_stock_level=10,
            category='Gıda', expiry_date=date.today() + timedelta(days=7)
        )
        Product.create(
            code='IC001', name='Maden Suyu', description='Doğal maden suyu',
            unit_price=5.00, stock_quantity=100, min_stock_level=20,
            category='İçecek', expiry_date=None
        )
        print("✓ Örnek ürünler eklendi.")
    except Exception as e:
        print(f"⚠ Örnek ürünler eklenirken hata: {e}")

    print("✓ Örnek veri ekleme tamamlandı.")






