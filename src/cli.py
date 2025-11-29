#!/usr/bin/env python3
"""
Ön Muhasebe Programı - CLI Yönetim Aracı
Tüm yönetim işlemlerini tek bir yerden yönetir
"""
import sys
import os
import argparse
from pathlib import Path

# Qt plugin path'ini en başta ayarla (Linux için)
if os.name != 'nt':  # Windows değilse
    # Önce venv'deki PyQt5'i kontrol et
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    project_root = Path(__file__).parent.parent.parent
    venv_qt_plugin_dir = project_root / 'venv' / 'lib' / f'python{python_version}' / 'site-packages' / 'PyQt5' / 'Qt5' / 'plugins'
    
    if venv_qt_plugin_dir.exists():
        # Venv'deki PyQt5'i kullan
        qt_plugin_dir_abs = venv_qt_plugin_dir.resolve()
        os.environ['QT_PLUGIN_PATH'] = str(qt_plugin_dir_abs)
        os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(qt_plugin_dir_abs / 'platforms')
        os.environ['QT_QPA_PLATFORM'] = 'xcb'
    else:
        # Sistem PyQt5'ini kullan
        try:
            import PyQt5
            pyqt5_path = Path(PyQt5.__file__).parent
            qt_plugin_dir = pyqt5_path / 'Qt5' / 'plugins'
            if qt_plugin_dir.exists():
                qt_plugin_dir_abs = qt_plugin_dir.resolve()
                os.environ['QT_PLUGIN_PATH'] = str(qt_plugin_dir_abs)
                os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = str(qt_plugin_dir_abs / 'platforms')
                os.environ['QT_QPA_PLATFORM'] = 'xcb'
        except ImportError:
            pass

# Proje root'unu path'e ekle
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.utils.database_setup import (
    check_postgresql, create_database, check_database_exists,
    check_schema_exists, setup_database_schema, reload_procedures
)
from src.utils.cashier_setup import create_default_cashiers, create_custom_cashier
from src.config.database import test_connection


def cmd_setup(args):
    """Kurulum komutu"""
    print("=" * 50)
    print("Ön Muhasebe Programı - Kurulum")
    print("=" * 50)
    print()

    # PostgreSQL kontrolü
    pg_ok, pg_version = check_postgresql()
    if not pg_ok:
        print("❌ PostgreSQL bulunamadı!")
        print("Lütfen PostgreSQL kurun: sudo apt-get install postgresql postgresql-contrib")
        return 1
    print(f"✓ PostgreSQL bulundu: {pg_version}")

    # Veritabanı oluştur
    print("\n→ Veritabanı kontrol ediliyor...")
    if not check_database_exists():
        success, message = create_database()
        if success:
            print(f"✓ {message}")
        else:
            print(f"❌ {message}")
            return 1
    else:
        print("✓ Veritabanı zaten mevcut")

    # Şema kontrolü ve kurulumu
    print("\n→ Veritabanı şeması kontrol ediliyor...")
    if not check_schema_exists():
        print("→ Veritabanı şeması oluşturuluyor...")
        results = setup_database_schema()
        for name, success, error in results:
            if success:
                print(f"  ✓ {name}")
            else:
                print(f"  ❌ {name}: {error}")
                if error:
                    return 1
        print("✓ Veritabanı şeması oluşturuldu")
    else:
        print("✓ Veritabanı şeması zaten mevcut")

    print("\n" + "=" * 50)
    print("✓ Kurulum tamamlandı!")
    print("=" * 50)
    return 0


def cmd_cashiers(args):
    """Kasiyer yönetimi komutu"""
    if args.action == 'create-default':
        print("→ Varsayılan kasiyerler oluşturuluyor...")
        results = create_default_cashiers()

        if isinstance(results, tuple) and not results[0]:
            print(f"❌ {results[1]}")
            return 1

        for name, success, cashier_id, error in results:
            if success:
                print(f"✓ {name} kasiyeri oluşturuldu (ID: {cashier_id})")
            else:
                print(f"⚠ {name}: {error}")

        print("\n✓ Kasiyerler hazır!")
        return 0

    elif args.action == 'create':
        if not args.username or not args.password:
            print("❌ Kullanıcı adı ve şifre gereklidir!")
            return 1

        success, result = create_custom_cashier(
            name=args.name or args.username,
            username=args.username,
            password=args.password,
            phone=args.phone,
            email=args.email,
            address=args.address,
            position=args.position or 'Kasiyer',
            salary=args.salary
        )

        if success:
            print(f"✓ Kasiyer oluşturuldu (ID: {result})")
            return 0
        else:
            print(f"❌ Kasiyer oluşturulamadı: {result}")
            return 1


def cmd_database(args):
    """Veritabanı yönetimi komutu"""
    if args.action == 'reload-procedures':
        print("→ Stored procedures yeniden yükleniyor...")
        success, message = reload_procedures()
        if success:
            print(f"✓ {message}")
            return 0
        else:
            print(f"❌ {message}")
            return 1

    elif args.action == 'check':
        print("→ Veritabanı durumu kontrol ediliyor...")

        # Bağlantı kontrolü
        if test_connection():
            print("✓ Veritabanı bağlantısı başarılı")
        else:
            print("❌ Veritabanı bağlantısı başarısız")
            return 1

        # Veritabanı varlığı
        if check_database_exists():
            print("✓ Veritabanı mevcut")
        else:
            print("❌ Veritabanı bulunamadı")
            return 1

        # Şema kontrolü
        if check_schema_exists():
            print("✓ Veritabanı şeması mevcut")
        else:
            print("⚠ Veritabanı şeması bulunamadı")

        return 0


def cmd_run(args):
    """Programı çalıştır"""
    import sys
    from PyQt5.QtWidgets import QApplication, QMessageBox
    from src.ui.main_window import MainWindow
    from src.config.database import test_connection

    try:
        app = QApplication(sys.argv)
        app.setApplicationName("Ön Muhasebe Sistemi")

        if not test_connection():
            QMessageBox.critical(
                None,
                "Veritabanı Hatası",
                "Veritabanına bağlanılamıyor!\n\n"
                "Lütfen şunları kontrol edin:\n"
                "1. PostgreSQL servisinin çalıştığından emin olun\n"
                "2. Veritabanı bilgilerinin doğru olduğundan emin olun\n"
                "3. .env dosyasındaki ayarları kontrol edin"
            )
            return 1

        main_window = MainWindow()
        main_window.show()
        return app.exec_()
    except Exception as e:
        try:
            QMessageBox.critical(None, "Hata", str(e))
        except:
            print(f"Hata: {e}")
        return 1


def main():
    """Ana CLI fonksiyonu"""
    parser = argparse.ArgumentParser(
        description='Ön Muhasebe Programı - Yönetim Aracı',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Örnekler:
  %(prog)s setup                    # Kurulum yap
  %(prog)s cashiers create-default  # Varsayılan kasiyerleri oluştur
  %(prog)s cashiers create -u admin -p pass123  # Yeni kasiyer oluştur
  %(prog)s database reload-procedures  # Procedures'ı yeniden yükle
  %(prog)s database check            # Veritabanı durumunu kontrol et
  %(prog)s run                       # Programı çalıştır
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Komutlar')

    # Setup komutu
    setup_parser = subparsers.add_parser('setup', help='Kurulum yap')
    setup_parser.set_defaults(func=cmd_setup)

    # Cashiers komutu
    cashiers_parser = subparsers.add_parser('cashiers', help='Kasiyer yönetimi')
    cashiers_subparsers = cashiers_parser.add_subparsers(dest='action', help='Kasiyer işlemleri')

    # Varsayılan kasiyerleri oluştur
    create_default_parser = cashiers_subparsers.add_parser('create-default', help='Varsayılan kasiyerleri oluştur')
    create_default_parser.set_defaults(func=cmd_cashiers)

    # Özel kasiyer oluştur
    create_parser = cashiers_subparsers.add_parser('create', help='Yeni kasiyer oluştur')
    create_parser.add_argument('-u', '--username', required=True, help='Kullanıcı adı')
    create_parser.add_argument('-p', '--password', required=True, help='Şifre')
    create_parser.add_argument('-n', '--name', help='İsim (varsayılan: kullanıcı adı)')
    create_parser.add_argument('--phone', help='Telefon')
    create_parser.add_argument('--email', help='E-posta')
    create_parser.add_argument('--address', help='Adres')
    create_parser.add_argument('--position', help='Pozisyon (varsayılan: Kasiyer)')
    create_parser.add_argument('--salary', type=float, help='Maaş')
    create_parser.set_defaults(func=cmd_cashiers)

    # Database komutu
    db_parser = subparsers.add_parser('database', help='Veritabanı yönetimi')
    db_subparsers = db_parser.add_subparsers(dest='action', help='Veritabanı işlemleri')

    # Procedures'ı yeniden yükle
    reload_parser = db_subparsers.add_parser('reload-procedures', help='Stored procedures\'ı yeniden yükle')
    reload_parser.set_defaults(func=cmd_database)

    # Veritabanı kontrolü
    check_parser = db_subparsers.add_parser('check', help='Veritabanı durumunu kontrol et')
    check_parser.set_defaults(func=cmd_database)

    # Şifreleri güncelle
    update_passwords_parser = db_subparsers.add_parser('update-passwords', help='Mevcut şifreleri yeni SHA256 formatına güncelle')
    update_passwords_parser.set_defaults(func=cmd_database)

    # Run komutu
    run_parser = subparsers.add_parser('run', help='Programı çalıştır')
    run_parser.set_defaults(func=cmd_run)

    # Komutları parse et
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    # Komutu çalıştır
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())

