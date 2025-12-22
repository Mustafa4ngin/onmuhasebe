from typing import Optional
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QLabel, QStackedWidget, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QCloseEvent
import os

from .customer_window import CustomerWindow
from .product_window import ProductWindow
from .employee_window import EmployeeWindow
from .sale_window import SaleWindow
from .category_window import CategoryWindow
from .statistics_window import StatisticsWindow

class MainWindow(QMainWindow):
    def __init__(self, user_role: str = 'Kasiyer') -> None: # user_role eklendi
        super().__init__()
        self.user_role = user_role # Rolü sakla
        self.setWindowTitle("Ön Muhasebe Sistemi")
        self.setMinimumSize(1024, 768)
        self.init_ui()

    def init_ui(self) -> None:
        # Ana widget ve layout
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        self.main_layout = QHBoxLayout(self.main_widget)

        # Sol menü
        self.menu_widget = QWidget()
        self.menu_layout = QVBoxLayout(self.menu_widget)
        self.menu_widget.setFixedWidth(200)
        self.set_menu_style()


        # Menü butonları
        self.create_menu_buttons()
        self.menu_layout.addStretch()

        # Sağ taraf için stacked widget
        self.stacked_widget = QStackedWidget()
        self.init_windows()

        # Layout'a ekle
        self.main_layout.addWidget(self.menu_widget)
        self.main_layout.addWidget(self.stacked_widget)

        # İkon ayarla
        self.set_window_icon()

    def set_menu_style(self) -> None:
        self.menu_widget.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
                color: white;
            }
            QPushButton {
                border: none;
                padding: 15px;
                text-align: left;
                background-color: transparent;
            }
            QPushButton:hover {
                background-color: #34495e;
            }
            QPushButton:pressed {
                background-color: #2980b9;
            }
        """)

    def create_menu_buttons(self) -> None:
        buttons = [
            ("Satış", 0),
            ("Müşteriler", 1),
            ("Ürünler", 2),
            ("Kategoriler", 3),
            ("İstatistikler", 4),
            ("Çalışanlar", 5)
        ]

        for text, index in buttons:
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, idx=index: self.change_page(idx))
            self.menu_layout.addWidget(btn)

    def change_page(self, index: int) -> None:
        self.stacked_widget.setCurrentIndex(index)

    def init_windows(self) -> None:
        # Pencereler - hata durumunda bile çalışması için try-except
        try:
            self.sale_window = SaleWindow(user_role=self.user_role) # Rolü ilet
            self.stacked_widget.addWidget(self.sale_window)
        except Exception as e:
            print(f"Satış penceresi oluşturulamadı: {e}")
            self.sale_window = QWidget()
            self.stacked_widget.addWidget(self.sale_window)

        try:
            self.customer_window = CustomerWindow(user_role=self.user_role) # Rolü ilet
            self.stacked_widget.addWidget(self.customer_window)
        except Exception as e:
            print(f"Müşteri penceresi oluşturulamadı: {e}")
            self.customer_window = QWidget()
            self.stacked_widget.addWidget(self.customer_window)

        try:
            self.product_window = ProductWindow(user_role=self.user_role)
            self.stacked_widget.addWidget(self.product_window)
        except Exception as e:
            print(f"Ürün penceresi oluşturulamadı: {e}")
            self.product_window = QWidget()
            self.stacked_widget.addWidget(self.product_window)

        try:
            self.category_window = CategoryWindow(user_role=self.user_role)
            self.stacked_widget.addWidget(self.category_window)
        except Exception as e:
            print(f"Kategori penceresi oluşturulamadı: {e}")
            self.category_window = QWidget()
            self.stacked_widget.addWidget(self.category_window)

        try:
            self.statistics_window = StatisticsWindow()
            self.stacked_widget.addWidget(self.statistics_window)
        except Exception as e:
            print(f"İstatistik penceresi oluşturulamadı: {e}")
            self.statistics_window = QWidget()
            self.stacked_widget.addWidget(self.statistics_window)

        try:
            self.employee_window = EmployeeWindow(user_role=self.user_role) # Rolü ilet
            self.stacked_widget.addWidget(self.employee_window)
        except Exception as e:
            print(f"Çalışan penceresi oluşturulamadı: {e}")
            self.employee_window = QWidget()
            self.stacked_widget.addWidget(self.employee_window)

    def set_window_icon(self) -> None:
        icon_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            'assets',
            'icon.png'
        )
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

    def closeEvent(self, event: QCloseEvent) -> None:
        """Pencere kapatılmadan önce onay iste"""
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
