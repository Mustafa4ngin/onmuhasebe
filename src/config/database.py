import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import DictCursor
from pathlib import Path # Yeni eklendi
import sys # Yeni eklendi

# Proje root'unu path'e ekle (yeni)
PROJECT_ROOT = Path(__file__).parent # src/config/database.py'nin bulunduğu dizin

# .env dosyasını yükle
load_dotenv(PROJECT_ROOT / '.env')

# Veritabanı yapılandırma bilgileri
DB_CONFIG = {
    'dbname': os.getenv('DB_NAME', 'onmuhasebe'),
    'user': os.getenv('DB_USER', 'onmuhasebe'),
    'password': os.getenv('DB_PASSWORD'),  # .env dosyasından alınmalı
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432')
}

def get_connection():
    """
    Veritabanı bağlantısı oluşturur ve bağlantı ile cursor nesnesini döndürür.
    Hata durumunda uygun hata mesajı ile birlikte exception fırlatır.
    """
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.set_session(autocommit=False)
        return conn, conn.cursor(cursor_factory=DictCursor)
    except psycopg2.OperationalError as e:
        if conn:
            try:
                conn.close()
            except:
                pass
        raise Exception(f"Veritabanı bağlantı hatası: Veritabanına bağlanılamıyor. Lütfen PostgreSQL servisinin çalıştığından emin olun. ({str(e)})")
    except psycopg2.Error as e:
        if conn:
            try:
                conn.close()
            except:
                pass
        raise Exception(f"Veritabanı hatası: {str(e)}")
    except Exception as e:
        if conn:
            try:
                conn.close()
            except:
                pass
        raise Exception(f"Beklenmeyen hata: {str(e)}")

def test_connection():
    """
    Veritabanı bağlantısını test eder.
    Bağlantı başarılıysa True, değilse False döndürür.
    """
    try:
        conn, cur = get_connection()
        cur.execute("SELECT 1")
        cur.close()
        conn.close()
        return True
    except Exception:
        return False
