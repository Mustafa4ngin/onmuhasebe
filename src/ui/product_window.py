from datetime import datetime
import time
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
                            QMessageBox, QHeaderView, QDialog, QFormLayout,
                            QDateEdit, QCheckBox, QGroupBox, QInputDialog,
                            QDialogButtonBox, QDoubleSpinBox, QSpinBox, QComboBox)
from PyQt5.QtCore import Qt, QSettings

BARCODE_SUPPORT = False
try:
    import cv2
    from pyzbar import pyzbar
    BARCODE_SUPPORT = True
except ImportError:
    pass

from src.models.product import Product
from src.models.employee import Employee
from src.ui.employee_window import AdminPasswordDialog

class ProductWindow(QWidget):
    def __init__(self, user_role='Kasiyer'):
        super().__init__()
        self.user_role = user_role
        self.barcode_reader = None
        self.settings = QSettings('OnMuhasebe', 'BarkodOkuyucu')
        self.init_ui()
        self.load_products()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Üst kısım - Arama, Ekle, Barkod ve Uyarı butonları
        top_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Ürün Ara...")
        self.search_input.textChanged.connect(self.search_products)

        add_button = QPushButton("Yeni Ürün")
        add_button.clicked.connect(self.show_add_dialog)

        warnings_button = QPushButton("Uyarılar")
        warnings_button.clicked.connect(self.show_warnings)
        
        top_layout.addWidget(self.search_input)
        top_layout.addWidget(add_button)
        if BARCODE_SUPPORT:
            barcode_button = QPushButton("Barkod Okut")
            barcode_button.clicked.connect(self.start_barcode_reader)
            top_layout.addWidget(barcode_button)
        top_layout.addWidget(warnings_button)

        # IP ayarları butonu
        if BARCODE_SUPPORT:
            ip_settings_button = QPushButton("IP Ayarları")
            ip_settings_button.clicked.connect(self.show_ip_settings)
            top_layout.addWidget(ip_settings_button)

        # Tablo
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "Sil", "ID", "Kod", "Ad", "Açıklama", "Birim Fiyat",
            "Stok Miktarı", "Kategori", "Son Kullanma", "Durum"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu) # Yeni eklendi
        self.table.customContextMenuRequested.connect(self.show_context_menu) # Yeni eklendi
        self.table.doubleClicked.connect(self.show_edit_dialog)

        layout.addLayout(top_layout)
        layout.addWidget(self.table)

    def show_context_menu(self, position):
        """Sağ tıklama menüsü göster"""
        if self.table.itemAt(position) is None:
            return

        row = self.table.itemAt(position).row()
        product_id = int(self.table.item(row, 1).text())

        menu = QMenu(self)

        if Employee.is_admin(self.user_role):
            edit_action = menu.addAction("Düzenle")
            delete_action = menu.addAction("Sil")

            edit_action.triggered.connect(lambda: self.show_edit_dialog_by_id(product_id))
            delete_action.triggered.connect(lambda: self.delete_product(product_id))

        menu.exec_(self.table.viewport().mapToGlobal(position))

    def show_edit_dialog_by_id(self, product_id):
        """ID'ye göre düzenleme dialogunu göster"""
        product = Product.get_by_id(product_id)
        if product:
            dialog = ProductDialog(self, product)
            if dialog.exec_():
                try:
                    product_data = dialog.get_product_data()
                    Product.update(product_id=product_id, **product_data)
                    self.load_products()
                    QMessageBox.information(self, "Başarılı", "Ürün başarıyla güncellendi.")
                except Exception as e:
                    QMessageBox.critical(self, "Hata", f"Ürün güncellenirken hata oluştu: {str(e)}")
        else:
            QMessageBox.warning(self, "Uyarı", "Ürün bulunamadı!")

    def delete_product(self, product_id):
        """Ürünü silme işlemi"""
        reply = QMessageBox.question(
            self, "Ürünü Sil",
            "Ürünü silmek istediğinizden emin misiniz? Bu işlem geri alınamaz.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                Product.delete(product_id)
                QMessageBox.information(self, "Başarılı", "Ürün başarıyla silindi.")
                self.load_products()
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Ürün silinirken hata oluştu: {str(e)}")

    def show_ip_settings(self):
        ip_address, ok = QInputDialog.getText(
            self, 'IP Webcam Ayarları',
            'IP Webcam adresi (örn: 192.168.1.100):',
            QLineEdit.Normal,
            self.settings.value('ip_address', '')
        )
        if ok and ip_address:
            self.settings.setValue('ip_address', ip_address)
            QMessageBox.information(self, "Başarılı", "IP adresi kaydedildi!")

    def load_products(self):
        try:
            products = Product.get_all()
            self.table.setRowCount(len(products))

            for row, product in enumerate(products):
                delete_btn = QPushButton("Sil")
                delete_btn.setFixedWidth(40)  # Genişliği ayarla
                delete_btn.setStyleSheet("background-color: red; color: white;")  # Rengi ayarla
                delete_btn.clicked.connect(lambda checked, prod_id=product['id']: self.delete_product(prod_id))
                self.table.setCellWidget(row, 0, delete_btn)

                self.table.setItem(row, 1, QTableWidgetItem(str(product['id'])))
                self.table.setItem(row, 2, QTableWidgetItem(product['code']))
                self.table.setItem(row, 3, QTableWidgetItem(product['name']))
                self.table.setItem(row, 4, QTableWidgetItem(product['description'] or ''))
                self.table.setItem(row, 5, QTableWidgetItem(f"{product['unit_price']:.2f}"))
                self.table.setItem(row, 6, QTableWidgetItem(str(product['stock_quantity'])))
                self.table.setItem(row, 7, QTableWidgetItem(product['category_name']))

                # Son kullanma tarihi
                expiry_date = product.get('expiry_date')
                self.table.setItem(row, 8, QTableWidgetItem(str(expiry_date) if expiry_date else ''))

                # Durum
                if expiry_date and (expiry_date - datetime.now().date()).days <= 1:
                    self.table.setItem(row, 9, QTableWidgetItem("⚠️ Son Kullanma Yakın"))
                else:
                    self.table.setItem(row, 9, QTableWidgetItem("Normal"))
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Ürünler yüklenirken hata oluştu: {str(e)}")

    def search_products(self):
        query = self.search_input.text().strip()
        if query:
            products = Product.search(query)
        else:
            products = Product.get_all()

        self.table.setRowCount(len(products))
        for row, product in enumerate(products):
            delete_btn = QPushButton("Sil")
            delete_btn.setFixedWidth(40)
            delete_btn.setStyleSheet("background-color: red; color: white;")
            delete_btn.clicked.connect(lambda checked, prod_id=product['id']: self.delete_product(prod_id))
            self.table.setCellWidget(row, 0, delete_btn)

            self.table.setItem(row, 1, QTableWidgetItem(str(product['id'])))
            self.table.setItem(row, 2, QTableWidgetItem(product['code']))
            self.table.setItem(row, 3, QTableWidgetItem(product['name']))
            self.table.setItem(row, 4, QTableWidgetItem(product['description'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(f"{product['unit_price']:.2f}"))
            self.table.setItem(row, 6, QTableWidgetItem(str(product['stock_quantity'])))
            self.table.setItem(row, 7, QTableWidgetItem(product['category_name']))

            expiry_date = product.get('expiry_date')
            self.table.setItem(row, 8, QTableWidgetItem(str(expiry_date) if expiry_date else ''))

            if expiry_date and (expiry_date - datetime.now().date()).days <= 1:
                self.table.setItem(row, 9, QTableWidgetItem("⚠️ Son Kullanma Yakın"))
            else:
                self.table.setItem(row, 9, QTableWidgetItem("Normal"))

    def start_barcode_reader(self):
        try:
            if not self.barcode_reader:
                # Kayıtlı IP adresini al
                ip_address = self.settings.value('ip_address', '')
                if not ip_address:
                    QMessageBox.warning(self, "Uyarı", "Lütfen önce IP ayarlarını yapın!")
                    self.show_ip_settings()
                    return

                url = f'http://{ip_address}:8080/video'
                self.barcode_reader = cv2.VideoCapture(url)

                if not self.barcode_reader.isOpened():
                    QMessageBox.warning(self, "Uyarı", "IP Webcam bağlantısı kurulamadı!")
                    self.barcode_reader = None
                    return

            # Tek bir pencere aç
            window_name = 'Barkod Okuyucu (ESC ile çık)'
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

            start_time = time.time()
            while time.time() - start_time < 30:  # 30 saniye süre
                if not self.barcode_reader:
                    break

                ret, frame = self.barcode_reader.read()
                if not ret:
                    break

                # Görüntüyü göster
                cv2.imshow(window_name, frame)
                cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
                key = cv2.waitKey(1)
                if key == 27:  # ESC tuşu
                    break

                # Barkod okuma
                barcodes = pyzbar.decode(frame)
                for barcode in barcodes:
                    barcode_data = barcode.data.decode('utf-8')
                    self.search_input.setText(barcode_data)
                    self.search_products()
                    break

                if barcodes:  # Barkod bulunduğunda döngüden çık
                    break

        except Exception as e:
            print(f"Barkod okuma hatası: {str(e)}")
            QMessageBox.critical(self, "Hata", f"Barkod okuma hatası: {str(e)}")

        finally:
            # Temizlik işlemleri
            if self.barcode_reader:
                self.barcode_reader.release()
                self.barcode_reader = None

            cv2.destroyAllWindows()
            # Tüm OpenCV pencerelerinin kapandığından emin ol
            for i in range(5):
                cv2.waitKey(1)

    def show_warnings(self):
        try:
            expiring_products = Product.get_expiring_products()
            low_stock_products = Product.get_low_stock_products()
            dialog = WarningsDialog(self, expiring_products, low_stock_products)
            dialog.exec_()
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Uyarılar yüklenirken hata oluştu: {str(e)}")

    def show_add_dialog(self):
        dialog = ProductDialog(self, user_role=self.user_role)
        if dialog.exec_():
            try:
                product_data = dialog.get_product_data()
                Product.create(**product_data)
                self.load_products()
                QMessageBox.information(self, "Başarılı", "Ürün başarıyla eklendi.")
            except Exception as e:
                QMessageBox.critical(self, "Hata", str(e))

    def show_edit_dialog(self, index):
        try:
            item = self.table.item(index.row(), 1)
            if not item or not item.text():
                QMessageBox.warning(self, "Uyarı", "Ürün bilgisi alınamadı!")
                return

            product_id = int(item.text())
            product = Product.get_by_id(product_id)

            if product:
                dialog = ProductDialog(self, product, user_role=self.user_role)
                if dialog.exec_():
                    try:
                        product_data = dialog.get_product_data()
                        Product.update(product_id=product_id, **product_data)
                        self.load_products()
                        QMessageBox.information(self, "Başarılı", "Ürün başarıyla güncellendi.")
                    except Exception as e:
                        QMessageBox.critical(self, "Hata", f"Ürün güncellenirken hata oluştu: {str(e)}")
            else:
                QMessageBox.warning(self, "Uyarı", "Ürün bulunamadı!")
        except (ValueError, TypeError) as e:
            QMessageBox.warning(self, "Uyarı", f"Geçersiz ürün ID: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Ürün düzenlenirken hata: {str(e)}")


class ProductDialog(QDialog):
    def __init__(self, parent=None, product=None, user_role='Kasiyer'):
        super().__init__(parent)
        self.product = product
        self.user_role = user_role
        self.settings = QSettings('OnMuhasebe', 'BarkodOkuyucu')
        self.cap = None # Kamera nesnesi
        self.window_name = 'Barkod Okuyucu (ESC ile çık)'
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Ürün " + ("Düzenle" if self.product else "Ekle"))
        layout = QFormLayout(self)

        # Kod alanı ve barkod butonu yan yana
        code_layout = QHBoxLayout()
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Ürün kodu giriniz...")
        code_layout.addWidget(self.code_input)

        if BARCODE_SUPPORT:
            barcode_button = QPushButton("Barkod Okut")
            barcode_button.clicked.connect(self.read_barcode)
            code_layout.addWidget(barcode_button)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ürün adı giriniz...")

        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Açıklama giriniz...")

        self.unit_price_input = QDoubleSpinBox()
        self.unit_price_input.setMaximum(1000000)
        self.unit_price_input.setDecimals(2)
        self.unit_price_input.setSuffix(" TL")

        self.stock_input = QSpinBox()
        self.stock_input.setMaximum(1000000)

        self.min_stock_input = QSpinBox()
        self.min_stock_input.setMaximum(1000000)

        self.category_input = QComboBox()
        self.category_input.addItems(["Genel", "Elektronik", "Gıda", "Kırtasiye", "Diğer"])
        self.category_input.setEditable(True)

        # Son kullanma tarihi
        self.expiry_date = QDateEdit()
        self.expiry_date.setCalendarPopup(True)
        self.expiry_date.setDate(datetime.now().date())
        self.expiry_date.setEnabled(False)

        # Kategori değiştiğinde son kullanma tarihi alanını güncelle
        self.category_input.currentTextChanged.connect(self.update_expiry_date_field)

        # Eğer ürün varsa bilgileri doldur
        if self.product:
            self.code_input.setText(str(self.product.get('code', '')))
            self.name_input.setText(str(self.product.get('name', '')))
            self.description_input.setText(str(self.product.get('description', '')))
            self.unit_price_input.setValue(float(self.product.get('unit_price', 0)))
            self.stock_input.setValue(int(self.product.get('stock_quantity', 0)))
            self.min_stock_input.setValue(int(self.product.get('min_stock_level', 0)))

            if self.product.get('category'):
                index = self.category_input.findText(self.product['category'])
                if index >= 0:
                    self.category_input.setCurrentIndex(index)
                else:
                    self.category_input.addItem(self.product['category'])
                    self.category_input.setCurrentText(self.product['category'])

            if self.product.get('expiry_date'):
                self.expiry_date.setDate(self.product['expiry_date'])

        # Form alanlarını ekle
        layout.addRow("Kod:", code_layout)
        layout.addRow("Ad:", self.name_input)
        layout.addRow("Açıklama:", self.description_input)
        layout.addRow("Birim Fiyat:", self.unit_price_input)
        layout.addRow("Stok Miktarı:", self.stock_input)
        layout.addRow("Min. Stok Seviyesi:", self.min_stock_input)
        layout.addRow("Kategori:", self.category_input)
        layout.addRow("Son Kullanma Tarihi:", self.expiry_date)

        # Butonlar
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def read_barcode(self):
        try:
            ip_address = self.settings.value('ip_address', '')
            if not ip_address:
                QMessageBox.warning(self, "Uyarı", "Lütfen önce IP ayarlarını yapın!")
                return

            url = f'http://{ip_address}:8080/video'

            if not self.cap or not self.cap.isOpened():
                self.cap = cv2.VideoCapture(url)

            if not self.cap.isOpened():
                QMessageBox.warning(self, "Uyarı", "IP Webcam bağlantısı kurulamadı!")
                self.cap = None
                return

            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)

            start_time = time.time()
            while time.time() - start_time < 30:  # 30 saniye süre
                ret, frame = self.cap.read()
                if not ret:
                    break

                cv2.imshow(self.window_name, frame)
                cv2.setWindowProperty(self.window_name, cv2.WND_PROP_TOPMOST, 1)
                key = cv2.waitKey(1)
                if key == 27:  # ESC tuşu
                    break

                barcodes = pyzbar.decode(frame)
                for barcode in barcodes:
                    barcode_data = barcode.data.decode('utf-8')
                    self.code_input.setText(barcode_data)
                    break

                if barcodes:
                    break

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Barkod okuma hatası: {str(e)}")

        finally:
            if self.cap:
                self.cap.release()
                self.cap = None
            cv2.destroyAllWindows()
            for i in range(5):
                cv2.waitKey(1)

    def update_expiry_date_field(self, category_text):
        self.expiry_date.setEnabled(category_text.lower() == 'gıda')

    def validate(self):
        if not self.code_input.text().strip():
            QMessageBox.warning(self, "Uyarı", "Ürün kodu boş olamaz!")
            return False
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Uyarı", "Ürün adı boş olamaz!")
            return False
        if self.unit_price_input.value() <= 0:
            QMessageBox.warning(self, "Uyarı", "Birim fiyat 0'dan büyük olmalıdır!")
            return False
        if self.category_input.currentText().lower() == 'gıda' and not self.expiry_date.isEnabled():
            QMessageBox.warning(self, "Uyarı", "Gıda ürünleri için son kullanma tarihi zorunludur!")
            return False
        return True

    def get_product_data(self):
        return {
            'code': self.code_input.text().strip(),
            'name': self.name_input.text().strip(),
            'description': self.description_input.text().strip(),
            'unit_price': self.unit_price_input.value(),
            'stock_quantity': self.stock_input.value(),
            'min_stock_level': self.min_stock_input.value(),
            'category': self.category_input.currentText().strip(),
            'expiry_date': self.expiry_date.date().toPyDate() if self.expiry_date.isEnabled() else None
        }

    def accept(self):
        if not self.validate():
            return

        if not Employee.is_admin(self.user_role):
            dialog = AdminPasswordDialog(self)
            if dialog.exec_() != QDialog.Accepted:
                QMessageBox.warning(self, "Yetkilendirme Başarısız", "Bu işlemi yapmak için yönetici yetkisi gerekiyor.")
                return
        super().accept()


class WarningsDialog(QDialog):
    def __init__(self, parent=None, expiring_products=None, low_stock_products=None):
        super().__init__(parent)
        self.expiring_products = expiring_products
        self.low_stock_products = low_stock_products
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Ürün Uyarıları")
        layout = QVBoxLayout(self)

        has_warnings = False

        # Son kullanma tarihi yaklaşan ürünler
        if self.expiring_products:
            has_warnings = True
            expiring_group = QGroupBox("Son Kullanma Tarihi Yaklaşan Ürünler")
            expiring_layout = QVBoxLayout()

            for product in self.expiring_products:
                label = QLabel(
                    f"{product['name']} - Son Kullanma: {product['expiry_date']}\n"
                    f"Kalan Süre: {product['days_until_expiry']} gün"
                )
                expiring_layout.addWidget(label)

            expiring_group.setLayout(expiring_layout)
            layout.addWidget(expiring_group)

        # Minimum stok seviyesinin altında olan ürünler
        if self.low_stock_products:
            has_warnings = True
            low_stock_group = QGroupBox("Minimum Stok Seviyesinin Altındaki Ürünler")
            low_stock_layout = QVBoxLayout()

            for product in self.low_stock_products:
                label = QLabel(
                    f"{product['name']} - Mevcut Stok: {product['stock_quantity']}\n"
                    f"Minimum Stok Seviyesi: {product['min_stock_level']}"
                )
                low_stock_layout.addWidget(label)

            low_stock_group.setLayout(low_stock_layout)
            layout.addWidget(low_stock_group)

        if not has_warnings:
            layout.addWidget(QLabel("Uyarı bulunmamaktadır."))

        close_button = QPushButton("Kapat")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)