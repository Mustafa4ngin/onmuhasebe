# Ön Muhasebe Programı

Modern ve kullanıcı dostu bir ön muhasebe yönetim sistemi. PyQt5 ile geliştirilmiş GUI ve PostgreSQL veritabanı kullanır.

## 🚀 Hızlı Başlangıç

### Kurulum

   ```bash
# Kurulum scriptini çalıştır
   ./setup.sh
   ```

Kurulum scripti şunları yapar:
- Python3 ve PostgreSQL kontrolü
- Virtual environment oluşturma
- Gerekli paketleri kurma
- Veritabanı oluşturma ve şema kurulumu

### Çalıştırma

   ```bash
# Programı çalıştır
   ./run.sh
   ```

## 📋 Özellikler

- **Müşteri Yönetimi**: Müşteri ekleme, düzenleme, silme ve arama
- **Ürün Yönetimi**: Ürün ve kategori yönetimi, stok takibi
- **Satış İşlemleri**: Satış oluşturma, ödeme takibi, borç yönetimi
- **Kasiyer Yönetimi**: Kasiyer ekleme, yetkilendirme, şifre yönetimi
- **Raporlama**: Satış istatistikleri, stok raporları, borç takibi
- **Güvenlik**: Şifre hashleme, stored procedures ile güvenli veritabanı işlemleri

## 🛠️ CLI Yönetim Aracı

Proje artık modüler bir CLI yönetim aracı ile yönetiliyor. Tüm yönetim işlemleri tek bir yerden yapılabilir:

### Kurulum

```bash
python3 src/cli.py setup
```

### Kasiyer Yönetimi

```bash
# Varsayılan kasiyerleri oluştur (Gülse ve Mustafa)
python3 src/cli.py cashiers create-default

# Yeni kasiyer oluştur
python3 src/cli.py cashiers create -u admin -p pass123 --name "Admin User"
```

### Veritabanı Yönetimi

```bash
# Stored procedures'ı yeniden yükle
python3 src/cli.py database reload-procedures

# Veritabanı durumunu kontrol et
python3 src/cli.py database check

# Mevcut şifreleri yeni SHA256 formatına güncelle (eski salt'lı şifreler için)
python3 src/cli.py database update-passwords
```

### Programı Çalıştır

```bash
python3 src/cli.py run
```

## 📁 Proje Yapısı

```
ÖnMuhasebeProgramı/
├── src/
│   ├── cli.py              # CLI yönetim aracı
│   ├── main.py              # Ana uygulama giriş noktası
│   ├── config/
│   │   └── database.py      # Veritabanı bağlantı yönetimi
│   ├── models/              # Veri modelleri
│   │   ├── customer.py
│   │   ├── employee.py
│   │   ├── product.py
│   │   ├── sale.py
│   │   └── payment.py
│   ├── ui/                  # PyQt5 GUI pencereleri
│   │   ├── main_window.py
│   │   ├── login_window.py
│   │   ├── customer_window.py
│   │   ├── product_window.py
│   │   └── ...
│   ├── utils/               # Yardımcı fonksiyonlar
│   │   ├── database_setup.py
│   │   └── cashier_setup.py
│   └── database/             # SQL dosyaları
│       ├── tables.sql
│       ├── triggers.sql
│       └── procedures.sql
├── assets/                   # İkonlar ve görseller
├── requirements.txt          # Python bağımlılıkları
├── setup.sh                  # Kurulum scripti
└── run.sh                    # Çalıştırma scripti
```

## ⚙️ Yapılandırma

Veritabanı ayarları `.env` dosyasında yapılır:

```env
DB_NAME=onmuhasebe
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

## 📦 Bağımlılıklar

- Python 3.8+
- PostgreSQL 12+
- PyQt5
- psycopg2-binary
- python-dotenv
- numpy
- opencv-python-headless
- pyzbar

## 🔧 Geliştirme

### Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Veritabanı Kurulumu

```bash
# Veritabanını oluştur ve şemayı yükle
python3 src/cli.py setup
```

## 📝 Notlar

- Tüm veritabanı işlemleri stored procedures ile yapılır (güvenlik)
- Şifreler bcrypt ile hashlenir
- Stok güncellemeleri otomatik trigger'lar ile yapılır
- Gıda kategorisindeki ürünler için son kullanma tarihi zorunludur

## 🐛 Sorun Giderme

### Veritabanı Bağlantı Hatası

```bash
# Veritabanı durumunu kontrol et
python3 src/cli.py database check

# PostgreSQL servisini başlat
sudo systemctl start postgresql
```

### Stored Procedures Hatası

```bash
# Procedures'ı yeniden yükle
python3 src/cli.py database reload-procedures
```

## 📄 Lisans

Bu proje özel kullanım içindir.

