from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
                            QMessageBox, QHeaderView)
from PyQt5.QtCore import Qt
from src.models.customer import Customer

class CustomerWindow(QWidget):
    def __init__(self):
        super().__init__()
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
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID", "Ad", "Telefon", "E-posta", "Adres", "Vergi No"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.doubleClicked.connect(self.show_edit_dialog)

        layout.addLayout(top_layout)
        layout.addWidget(self.table)

    def load_customers(self):
        try:
            customers = Customer.get_all()
            self.table.setRowCount(len(customers))

            for row, customer in enumerate(customers):
                self.table.setItem(row, 0, QTableWidgetItem(str(customer['id'])))
                self.table.setItem(row, 1, QTableWidgetItem(customer['name']))
                self.table.setItem(row, 2, QTableWidgetItem(customer['phone'] or ''))
                self.table.setItem(row, 3, QTableWidgetItem(customer['email'] or ''))
                self.table.setItem(row, 4, QTableWidgetItem(customer['address'] or ''))
                self.table.setItem(row, 5, QTableWidgetItem(customer['tax_number'] or ''))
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
            self.table.setItem(row, 0, QTableWidgetItem(str(customer['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(customer['name']))
            self.table.setItem(row, 2, QTableWidgetItem(customer['phone'] or ''))
            self.table.setItem(row, 3, QTableWidgetItem(customer['email'] or ''))
            self.table.setItem(row, 4, QTableWidgetItem(customer['address'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(customer['tax_number'] or ''))

    def show_add_dialog(self):
        dialog = CustomerDialog(self)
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
            item = self.table.item(index.row(), 0)
            if not item or not item.text():
                QMessageBox.warning(self, "Uyarı", "Müşteri bilgisi alınamadı!")
                return

            customer_id = int(item.text())
            customer = Customer.get_by_id(customer_id)

            if customer:
                dialog = CustomerDialog(self, customer)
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
        except (ValueError, TypeError) as e:
            QMessageBox.warning(self, "Uyarı", f"Geçersiz müşteri ID: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Müşteri düzenlenirken hata: {str(e)}")

from PyQt5.QtWidgets import QDialog, QFormLayout, QDialogButtonBox

class CustomerDialog(QDialog):
    def __init__(self, parent=None, customer=None):
        super().__init__(parent)
        self.customer = customer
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
        if self.validate():
            super().accept()
