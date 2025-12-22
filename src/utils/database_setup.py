"""
Veritabanı kurulum ve yönetim fonksiyonları
"""
import os
import subprocess
from pathlib import Path
from dotenv import load_dotenv
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Proje root dizini
PROJECT_ROOT = Path(__file__).parent.parent.parent

# .env dosyasını yükle
env_path = PROJECT_ROOT / '.env'
if env_path.exists():
    load_dotenv(env_path)

# Veritabanı yapılandırma
DB_CONFIG = {
    'dbname': os.getenv('DB_NAME', 'onmuhasebe'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', '865986'),
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432')
}


def check_postgresql():
    """PostgreSQL'in kurulu ve çalışır durumda olduğunu kontrol et"""
    try:
        result = subprocess.run(
            ['psql', '--version'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            return True, result.stdout.strip()
        return False, None
    except FileNotFoundError:
        return False, None


def create_database():
    """Veritabanını oluştur"""
    try:
        # postgres veritabanına bağlan
        conn = psycopg2.connect(
            dbname='postgres',
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port']
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()

        # Veritabanı var mı kontrol et
        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (DB_CONFIG['dbname'],)
        )
        exists = cur.fetchone()

        if not exists:
            cur.execute(f'CREATE DATABASE {DB_CONFIG["dbname"]}')
            cur.close()
            conn.close()
            return True, "Veritabanı oluşturuldu"
        else:
            cur.close()
            conn.close()
            return True, "Veritabanı zaten mevcut"
    except psycopg2.Error as e:
        return False, f"Veritabanı oluşturma hatası: {str(e)}"


def check_database_exists():
    """Veritabanının var olup olmadığını kontrol et"""
    try:
        conn = psycopg2.connect(
            dbname='postgres',
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port']
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()

        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (DB_CONFIG['dbname'],)
        )
        exists = cur.fetchone() is not None

        cur.close()
        conn.close()
        return exists
    except psycopg2.Error:
        return False


def check_schema_exists():
    """Veritabanı şemasının var olup olmadığını kontrol et"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables
                WHERE table_name = 'customers'
            )
        """)
        exists = cur.fetchone()[0]

        cur.close()
        conn.close()
        return exists
    except psycopg2.Error:
        return False


def load_sql_file(sql_file_path):
    """SQL dosyasını yükle ve çalıştır"""
    try:
        # psql komutu için ortam değişkenlerini hazırla
        env = os.environ.copy()
        env['PGHOST'] = DB_CONFIG['host']
        env['PGPORT'] = DB_CONFIG['port']
        env['PGUSER'] = DB_CONFIG['user']
        env['PGPASSWORD'] = DB_CONFIG['password']
        env['PGDATABASE'] = DB_CONFIG['dbname']

        result = subprocess.run(
            ['psql', '-f', str(sql_file_path)],
            env=env,
            capture_output=True,
            text=True,
            check=True # Hata durumunda exception fırlat
        )

        if result.returncode == 0:
            return True, None
        else:
            return False, result.stderr.strip()
    except subprocess.CalledProcessError as e:
        return False, f"SQL yükleme hatası (psql): {e.stderr.strip()}"
    except FileNotFoundError:
        return False, f"SQL dosyası bulunamadı: {sql_file_path}"
    except Exception as e:
        return False, f"Beklenmedik bir hata oluştu: {str(e)}"


def setup_database_schema():
    """Veritabanı şemasını kur (tablolar, trigger'lar, procedure'lar)"""
    results = []

    # Extension
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        cur.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")
        cur.close()
        conn.close()
        results.append(("pgcrypto extension", True, None))
    except Exception as e:
        results.append(("pgcrypto extension", False, str(e)))

    # SQL dosyalarını yükle
    sql_files = [
        ('tables.sql', PROJECT_ROOT / 'src' / 'database' / 'tables.sql'),
        ('triggers.sql', PROJECT_ROOT / 'src' / 'database' / 'triggers.sql'),
        ('procedures.sql', PROJECT_ROOT / 'src' / 'database' / 'procedures.sql'),
    ]

    for name, file_path in sql_files:
        if file_path.exists():
            success, error = load_sql_file(file_path)
            results.append((name, success, error))
        else:
            results.append((name, False, f"Dosya bulunamadı: {file_path}"))

    # employee_id kolonunu ekle (eğer yoksa)
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        cur.execute("""
            ALTER TABLE sales
            ADD COLUMN IF NOT EXISTS employee_id INTEGER REFERENCES employees(id);
        """)
        cur.close()
        conn.close()
        results.append(("employee_id column", True, None))
    except Exception as e:
        results.append(("employee_id column", False, str(e)))

    return results


def reload_procedures():
    """Stored procedures'ı yeniden yükle"""
    procedures_file = PROJECT_ROOT / 'src' / 'database' / 'procedures.sql'

    if not procedures_file.exists():
        return False, f"procedures.sql dosyası bulunamadı: {procedures_file}"

    # Önce extension'ı etkinleştir
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cur = conn.cursor()
        cur.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto;")
        cur.close()
        conn.close()
    except Exception as e:
        return False, f"pgcrypto extension hatası: {str(e)}"

    # Procedures'ı yükle
    success, error = load_sql_file(procedures_file)
    if success:
        return True, "Stored procedures başarıyla yüklendi"
    else:
        return False, error

