import os
import sys

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# Qt'yi Wayland yerine X11 (xcb) kullanmaya zorla
os.environ["QT_QPA_PLATFORM"] = "xcb"

# Diğer importlar bundan SONRA gelmeli
from PyQt5.QtWidgets import QApplication
from src.ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)

    # LoginWindow entegrasyonu kaldırıldı, MainWindow doğrudan başlatılıyor
    # Varsayılan olarak Admin rolü ile başlatıyoruz.
    # Gerçek uygulamada bu rol bir yapılandırma dosyasından veya başka bir yerden gelmelidir.
    default_user_role = 'Kasiyer' 
    main_window = MainWindow(user_role=default_user_role)
    main_window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
