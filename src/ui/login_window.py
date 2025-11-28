from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QPushButton,
                            QLabel, QLineEdit, QMessageBox, QFrame)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon
import os
from src.models.employee import Employee

class LoginWindow(QWidget):
    """Kasiyer giriş ekranı"""
    login_successful = pyqtSignal(dict)  # employee_id, name, position bilgilerini gönderir

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ön Muhasebe - Kasiyer Girişi")
        self.setFixedSize(400, 350)
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f5f5;
            }
            QLabel {
                color: #2c3e50;
            }
            QLineEdit {
                padding: 10px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 14px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            QPushButton {
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
                background-color: #3498db;
                color: white;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        self.init_ui()
        self.set_window_icon()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        # Başlık
        title_label = QLabel("Ön Muhasebe Sistemi")
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")

        subtitle_label = QLabel("Kasiyer Girişi")
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_font = QFont()
        subtitle_font.setPointSize(14)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setStyleSheet("color: #7f8c8d; margin-bottom: 30px;")

        # Form alanları
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                padding: 20px;
            }
        """)
        form_layout = QVBoxLayout(form_frame)
        form_layout.setSpacing(15)

        # Kullanıcı adı - EN BASİT HALİYLE
        username_label = QLabel("Kullanıcı Adı:")
        username_label.setStyleSheet("font-weight: bold;")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Kullanıcı adınızı girin")
        self.username_input.returnPressed.connect(self.login)

        # Şifre - EN BASİT HALİYLE
        password_label = QLabel("Şifre:")
        password_label.setStyleSheet("font-weight: bold;")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Şifrenizi girin")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.login)

        form_layout.addWidget(username_label)
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_input)

        # Giriş butonu
        login_button = QPushButton("Giriş Yap")
        login_button.clicked.connect(self.login)
        login_button.setStyleSheet("""
            QPushButton {
                margin-top: 10px;
            }
        """)

        # Layout'a ekle
        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        layout.addWidget(form_frame)
        layout.addWidget(login_button)
        layout.addStretch()

    def showEvent(self, event):
        """Pencere gösterildiğinde focus ayarla"""
        super().showEvent(event)
        # Pencere tam yüklendikten sonra focus ayarla
        QTimer.singleShot(300, lambda: self.username_input.setFocus())

    def set_window_icon(self):
        """Pencere ikonunu ayarla"""
        icon_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'assets',
            'icon.png'
        )
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

    def login(self):
        """Giriş işlemini gerçekleştir"""
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username:
            QMessageBox.warning(self, "Uyarı", "Lütfen kullanıcı adınızı girin!")
            self.username_input.setFocus()
            return

        if not password:
            QMessageBox.warning(self, "Uyarı", "Lütfen şifrenizi girin!")
            self.password_input.setFocus()
            return

        try:
            result = Employee.authenticate(username, password)

            if result['success']:
                QMessageBox.information(
                    self,
                    "Başarılı",
                    f"Hoş geldiniz, {result['name']}!"
                )
                self.login_successful.emit({
                    'employee_id': result['employee_id'],
                    'name': result['name'],
                    'position': result['position']
                })
            else:
                QMessageBox.warning(
                    self,
                    "Giriş Hatası",
                    result.get('message', 'Kullanıcı adı veya şifre hatalı!')
                )
                self.password_input.clear()
                self.password_input.setFocus()
        except Exception as e:
            QMessageBox.critical(
                self,
                "Hata",
                f"Giriş sırasında bir hata oluştu:\n{str(e)}"
            )

    def closeEvent(self, event):
        """Pencere kapatılırken onay iste"""
        reply = QMessageBox.question(
            self,
            'Çıkış',
            "Programdan çıkmak istediğinize emin misiniz?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()
