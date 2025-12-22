from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
                            QMessageBox, QHeaderView, QDialog, QFormLayout,
                            QDialogButtonBox, QMenu, QAbstractItemView)
from PyQt5.QtCore import Qt
from src.models.customer import Customer
from src.models.employee import Employee # Yeni eklendi
from src.ui.employee_window import AdminPasswordDialog # Yeni eklendi

class CustomerWindow(QWidget):
    def __init__(self, user_role='Kasiyer'): # user_role eklendi
        super().__init__()
        self.user_role = user_role # Rolü sakla
        self.init_ui()
        self.load_customers()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Üst kısım - Arama ve Ekle butonu
        top_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Müşteri Ara...")
        self.search_input.textChanged.connect(self.search_customers)

        add_button = QPushButton("Yeni Müşteri")
        add_button.clicked.connect(self.show_add_dialog)

        top_layout.addWidget(self.search_input)
        top_layout.addWidget(add_button)

        # Tablo
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Sil", "ID", "Ad", "Telefon", "E-posta", "Adres", "Vergi No"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.doubleClicked.connect(self.show_edit_dialog)

        layout.addLayout(top_layout)
        layout.addWidget(self.table)

    def show_context_menu(self, position):
        """Sağ tıklama menüsü göster"""
        if self.table.itemAt(position) is None:
            return

        row = self.table.itemAt(position).row()
        customer_id = int(self.table.item(row, 1).text())

        menu = QMenu(self)

        if Employee.is_admin(self.user_role):
            edit_action = menu.addAction("Düzenle")
            delete_action = menu.addAction("Sil")

            edit_action.triggered.connect(lambda: self.show_edit_dialog_by_id(customer_id))
            delete_action.triggered.connect(lambda: self.delete_customer(customer_id))

        menu.exec_(self.table.viewport().mapToGlobal(position))

    def show_edit_dialog_by_id(self, customer_id):
        """ID'ye göre düzenleme dialogunu göster"""
        customer = Customer.get_by_id(customer_id)

        if customer:
            dialog = CustomerDialog(self, customer, user_role=self.user_role) # user_role ilet
            if dialog.exec_():
                try:
                    Customer.update(
                        customer_id=customer_id,
                        name=dialog.name_input.text() or '',
                        phone=dialog.phone_input.text() or None,
                        email=dialog.email_input.text() or None,
                        address=dialog.address_input.text() or None,
                        tax_number=dialog.tax_number_input.text() or None
                    )
                    self.load_customers()
                    QMessageBox.information(self, "Başarılı", "Müşteri başarıyla güncellendi.")
                except Exception as e:
                    QMessageBox.critical(self, "Hata", f"Müşteri güncellenirken hata oluştu: {str(e)}")
            else:
                QMessageBox.warning(self, "Uyarı", "Müşteri bulunamadı!")

    def delete_customer(self, customer_id):
        """Müşteriyi silme işlemi"""
        reply = QMessageBox.question(
            self, "Müşteriyi Sil",
            "Müşteriyi silmek istediğinizden emin misiniz? Bu işlem geri alınamaz.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                Customer.delete(customer_id)
                QMessageBox.information(self, "Başarılı", "Müşteri başarıyla silindi.")
                self.load_customers()
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Müşteri silinirken hata oluştu: {str(e)}")

    def load_customers(self):
        try:
            customers = Customer.get_all()
            self.table.setRowCount(len(customers))

            for row, customer in enumerate(customers):
                delete_btn = QPushButton("Sil")
                delete_btn.setFixedWidth(40) # Genişliği ayarla
                delete_btn.setStyleSheet("background-color: red; color: white;") # Rengi ayarla
                delete_btn.clicked.connect(lambda checked, cust_id=customer['id']: self.delete_customer(cust_id))
                self.table.setCellWidget(row, 0, delete_btn)

                self.table.setItem(row, 1, QTableWidgetItem(str(customer['id'])))
                self.table.setItem(row, 2, QTableWidgetItem(customer['name']))
                self.table.setItem(row, 3, QTableWidgetItem(customer['phone'] or ''))
                self.table.setItem(row, 4, QTableWidgetItem(customer['email'] or ''))
                self.table.setItem(row, 5, QTableWidgetItem(customer['address'] or ''))
                self.table.setItem(row, 6, QTableWidgetItem(customer['tax_number'] or ''))
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Müşteriler yüklenirken hata oluştu: {str(e)}")

    def search_customers(self):
        query = self.search_input.text().strip()
        if query:
            customers = Customer.search(query)
        else:
            customers = Customer.get_all()

        self.table.setRowCount(len(customers))
        for row, customer in enumerate(customers):
            delete_btn = QPushButton("Sil")
            delete_btn.setFixedWidth(40)
            delete_btn.setStyleSheet("background-color: red; color: white;")
            delete_btn.clicked.connect(lambda checked, cust_id=customer['id']: self.delete_customer(cust_id))
            self.table.setCellWidget(row, 0, delete_btn)

            self.table.setItem(row, 1, QTableWidgetItem(str(customer['id'])))
            self.table.setItem(row, 2, QTableWidgetItem(customer['name']))
            self.table.setItem(row, 3, QTableWidgetItem(customer['phone'] or ''))
            self.table.setItem(row, 4, QTableWidgetItem(customer['email'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(customer['address'] or ''))
            self.table.setItem(row, 6, QTableWidgetItem(customer['tax_number'] or ''))

    def show_add_dialog(self):
        dialog = CustomerDialog(self, user_role=self.user_role)
        if dialog.exec_():
            try:
                Customer.create(
                    name=dialog.name_input.text() or '',
                    phone=dialog.phone_input.text() or None,
                    email=dialog.email_input.text() or None,
                    address=dialog.address_input.text() or None,
                    tax_number=dialog.tax_number_input.text() or None
                )
                self.load_customers()
                QMessageBox.information(self, "Başarılı", "Müşteri başarıyla eklendi.")
            except ValueError as e:
                QMessageBox.warning(self, "Uyarı", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Müşteri eklenirken hata oluştu: {str(e)}")

    def show_edit_dialog(self, index):
        try:
            item = self.table.item(index.row(), 1)
            if not item or not item.text():
                QMessageBox.warning(self, "Uyarı", "Müşteri bilgisi alınamadı!")
                return

            customer_id = int(item.text())
            self.show_edit_dialog_by_id(customer_id)
        except (ValueError, TypeError) as e:
            QMessageBox.warning(self, "Uyarı", f"Geçersiz müşteri ID: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Müşteri düzenlenirken hata: {str(e)}")

from PyQt5.QtWidgets import QDialog, QFormLayout, QDialogButtonBox

class CustomerDialog(QDialog):
    def __init__(self, parent=None, customer=None, user_role='Kasiyer'): # user_role eklendi
        super().__init__(parent)
        self.customer = customer
        self.user_role = user_role # Rolü sakla
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Müşteri " + ("Düzenle" if self.customer else "Ekle"))
        layout = QFormLayout(self)

        # Form alanları
        self.name_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.address_input = QLineEdit()
        self.tax_number_input = QLineEdit()

        # Eğer müşteri varsa bilgileri doldur
        if self.customer:
            self.name_input.setText(self.customer['name'])
            self.phone_input.setText(self.customer['phone'] or '')
            self.email_input.setText(self.customer['email'] or '')
            self.address_input.setText(self.customer['address'] or '')
            self.tax_number_input.setText(self.customer['tax_number'] or '')

        # Form alanlarını ekle
        layout.addRow("Ad:", self.name_input)
        layout.addRow("Telefon:", self.phone_input)
        layout.addRow("E-posta:", self.email_input)
        layout.addRow("Adres:", self.address_input)
        layout.addRow("Vergi No:", self.tax_number_input)

        # Butonlar
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def validate(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Uyarı", "Müşteri adı boş olamaz!")
            return False
        return True

    def accept(self):
        if not self.validate():
            return

        # Eğer kullanıcı admin değilse ve bir güncelleme veya ekleme yapmaya çalışıyorsa
        if not Employee.is_admin(self.user_role):
            dialog = AdminPasswordDialog(self)
            if dialog.exec_() != QDialog.Accepted:
                QMessageBox.warning(self, "Yetkilendirme Başarısız", "Bu işlemi yapmak için yönetici yetkisi gerekiyor.")
                return # Admin şifresi girilmezse işlemi iptal et
        
        super().accept()