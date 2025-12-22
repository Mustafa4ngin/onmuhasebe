# Ön Muhasebe Sistemi

Bu proje, Python ve PyQt5 kullanılarak geliştirilmiş basit bir ön muhasebe sistemidir. PostgreSQL veritabanı ile çalışır.

## Gereksinimler

Programı çalıştırmak için aşağıdaki gereksinimlere sahip olmanız gerekir:

1.  **Python 3.8+**: Python'ın yüklü olduğundan emin olun.
2.  **PostgreSQL Veritabanı**: Yerel veya uzak bir PostgreSQL sunucusu kurulu ve çalışır durumda olmalıdır.
3.  **Gereksinimler Dosyası**: `requirements.txt` dosyasındaki tüm Python kütüphaneleri yüklü olmalıdır.

## Kurulum ve Çalıştırma

### 1. PostgreSQL Veritabanı Kurulumu

Eğer PostgreSQL kurulu değilse, işletim sisteminize uygun şekilde kurun. Örneğin, Ubuntu'da:

```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 2. Sanal Ortam Oluşturma ve Bağımlılıkları Yükleme

Proje dizinine gidin ve bir sanal ortam oluşturun:

```bash
python3 -m venv venv
```

Sanal ortamı etkinleştirin:

**Linux/macOS:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
vvenv\Scripts\activate
```

Gerekli Python kütüphanelerini yükleyin:

```bash
pip install -r requirements.txt
```

### 3. Veritabanı Yapılandırması

`src/config/database.py` dosyasını açın ve veritabanı bağlantı bilgilerinizi düzenleyin. Veya proje dizininde `.env` dosyası oluşturarak aşağıdaki bilgileri sağlayın:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=onmuhasebe
DB_USER=postgres
DB_PASSWORD=your_password
```

### 4. Veritabanını ve Şemayı Oluşturma

Sanal ortam etkinken, projenin CLI aracını kullanarak veritabanını oluşturun ve şemayı kurun:

```bash
python src/cli.py setup
```

Bu komut:
- PostgreSQL bağlantısını kontrol eder.
- `onmuhasebe` adında bir veritabanı oluşturur (eğer yoksa).
- Veritabanı şemasını (`tables.sql`, `triggers.sql`, `procedures.sql` dosyalarını kullanarak) oluşturur.

### 5. Varsayılan Kasiyerleri Oluşturma (İsteğe Bağlı)

Varsayılan kasiyerleri oluşturmak için:

```bash
python src/cli.py cashiers create-default
```

### 6. Programı Çalıştırma

Tüm kurulum adımları tamamlandıktan sonra, programı çalıştırmak için:

```bash
python src/cli.py run
```

### Diğer CLI Komutları

*   **Veritabanı bağlantısını ve şema durumunu kontrol etme:**
    ```bash
    python src/cli.py database check
    ```
*   **Stored procedure'ları yeniden yükleme:**
    ```bash
    python src/cli.py database reload-procedures
    ```
*   **Özel bir kasiyer oluşturma:**
    ```bash
    python src/cli.py cashiers create -u <kullanici_adi> -p <sifre> --name "<isim>" --phone "<telefon>" --email "<eposta>" --address "<adres>" --position "<pozisyon>" --salary <maaş>
    ```

## Proje Yapısı

```
.
├── assets/                  # Uygulama ikonları
├── src/                     # Python kaynak kodları
│   ├── cli.py               # Komut satırı arayüzü (CLI)
│   ├── config/              # Yapılandırma dosyaları
│   │   └── database.py      # Veritabanı bağlantı ayarları
│   ├── database/            # Veritabanı scriptleri
│   │   ├── procedures.sql   # Stored procedure'lar
│   │   ├── tables.sql       # Veritabanı tabloları ve view'lar
│   │   └── triggers.sql     # Veritabanı trigger'ları
│   ├── main.py              # (Kaldırıldı veya kullanılmıyor)
│   ├── models/              # Veritabanı modelleri
│   │   ├── customer.py
│   │   ├── employee.py
│   │   ├── payment.py
│   │   ├── product.py
│   │   └── sale.py
│   ├── ui/                  # Kullanıcı arayüzü (PyQt5)
│   │   ├── category_window.py
│   │   ├── customer_window.py
│   │   ├── employee_window.py
│   │   ├── login_window.py
│   │   ├── main_window.py
│   │   ├── product_window.py
│   │   ├── sale_window.py
│   │   └── statistics_window.py
│   └── utils/               # Yardımcı fonksiyonlar ve araçlar
│       ├── cashier_setup.py
│       ├── database_setup.py
│       └── password_utils.py
├── requirements.txt         # Python bağımlılıkları
├── venv/                    # Sanal ortam (opsiyonel)
└── README.md                # Bu dosya
```