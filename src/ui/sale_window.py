from datetime import datetime
import time
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
                            QMessageBox, QHeaderView, QDialog, QFormLayout,
                            QDialogButtonBox, QDoubleSpinBox, QComboBox, QSpinBox,
                            QInputDialog)
from PyQt5.QtCore import Qt, QSettings
from PyQt5.QtGui import QFont

BARCODE_SUPPORT = True # Varsayılan olarak Kapalı
try:
    import cv2
    from pyzbar import pyzbar
    BARCODE_SUPPORT = True # Eğer import başarılı olursa Açık yap
except ImportError:
    BARCODE_SUPPORT = True
    print("Barkod modülleri (OpenCV/PyZbar) yüklenemedi.")

from src.models.sale import Sale
from src.models.customer import Customer
from src.models.product import Product
from src.models.employee import Employee

class SaleWindow(QWidget):
    def __init__(self, user_role='Kasiyer'): # user_role eklendi
        super().__init__()
        self.user_role = user_role # Rolü sakla
        self.init_ui()
        self.load_sales()

    def init_ui(self):
        layout = QVBoxLayout(self)

        top_layout = QHBoxLayout()
        new_sale_button = QPushButton("Yeni Satış")
        new_sale_button.clicked.connect(self.show_new_sale_dialog)

        self.date_filter = QComboBox()
        self.date_filter.addItems(["Tüm Satışlar", "Bugün", "Bu Hafta", "Bu Ay"])
        self.date_filter.currentIndexChanged.connect(self.load_sales)

        top_layout.addWidget(new_sale_button)
        top_layout.addWidget(self.date_filter)
        top_layout.addStretch()

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Müşteri", "Tarih", "Toplam Tutar",
            "Ödenen", "Kalan", "Ödeme Yöntemi"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.doubleClicked.connect(self.show_sale_details)

        summary_layout = QHBoxLayout()
        self.total_sales_label = QLabel("Toplam Satış: 0")
        self.total_revenue_label = QLabel("Toplam Gelir: 0.00 TL")
        self.total_debt_label = QLabel("Toplam Borç: 0.00 TL")
        summary_layout.addWidget(self.total_sales_label)
        summary_layout.addWidget(self.total_revenue_label)
        summary_layout.addWidget(self.total_debt_label)

        layout.addLayout(top_layout)
        layout.addWidget(self.table)
        layout.addLayout(summary_layout)

    def load_sales(self):
        try:
            period_map = {
                "Tüm Satışlar": None,
                "Bugün": "day",
                "Bu Hafta": "week",
                "Bu Ay": "month"
            }

            period_text = self.date_filter.currentText()
            current_period = period_map.get(period_text)

            if current_period:
                sales = Sale.get_period_sales(current_period)
            else:
                sales = Sale.get_all()

            if not sales:
                sales = []

            self.table.setRowCount(len(sales))

            for row, sale in enumerate(sales):
                if not sale:
                    continue

                try:
                    self.table.setItem(row, 0, QTableWidgetItem(str(sale.get('id', ''))))
                    self.table.setItem(row, 1, QTableWidgetItem(str(sale.get('customer_name', '-'))))
                    self.table.setItem(row, 2, QTableWidgetItem(str(sale.get('sale_date', ''))))

                    total_amount = float(sale.get('total_amount', 0))
                    paid_amount = float(sale.get('paid_amount', 0))
                    remaining_amount = float(sale.get('remaining_amount', total_amount - paid_amount))

                    self.table.setItem(row, 3, QTableWidgetItem(f"{total_amount:.2f}"))
                    self.table.setItem(row, 4, QTableWidgetItem(f"{paid_amount:.2f}"))
                    self.table.setItem(row, 5, QTableWidgetItem(f"{remaining_amount:.2f}"))
                    self.table.setItem(row, 6, QTableWidgetItem(str(sale.get('payment_method', '-'))))
                except (KeyError, ValueError, TypeError) as e:
                    print(f"Satış {row} yüklenirken hata: {e}")
                    continue

            # Seçili döneme göre özet bilgileri güncelle
            try:
                summary = Sale.get_sales_summary(current_period)
                if summary:
                    total_sales = summary.get('total_sales', 0) or 0
                    total_revenue = float(summary.get('total_revenue', 0) or 0)
                    total_debt = float(summary.get('total_debt', 0) or 0)

                    self.total_sales_label.setText(f"Toplam Satış: {total_sales}")
                    self.total_revenue_label.setText(f"Toplam Gelir: {total_revenue:.2f} TL")
                    self.total_debt_label.setText(f"Toplam Borç: {total_debt:.2f} TL")
                else:
                    self.total_sales_label.setText("Toplam Satış: 0")
                    self.total_revenue_label.setText("Toplam Gelir: 0.00 TL")
                    self.total_debt_label.setText("Toplam Borç: 0.00 TL")
            except Exception as e:
                print(f"Özet bilgileri güncellenirken hata: {e}")
                self.total_sales_label.setText("Toplam Satış: 0")
                self.total_revenue_label.setText("Toplam Gelir: 0.00 TL")
                self.total_debt_label.setText("Toplam Borç: 0.00 TL")

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Satışlar yüklenirken hata oluştu: {str(e)}")
            self.table.setRowCount(0)

    def show_new_sale_dialog(self):
        dialog = SaleDialog(self, user_role=self.user_role) # user_role ilet
        if dialog.exec_():
            self.load_sales()

    def show_sale_details(self, index):
        try:
            item = self.table.item(index.row(), 0)
            if not item or not item.text():
                QMessageBox.warning(self, "Uyarı", "Satış bilgisi alınamadı!")
                return

            sale_id = int(item.text())
            sale = Sale.get_by_id(sale_id)
            if sale:
                dialog = SaleDetailsDialog(self, sale)
                dialog.exec_()
            else:
                QMessageBox.warning(self, "Uyarı", "Satış bulunamadı!")
        except (ValueError, TypeError) as e:
            QMessageBox.warning(self, "Uyarı", f"Geçersiz satış ID: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Satış detayları yüklenirken hata: {str(e)}")

class SaleDialog(QDialog):
    def __init__(self, parent=None, user_role='Kasiyer'): # user_role eklendi
        super().__init__(parent)
        self.user_role = user_role # Rolü sakla
        self.setWindowTitle("Yeni Satış")
        self.settings = QSettings('OnMuhasebe', 'Ayarlar') # Ayar adı değiştirildi
        self.init_ui()
        self.products = []
        self.customer_discount = 0

    def init_ui(self):
        layout = QVBoxLayout(self)
        self.setMinimumWidth(800)   

        form_layout = QFormLayout()

        # Kasiyer seçimi (zorunlu)
        self.cashier_combo = QComboBox()
        self.cashier_combo.addItem("- Kasiyer Seçin -", None)
        self.verified_cashier_id = None  # Şifre doğrulanmış kasiyer ID

        cashiers = [] # Başlangıçta boş bir liste tanımla

        # Kasiyerleri yükle - 'Kasiyer' pozisyonundakileri al
        try:
            loaded_cashiers = Employee.get_by_position('Kasiyer')
            if loaded_cashiers:
                cashiers.extend(loaded_cashiers)
        except Exception as e:
            print(f"Kasiyer pozisyonundan yüklenirken hata oluştu: {e}")

        # Eğer hala kasiyer bulunamazsa, username'i olan aktif çalışanları da kontrol et
        if not cashiers:
            try:
                all_employees = Employee.get_all()
                for emp in all_employees:
                    if emp.get('username') and emp.get('is_active', True):
                        cashiers.append(emp)
            except Exception as e:
                print(f"Tüm çalışanlar yüklenirken hata oluştu: {e}")

        # QComboBox'a kasiyerleri ekle
        for cashier in cashiers:
            if cashier.get('is_active', True):  # Sadece aktif kasiyerler
                cashier_name = cashier.get('name', '')
                position = cashier.get('position', '')
                if position:
                    display_name = f"{cashier_name} ({position})"
                else:
                    display_name = cashier_name
                self.cashier_combo.addItem(
                    display_name,
                    cashier.get('id')
                )
        
        if self.cashier_combo.count() == 1:  # Sadece "- Kasiyer Seçin -" var
            QMessageBox.warning(
                self,
                "Kasiyer Bulunamadı",
                "Satış yapabilmek için en az bir aktif kasiyer olmalıdır!"
            )
        # Kasiyer değiştiğinde şifre sor
        self.cashier_combo.currentIndexChanged.connect(self.on_cashier_changed)

        # Müşteri seçimi
        self.customer_combo = QComboBox()
        self.customer_combo.addItem("-", None)
        customers = Customer.get_all()
        for customer in customers:
            self.customer_combo.addItem(
                f"{customer['name']} ({customer['phone']})",
                customer['id']
            )
        self.customer_combo.currentIndexChanged.connect(self.handle_customer_change)

        # Ödeme yöntemi
        self.payment_method_combo = QComboBox()
        self.payment_method_combo.addItems(['Nakit', 'Kredi Kartı', 'Havale'])

        form_layout.addRow("Kasiyer *:", self.cashier_combo)
        form_layout.addRow("Müşteri:", self.customer_combo)
        form_layout.addRow("Ödeme Yöntemi:", self.payment_method_combo)

        # Ürün ekleme alanı
        product_layout = QHBoxLayout()

        product_layout.addWidget(QLabel("Ürün:"))
        self.product_input = QLineEdit()
        self.product_input.setPlaceholderText("Ürün kodu veya barkod girin...")
        self.product_input.returnPressed.connect(self.handle_product_input)
        product_layout.addWidget(self.product_input)

        if BARCODE_SUPPORT:
            barcode_button = QPushButton("Barkod Okut")
            barcode_button.clicked.connect(self.read_barcode)
            product_layout.addWidget(barcode_button)
        
        product_layout.addWidget(QLabel("Miktar:"))
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setMinimum(1)
        self.quantity_spin.setMaximum(1000)
        product_layout.addWidget(self.quantity_spin)

        add_product_button = QPushButton("Ürün Ekle")
        add_product_button.clicked.connect(self.handle_product_input)
        product_layout.addWidget(add_product_button)

        settings_button = QPushButton("IP Webcam Ayarları")
        settings_button.clicked.connect(self.show_ip_settings_dialog)
        product_layout.addWidget(settings_button)

        # Ürün bilgi etiketi
        self.product_info_label = QLabel()
        self.product_info_label.setStyleSheet("color: blue;")

        # Ürün tablosu
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(6)
        self.products_table.setHorizontalHeaderLabels([
            "Ürün", "Miktar", "Birim Fiyat", "İndirim %", "Toplam", ""
        ])
        header = self.products_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        for i in range(1, 6):
            header.setSectionResizeMode(i, QHeaderView.ResizeToContents)

        # Toplam ve ödeme alanı
        self.total_label = QLabel("Toplam: 0.00 TL")
        self.total_label.setAlignment(Qt.AlignRight)

        payment_layout = QHBoxLayout()
        payment_layout.addWidget(QLabel("Ödenen Tutar:"))
        self.paid_amount_spin = QDoubleSpinBox()
        self.paid_amount_spin.setMaximum(1000000)
        self.paid_amount_spin.setDecimals(2)
        self.paid_amount_spin.setSuffix(" TL")
        payment_layout.addWidget(self.paid_amount_spin)

        # Not alanı
        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("Satış notu...")

        # Layout'a ekle
        layout.addLayout(form_layout)
        layout.addLayout(product_layout)
        layout.addWidget(self.product_info_label)
        layout.addWidget(self.products_table)
        layout.addWidget(self.total_label)
        layout.addLayout(payment_layout)
        layout.addWidget(QLabel("Not:"))
        layout.addWidget(self.notes_input)

        # Butonlar
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def read_barcode(self):
        if not BARCODE_SUPPORT:
            QMessageBox.warning(self, "Hata", "Barkod okuma kütüphaneleri (OpenCV veya PyZbar) yüklü değil.")
            return
        # 'cap' değişkenini try bloğundan önce tanımlayalım ki finally bloğunda hata vermesin
        cap = None 
        
        try:
            # IP Webcam URL'si
            ip_address = self.settings.value('ip_address', '')
            if not ip_address:
                self.show_ip_settings_dialog()
                ip_address = self.settings.value('ip_address', '')
                if not ip_address:
                    return

            url = f'http://{ip_address}:8080/video'
            
            # DÜZELTME BURADA: cv2.CAP_GSTREAMER kaldırıldı.
            cap = cv2.VideoCapture(url)

            if not cap.isOpened():
                QMessageBox.warning(self, "Uyarı", "IP Webcam bağlantısı kurulamadı! IP adresini ve telefonun açık olduğunu kontrol edin.")
                return

            window_name = 'Barkod Okuyucu (ESC ile çık)'
            cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

            start_time = time.time()
            while time.time() - start_time < 30:
                ret, frame = cap.read()
                if not ret:
                    print("Görüntü alınamadı, akış kesilmiş olabilir.")
                    break

                cv2.imshow(window_name, frame)
                key = cv2.waitKey(1)
                if key == 27:  # ESC tuşu
                    break

                barcodes = pyzbar.decode(frame)
                for barcode in barcodes:
                    barcode_data = barcode.data.decode('utf-8')
                    self.product_input.setText(barcode_data)
                    self.handle_product_input()
                    # Barkod okununca döngüden çık
                    break
                
                if barcodes: 
                    break

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Barkod okuma hatası: {str(e)}")

        finally:
            if cap is not None:
                cap.release()
            
            # cv2 yüklü değilse destroyAllWindows hata verebilir, kontrol edelim
            if BARCODE_SUPPORT:
                try:
                    cv2.destroyAllWindows()
                    # Linux'ta pencerenin tam kapanması için bazen waitKey gerekir
                    for i in range(5):
                        cv2.waitKey(1)
                except:
                    pass
    def handle_product_input(self):
        code = self.product_input.text().strip()
        if not code:
            return

        try:
            # Önce kod ile ara
            products = Product.search(code)
            matching_product = None

            # Tam eşleşme ara
            for product in products:
                if str(product['code']) == code:
                    matching_product = product
                    break

            if matching_product:
                # Ürün bilgilerini göster
                self.show_product_info(matching_product)

                # Kullanıcıya ürünü eklemek isteyip istemediğini sor
                reply = QMessageBox.question(
                    self, 'Ürün Ekle',
                    f"{matching_product['name']} ürününü sepete eklemek istiyor musunuz?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.Yes
                )

                if reply == QMessageBox.Yes:
                    self.add_product_to_table(matching_product)
                    self.product_input.clear()
                    self.quantity_spin.setValue(1)
            else:
                self.product_info_label.setText("Ürün bulunamadı!")
                self.product_info_label.setStyleSheet("color: red;")

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Ürün eklenirken hata oluştu: {str(e)}")

    def show_product_info(self, product):
        info_text = (
            f"Ürün: {product['name']} | "
            f"Stok: {product['stock_quantity']} | "
            f"Fiyat: {product['unit_price']:.2f} TL"
        )
        if product.get('expiry_date'):
            info_text += f" | Son Kullanma: {product['expiry_date']}"

        self.product_info_label.setText(info_text)
        self.product_info_label.setStyleSheet("color: blue;")

    def on_cashier_changed(self, index):
        """Kasiyer değiştiğinde şifre sor"""
        cashier_id = self.cashier_combo.currentData()

        # Eğer "- Kasiyer Seçin -" seçildiyse veya aynı kasiyer seçildiyse
        if not cashier_id:
            self.verified_cashier_id = None
            return

        # Eğer zaten doğrulanmış kasiyer seçildiyse, tekrar şifre sorma
        if self.verified_cashier_id == cashier_id:
            return

        # Kasiyer bilgisini al
        cashier_name = self.cashier_combo.currentText()

        # Şifre dialogu
        password, ok = QInputDialog.getText(
            self,
            "Kasiyer Şifresi",
            f"{cashier_name} için şifre girin:",
            QLineEdit.Password
        )

        if not ok:
            # İptal edildi, kasiyer seçimini geri al
            self.cashier_combo.setCurrentIndex(0)
            self.verified_cashier_id = None
            return

        if not password:
            QMessageBox.warning(self, "Uyarı", "Şifre boş olamaz!")
            self.cashier_combo.setCurrentIndex(0)
            self.verified_cashier_id = None
            return

        # Kasiyer bilgisini al (username ile)
        try:
            cashiers = Employee.get_by_position('Kasiyer')
            selected_cashier = None
            for cashier in cashiers:
                if cashier.get('id') == cashier_id:
                    selected_cashier = cashier
                    break

            if not selected_cashier:
                QMessageBox.warning(self, "Hata", "Kasiyer bulunamadı!")
                self.cashier_combo.setCurrentIndex(0)
                self.verified_cashier_id = None
                return

            username = selected_cashier.get('username')
            if not username:
                QMessageBox.warning(self, "Hata", "Kasiyer kullanıcı adı bulunamadı!")
                self.cashier_combo.setCurrentIndex(0)
                self.verified_cashier_id = None
                return

            # Şifreyi doğrula
            result = Employee.authenticate(username, password)

            if result.get('success'):
                self.verified_cashier_id = cashier_id
                QMessageBox.information(
                    self,
                    "Başarılı",
                    f"Hoş geldiniz, {cashier_name}!"
                )
            else:
                QMessageBox.warning(
                    self,
                    "Şifre Hatalı",
                    result.get('message', 'Şifre hatalı!')
                )
                self.cashier_combo.setCurrentIndex(0)
                self.verified_cashier_id = None
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Şifre kontrolü sırasında hata: {str(e)}")
            self.cashier_combo.setCurrentIndex(0)
            self.verified_cashier_id = None

    def handle_customer_change(self, index):
        customer_id = self.customer_combo.currentData()
        self.update_customer_info(customer_id)
        self.update_totals()

    def update_customer_info(self, customer_id):
        if customer_id:
            try:
                customer = Customer.get_by_id(customer_id)
                if customer:
                    self.customer_discount = customer.get('discount_rate', 0)
                else:
                    self.customer_discount = 0
            except Exception as e:
                print(f"Müşteri bilgileri alınırken hata: {e}")
                self.customer_discount = 0
        else:
            self.customer_discount = 0

    def add_product_to_table(self, product):
        try:
            # Stok kontrolü
            quantity = self.quantity_spin.value()
            # Stok kontrolü
            if product['stock_quantity'] - quantity < 0:
                QMessageBox.warning(
                    self, "Uyarı",
                    f"Mevcut stok ({product['stock_quantity']}) satın almak istediğiniz adetten ({quantity}) az olduğu için ürün eklenemez."
                )
                return
            elif product['stock_quantity'] - quantity < product['min_stock_level']:
                QMessageBox.warning(
                    self, "Uyarı",
                    f"Ürün \'{product['name']}\' minimum stok miktarının ({product['min_stock_level']}) altına düşüyor! Mevcut stok: {product['stock_quantity']}, Satış sonrası stok: {product['stock_quantity'] - quantity}"
                )
            

            discount = float(self.customer_discount)
            unit_price = float(product['unit_price'])
            total = quantity * unit_price * (1 - discount/100)

            row = self.products_table.rowCount()
            self.products_table.insertRow(row)

            self.products_table.setItem(row, 0, QTableWidgetItem(product['name']))
            self.products_table.setItem(row, 1, QTableWidgetItem(str(quantity)))
            self.products_table.setItem(row, 2, QTableWidgetItem(f"{unit_price:.2f}"))
            self.products_table.setItem(row, 3, QTableWidgetItem(f"{discount:.1f}"))
            self.products_table.setItem(row, 4, QTableWidgetItem(f"{total:.2f}"))

            delete_btn = QPushButton("Sil")
            delete_btn.clicked.connect(lambda: self.remove_product(row))
            self.products_table.setCellWidget(row, 5, delete_btn)

            self.products_table.item(row, 0).setData(Qt.UserRole, product['id'])
            self.update_totals()

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Ürün eklenirken hata oluştu: {str(e)}")

    def remove_product(self, row):
        self.products_table.removeRow(row)
        self.update_totals()

    def update_totals(self):
        try:
            total = 0.0
            for row in range(self.products_table.rowCount()):
                item = self.products_table.item(row, 4)
                if item and item.text():
                    try:
                        total += float(item.text())
                    except (ValueError, TypeError):
                        continue

            self.total_label.setText(f"Toplam: {total:.2f} TL")
            self.paid_amount_spin.setMaximum(max(total, 0))

            if not self.customer_combo.currentData():
                self.paid_amount_spin.setValue(total)
                self.paid_amount_spin.setEnabled(False)
            else:
                self.paid_amount_spin.setEnabled(True)
        except Exception as e:
            print(f"Toplam güncellenirken hata: {e}")
            self.total_label.setText("Toplam: 0.00 TL")

    def get_sale_items(self):
        items = []
        try:
            for row in range(self.products_table.rowCount()):
                # Her item'ı güvenli şekilde al
                item_0 = self.products_table.item(row, 0)
                item_1 = self.products_table.item(row, 1)
                item_2 = self.products_table.item(row, 2)
                item_3 = self.products_table.item(row, 3)

                if not item_0 or not item_1 or not item_2 or not item_3:
                    continue

                product_id = item_0.data(Qt.UserRole)
                if not product_id:
                    continue

                try:
                    quantity = int(item_1.text())
                    unit_price = float(item_2.text())
                    discount_rate = float(item_3.text())

                    if quantity <= 0 or unit_price < 0 or discount_rate < 0:
                        continue

                    items.append({
                        'product_id': product_id,
                        'quantity': quantity,
                        'unit_price': unit_price,
                        'discount_rate': discount_rate
                    })
                except (ValueError, TypeError) as e:
                    print(f"Satır {row} işlenirken hata: {e}")
                    continue
        except Exception as e:
            raise Exception(f"Satış öğeleri alınırken hata: {str(e)}")

        return items

    def accept(self):
        if self.products_table.rowCount() == 0:
            QMessageBox.warning(self, "Uyarı", "En az bir ürün ekleyin!")
            return

        try:
            sale_items = self.get_sale_items()
            if not sale_items or len(sale_items) == 0:
                QMessageBox.warning(self, "Uyarı", "Geçerli ürün bulunamadı!")
                return

            customer_id = self.customer_combo.currentData()

            # Toplam tutarı güvenli şekilde al
            try:
                total_text = self.total_label.text()
                total = float(total_text.split()[-2])
            except (ValueError, IndexError):
                QMessageBox.warning(self, "Uyarı", "Toplam tutar hesaplanamadı!")
                return

            paid_amount = float(self.paid_amount_spin.value())

            if paid_amount < 0:
                QMessageBox.warning(self, "Uyarı", "Ödenen tutar negatif olamaz!")
                return

            if not customer_id and paid_amount < total:
                QMessageBox.warning(self, "Uyarı", "Müşteri seçilmeden borçlu satış yapılamaz!")
                return

            payment_method = self.payment_method_combo.currentText()
            if not payment_method:
                payment_method = 'Nakit'

            # Kasiyer seçimi ve şifre kontrolü
            if not self.verified_cashier_id:
                QMessageBox.warning(self, "Uyarı", "Lütfen bir kasiyer seçin ve şifresini girin!")
                return

            employee_id = self.verified_cashier_id

            Sale.create(
                customer_id=customer_id,
                sale_items=sale_items,
                payment_method=payment_method,
                paid_amount=paid_amount,
                employee_id=employee_id,
                notes=self.notes_input.text() or None
            )

            QMessageBox.information(self, "Başarılı", "Satış başarıyla kaydedildi.")
            super().accept()

        except ValueError as e:
            QMessageBox.warning(self, "Uyarı", f"Geçersiz değer: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Satış kaydedilirken hata oluştu: {str(e)}")


    def show_ip_settings_dialog(self):
        current_ip = self.settings.value('ip_address', '')
        ip_address, ok = QInputDialog.getText(
            self,
            "IP Webcam Ayarları",
            "Lütfen IP Webcam uygulamasının IP adresini girin (örn: 192.168.1.100):",
            QLineEdit.Normal,
            current_ip
        )
        if ok and ip_address:
            self.settings.setValue('ip_address', ip_address)
            QMessageBox.information(self, "Başarılı", "IP adresi kaydedildi.")
        elif ok and not ip_address:
            QMessageBox.warning(self, "Uyarı", "IP adresi boş bırakılamaz.")

class SaleDetailsDialog(QDialog):
    def __init__(self, parent=None, sale=None):
        super().__init__(parent)
        self.sale = sale
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle(f"Satış Detayı #{self.sale['id']}")
        layout = QVBoxLayout(self)

        # Genel bilgiler
        info_layout = QFormLayout()
        info_layout.addRow("Müşteri:", QLabel(self.sale.get('customer_name', '-')))
        info_layout.addRow("Tarih:", QLabel(str(self.sale['sale_date'])))
        info_layout.addRow("Toplam Tutar:", QLabel(f"{self.sale['total_amount']:.2f} TL"))
        info_layout.addRow("Ödenen:", QLabel(f"{self.sale['paid_amount']:.2f} TL"))
        info_layout.addRow("Kalan:", QLabel(f"{self.sale['remaining_amount']:.2f} TL"))
        info_layout.addRow("Ödeme Yöntemi:", QLabel(self.sale['payment_method']))

        # Ürün tablosu
        products_table = QTableWidget()
        products_table.setColumnCount(5)
        products_table.setHorizontalHeaderLabels([
            "Ürün", "Miktar", "Birim Fiyat", "İndirim", "Toplam"
        ])
        products_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        products_table.setEditTriggers(QTableWidget.NoEditTriggers)

        details = self.sale.get('details', [])
        if not details:
            details = []

        for row, detail in enumerate(details):
            if not detail:
                continue
            try:
                products_table.insertRow(row)
                products_table.setItem(row, 0, QTableWidgetItem(str(detail.get('product_name', '-'))))
                products_table.setItem(row, 1, QTableWidgetItem(str(detail.get('quantity', 0))))
                products_table.setItem(row, 2, QTableWidgetItem(f"{float(detail.get('unit_price', 0)):.2f}"))
                products_table.setItem(row, 3, QTableWidgetItem(f"{float(detail.get('discount_rate', 0)):.1f}%"))
                products_table.setItem(row, 4, QTableWidgetItem(f"{float(detail.get('total_price', 0)):.2f}"))
            except (KeyError, ValueError, TypeError) as e:
                print(f"Detay {row} yüklenirken hata: {e}")
                continue

        # Not
        if self.sale.get('notes'):
            info_layout.addRow("Not:", QLabel(self.sale['notes']))

        layout.addLayout(info_layout)
        layout.addWidget(products_table)

        # Kapat butonu
        close_button = QPushButton("Kapat")
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
