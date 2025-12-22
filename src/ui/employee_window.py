from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
                            QMessageBox, QHeaderView, QDialog, QFormLayout,
                            QDialogButtonBox, QDoubleSpinBox, QDateEdit, QCheckBox,
                            QMenu, QAbstractItemView)
from PyQt5.QtCore import Qt, QDate
from src.models.employee import Employee

class EmployeeWindow(QWidget):
    def __init__(self, user_role='Kasiyer'): # Varsayılan olarak Kasiyer rolü
        super().__init__()
        self.user_role = user_role
        self.init_ui()
        self.load_employees()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Üst kısım - Arama ve Ekle butonu
        top_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Çalışan Ara...")
        self.search_input.textChanged.connect(self.search_employees)

        add_button = QPushButton("Yeni Çalışan")
        add_button.clicked.connect(self.show_add_dialog)

        top_layout.addWidget(self.search_input)
        top_layout.addWidget(add_button)

        # Admin değilse Yeni Çalışan butonunu devre dışı bırak

        # Tablo
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "Sil", "ID", "Ad", "Kullanıcı Adı", "Telefon", "E-posta", "Pozisyon", "Maaş", "Durum", "İşe Giriş"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.doubleClicked.connect(self.show_edit_dialog)

        layout.addLayout(top_layout)
        layout.addWidget(self.table)

    def load_employees(self):
        try:
            employees = Employee.get_all()
            self.table.setRowCount(len(employees))

            for row, employee in enumerate(employees):
                delete_btn = QPushButton("Sil")
                delete_btn.setFixedWidth(40) # Genişliği ayarla
                delete_btn.setStyleSheet("background-color: red; color: white;") # Rengi ayarla
                delete_btn.clicked.connect(lambda checked, emp_id=employee['id']: self.delete_employee(emp_id))
                self.table.setCellWidget(row, 0, delete_btn)

                self.table.setItem(row, 1, QTableWidgetItem(str(employee['id'])))
                self.table.setItem(row, 2, QTableWidgetItem(employee['name']))
                self.table.setItem(row, 3, QTableWidgetItem(employee.get('username') or '-'))
                self.table.setItem(row, 4, QTableWidgetItem(employee['phone'] or ''))
                self.table.setItem(row, 5, QTableWidgetItem(employee['email'] or ''))
                self.table.setItem(row, 6, QTableWidgetItem(employee['position'] or ''))
                self.table.setItem(row, 7, QTableWidgetItem(f"{employee['salary']:.2f}" if employee['salary'] else ''))
                status = "Aktif" if employee.get('is_active', True) else "Pasif"
                self.table.setItem(row, 8, QTableWidgetItem(status))
                self.table.setItem(row, 9, QTableWidgetItem(str(employee['hire_date'])))
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Çalışanlar yüklenirken hata oluştu: {str(e)}")

    def search_employees(self):
        query = self.search_input.text().strip()
        if query:
            employees = Employee.search(query)
        else:
            employees = Employee.get_all()

        self.table.setRowCount(len(employees))
        for row, employee in enumerate(employees):
            delete_btn = QPushButton("Sil")
            delete_btn.setFixedWidth(40)
            delete_btn.setStyleSheet("background-color: red; color: white;")
            delete_btn.clicked.connect(lambda checked, emp_id=employee['id']: self.delete_employee(emp_id))
            self.table.setCellWidget(row, 0, delete_btn)

            self.table.setItem(row, 1, QTableWidgetItem(str(employee['id'])))
            self.table.setItem(row, 2, QTableWidgetItem(employee['name']))
            self.table.setItem(row, 3, QTableWidgetItem(employee.get('username') or '-'))
            self.table.setItem(row, 4, QTableWidgetItem(employee['phone'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(employee['email'] or ''))
            self.table.setItem(row, 6, QTableWidgetItem(employee['position'] or ''))
            self.table.setItem(row, 7, QTableWidgetItem(f"{employee['salary']:.2f}" if employee['salary'] else ''))
            status = "Aktif" if employee.get('is_active', True) else "Pasif"
            self.table.setItem(row, 8, QTableWidgetItem(status))
            self.table.setItem(row, 9, QTableWidgetItem(str(employee['hire_date'])))
    def show_context_menu(self, position):
        """Sağ tıklama menüsü göster"""
        if self.table.itemAt(position) is None:
            return

        row = self.table.itemAt(position).row()
        employee_id = int(self.table.item(row, 1).text())
        employee = Employee.get_by_id(employee_id)

        menu = QMenu(self)

        # Sadece adminler düzenleme, şifre sıfırlama ve durum değiştirme yapabilir
        if Employee.is_admin(self.user_role):
            edit_action = menu.addAction("Düzenle")
            edit_action.triggered.connect(lambda: self.show_edit_dialog_by_row(row))

            menu.addSeparator()

            if employee.get('username'):
                reset_password_action = menu.addAction("Şifre Sıfırla")
                reset_password_action.triggered.connect(lambda: self.show_reset_password_dialog(employee_id))

            menu.addSeparator()

            is_active = employee.get('is_active', True)
            status_text = "Pasif Yap" if is_active else "Aktif Yap"
            status_action = menu.addAction(status_text)
            status_action.triggered.connect(lambda: self.toggle_employee_status(employee_id, not is_active))

            menu.addSeparator()

            delete_action = menu.addAction("Sil")
            delete_action.triggered.connect(lambda: self.delete_employee(employee_id))

        menu.exec_(self.table.viewport().mapToGlobal(position))

    def delete_employee(self, employee_id):
        """Çalışanı silme işlemi"""
        reply = QMessageBox.question(
            self, "Çalışanı Sil",
            "Çalışanı silmek istediğinizden emin misiniz? Bu işlem geri alınamaz.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                Employee.delete(employee_id)
                QMessageBox.information(self, "Başarılı", "Çalışan başarıyla silindi.")
                self.load_employees()
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Çalışan silinirken hata oluştu: {str(e)}")

    def show_reset_password_dialog(self, employee_id):
        """Şifre sıfırlama dialogu"""
        dialog = ResetPasswordDialog(self, employee_id)
        if dialog.exec_():
            try:
                Employee.reset_password(employee_id, dialog.new_password_input.text())
                QMessageBox.information(self, "Başarılı", "Şifre başarıyla sıfırlandı.")
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Şifre sıfırlanırken hata oluştu: {str(e)}")

    def toggle_employee_status(self, employee_id, is_active):
        """Çalışan aktiflik durumunu değiştir"""
        try:
            Employee.update_status(employee_id, is_active)
            status_text = "aktif" if is_active else "pasif"
            QMessageBox.information(self, "Başarılı", f"Çalışan durumu {status_text} olarak güncellendi.")
            self.load_employees()
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Durum güncellenirken hata oluştu: {str(e)}")

    def show_add_dialog(self):
        dialog = EmployeeDialog(self)
        if dialog.exec_():
            try:
                # Eğer kullanıcı adı ve şifre varsa kasiyer olarak oluştur
                if dialog.username_input.text().strip() and dialog.password_input.text():
                    Employee.create_cashier(
                        name=dialog.name_input.text(),
                        username=dialog.username_input.text(),
                        password=dialog.password_input.text(),
                        phone=dialog.phone_input.text() or None,
                        email=dialog.email_input.text() or None,
                        address=None,
                        position=dialog.position_input.text() or 'Kasiyer',
                        salary=dialog.salary_input.value() if dialog.salary_input.value() > 0 else None,
                        hire_date=dialog.hire_date_input.date().toPyDate()
                    )
                else:
                    # Normal çalışan olarak oluştur
                    Employee.create(
                        name=dialog.name_input.text(),
                        phone=dialog.phone_input.text() or None,
                        email=dialog.email_input.text() or None,
                        address=None,
                        position=dialog.position_input.text() or None,
                        salary=dialog.salary_input.value() if dialog.salary_input.value() > 0 else None,
                        hire_date=dialog.hire_date_input.date().toPyDate()
                    )
                self.load_employees()
                QMessageBox.information(self, "Başarılı", "Çalışan başarıyla eklendi.")
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Çalışan eklenirken hata oluştu: {str(e)}")

    def show_edit_dialog(self, index):
        """Düzenleme dialogunu göster (double click)"""
        row = index.row()
        self.show_edit_dialog_by_row(row)

    def show_edit_dialog_by_row(self, row):
        employee_id = int(self.table.item(row, 1).text())
        employee = Employee.get_by_id(employee_id)

        if employee:
            dialog = EmployeeDialog(self, employee)
            if dialog.exec_():
                try:
                    Employee.update(
                        employee_id=employee_id,
                        name=dialog.name_input.text(),
                        phone=dialog.phone_input.text() or None,
                        email=dialog.email_input.text() or None,
                        address=None,
                        position=dialog.position_input.text() or None,
                        salary=dialog.salary_input.value() if dialog.salary_input.value() > 0 else None,
                        hire_date=dialog.hire_date_input.date().toPyDate(),
                        password=dialog.password_input.text() if dialog.password_input.text() else None
                    )
                    self.load_employees()
                    QMessageBox.information(self, "Başarılı", "Çalışan başarıyla güncellendi.")
                except Exception as e:
                    QMessageBox.critical(self, "Hata", f"Çalışan güncellenirken hata oluştu: {str(e)}")

class EmployeeDialog(QDialog):
    def __init__(self, parent=None, employee=None, user_role='Kasiyer'):
        super().__init__(parent)
        self.employee = employee
        self.user_role = user_role
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Çalışan " + ("Düzenle" if self.employee else "Ekle"))
        layout = QFormLayout(self)

        # Form alanları
        self.name_input = QLineEdit()
        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.position_input = QLineEdit()
        self.salary_input = QDoubleSpinBox()
        self.salary_input.setMaximum(100000)
        self.salary_input.setDecimals(2)

        self.hire_date_input = QDateEdit()
        self.hire_date_input.setCalendarPopup(True)
        self.hire_date_input.setDate(QDate.currentDate())

        # Eğer çalışan varsa bilgileri doldur
        if self.employee:
            self.name_input.setText(self.employee['name'])
            self.username_input.setText(self.employee.get('username') or '')
            self.username_input.setReadOnly(True)  # Kullanıcı adı değiştirilemez
            self.password_input.setPlaceholderText("Değiştirmek için yeni şifre girin")
            self.phone_input.setText(self.employee['phone'] or '')
            self.email_input.setText(self.employee['email'] or '')
            self.position_input.setText(self.employee['position'] or '')
            if self.employee['salary']:
                self.salary_input.setValue(float(self.employee['salary']))
            if self.employee['hire_date']:
                self.hire_date_input.setDate(QDate.fromString(str(self.employee['hire_date']), Qt.ISODate))
        else:
            self.password_input.setPlaceholderText("Kasiyer için şifre girin (zorunlu)")

        # Form alanlarını ekle
        layout.addRow("Ad:", self.name_input)
        layout.addRow("Kullanıcı Adı:", self.username_input)
        layout.addRow("Şifre:", self.password_input)
        layout.addRow("Telefon:", self.phone_input)
        layout.addRow("E-posta:", self.email_input)
        layout.addRow("Pozisyon:", self.position_input)
        layout.addRow("Maaş:", self.salary_input)
        layout.addRow("İşe Giriş:", self.hire_date_input)

        # Butonlar
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def check_salary_change(self):
        if self.employee and self.salary_input.value() != float(self.original_salary):
            dialog = AdminPasswordDialog(self)
            if dialog.exec_() != QDialog.Accepted:
                QMessageBox.warning(self, "Yetkilendirme Başarısız", "Maaş değişikliği için yönetici yetkisi gerekiyor.")
                self.salary_input.setValue(float(self.original_salary)) # Değişikliği geri al

    def validate(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Uyarı", "Çalışan adı boş olamaz!")
            return False
        if not self.employee and self.username_input.text().strip() and not self.password_input.text():
            QMessageBox.warning(self, "Uyarı", "Kullanıcı adı girildiyse şifre de girilmelidir!")
            return False
        if not self.employee and self.username_input.text().strip() and len(self.password_input.text()) < 4:
            QMessageBox.warning(self, "Uyarı", "Kasiyer şifresi en az 4 karakter olmalıdır!")
            return False
        return True

    def accept(self):
        if self.validate():
            super().accept()

class ResetPasswordDialog(QDialog):
    def __init__(self, parent=None, employee_id=None):
        super().__init__(parent)
        self.employee_id = employee_id
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Şifre Sıfırla")
        layout = QFormLayout(self)

        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.Password)
        self.new_password_input.setPlaceholderText("Yeni şifreyi girin")

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setPlaceholderText("Yeni şifreyi tekrar girin")

        layout.addRow("Yeni Şifre:", self.new_password_input)
        layout.addRow("Şifre Tekrar:", self.confirm_password_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def validate(self):
        if not self.new_password_input.text():
            QMessageBox.warning(self, "Uyarı", "Şifre boş olamaz!")
            return False
        if self.new_password_input.text() != self.confirm_password_input.text():
            QMessageBox.warning(self, "Uyarı", "Şifreler eşleşmiyor!")
            return False
        if len(self.new_password_input.text()) < 4:
            QMessageBox.warning(self, "Uyarı", "Şifre en az 4 karakter olmalıdır!")
            return False
        return True

    def accept(self):
        if self.validate():
            super().accept()

class AdminPasswordDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Yönetici Şifresi Girin")
        self.setModal(True)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Yönetici Şifresi")
        layout.addWidget(self.password_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self)
        buttons.accepted.connect(self.check_admin_password)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def check_admin_password(self):
        admin_password = self.password_input.text()
        admin_username = "admin" # Varsayılan admin kullanıcı adı
        
        auth_result = Employee.authenticate(admin_username, admin_password)
        if auth_result.get('success') and auth_result.get('role') == 'Admin':
            self.accept()
        else:
            QMessageBox.warning(self, "Hata", "Yanlış yönetici şifresi.")