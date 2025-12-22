from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QLineEdit, QTableWidget, QTableWidgetItem,
                            QMessageBox, QHeaderView, QDialog, QFormLayout,
                            QDialogButtonBox, QAbstractItemView)
from PyQt5.QtCore import Qt
from src.models.product import Product
from src.models.employee import Employee
from src.ui.employee_window import AdminPasswordDialog

class CategoryWindow(QWidget):
    def __init__(self, user_role='Kasiyer'):
        super().__init__()
        self.user_role = user_role
        self.init_ui()
        self.load_categories()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Üst kısım - Arama ve Ekle butonu
        top_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Kategori Ara...")
        self.search_input.textChanged.connect(self.search_categories)

        add_button = QPushButton("Yeni Kategori")
        add_button.clicked.connect(self.show_add_dialog)

        top_layout.addWidget(self.search_input)
        top_layout.addWidget(add_button)

        # Tablo
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "Sil", "ID", "Ad", "Açıklama", "Ürün Sayısı", "Toplam Stok"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows) # Yeni eklendi
        self.table.setContextMenuPolicy(Qt.CustomContextMenu) # Yeni eklendi
        self.table.customContextMenuRequested.connect(self.show_context_menu) # Yeni eklendi
        self.table.doubleClicked.connect(self.show_edit_dialog)

        # İstatistik özeti
        stats_layout = QHBoxLayout()
        self.total_categories_label = QLabel("Toplam Kategori: 0")
        self.total_products_label = QLabel("Toplam Ürün: 0")
        stats_layout.addWidget(self.total_categories_label)
        stats_layout.addWidget(self.total_products_label)

        # Layout'a ekle
        layout.addLayout(top_layout)
        layout.addWidget(self.table)
        layout.addLayout(stats_layout)

    def show_context_menu(self, position):
        """Sağ tıklama menüsü göster"""
        if self.table.itemAt(position) is None:
            return

        row = self.table.itemAt(position).row()
        category_id = int(self.table.item(row, 1).text())

        menu = QMenu(self)

        if Employee.is_admin(self.user_role):
            edit_action = menu.addAction("Düzenle")
            delete_action = menu.addAction("Sil")

            edit_action.triggered.connect(lambda: self.show_edit_dialog_by_id(category_id))
            delete_action.triggered.connect(lambda: self.delete_category(category_id))

        menu.exec_(self.table.viewport().mapToGlobal(position))

    def show_edit_dialog_by_id(self, category_id):
        """ID'ye göre düzenleme dialogunu göster"""
        category = Product.get_category_by_id(category_id)
        if category:
            dialog = CategoryDialog(self, category, user_role=self.user_role) # user_role ilet
            if dialog.exec_():
                try:
                    category_data = dialog.get_category_data()
                    Product.update_category(category_id=category_id, **category_data)
                    self.load_categories()
                    QMessageBox.information(self, "Başarılı", "Kategori başarıyla güncellendi.")
                except Exception as e:
                    QMessageBox.critical(self, "Hata", f"Kategori güncellenirken hata oluştu: {str(e)}")
        else:
            QMessageBox.warning(self, "Uyarı", "Kategori bulunamadı!")

    def delete_category(self, category_id):
        """Kategoriyi silme işlemi"""
        reply = QMessageBox.question(
            self, "Kategoriyi Sil",
            "Kategoriyi silmek istediğinizden emin misiniz? Bu işlem geri alınamaz.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            try:
                Product.delete_category(category_id)
                QMessageBox.information(self, "Başarılı", "Kategori başarıyla silindi.")
                self.load_categories()
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Kategori silinirken hata oluştu: {str(e)}")

    def load_categories(self):
        try:
            categories = Product.get_category_statistics()
            print(f"DEBUG: Yüklenen kategoriler: {categories}") # Debug
            self.table.setRowCount(len(categories))

            total_products = 0
            for row, category in enumerate(categories):
                print(f"DEBUG: Kategori ({row}): {category}") # Debug
                
                delete_btn = QPushButton("Sil")
                delete_btn.setFixedWidth(40) # Genişliği ayarla
                delete_btn.setStyleSheet("background-color: red; color: white;") # Rengi ayarla
                delete_btn.clicked.connect(lambda checked, cat_id=category['category_id']: self.delete_category(cat_id))
                self.table.setCellWidget(row, 0, delete_btn)

                self.table.setItem(row, 1, QTableWidgetItem(str(category['category_id'])))
                self.table.setItem(row, 2, QTableWidgetItem(category['category_name']))
                self.table.setItem(row, 3, QTableWidgetItem(category.get('description', '')))
                self.table.setItem(row, 4, QTableWidgetItem(str(category['total_products'])))
                self.table.setItem(row, 5, QTableWidgetItem(str(category['total_stock'])))
                total_products += category['total_products']

            # İstatistikleri güncelle
            self.total_categories_label.setText(f"Toplam Kategori: {len(categories)}")
            self.total_products_label.setText(f"Toplam Ürün: {total_products}")

        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Kategoriler yüklenirken hata oluştu: {str(e)}")

    def search_categories(self):
        query = self.search_input.text().strip()
        for row in range(self.table.rowCount()):
            show = False
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item and query.lower() in item.text().lower():
                    show = True
                    break
            self.table.setRowHidden(row, not show)

    def show_add_dialog(self):
        dialog = CategoryDialog(self, user_role=self.user_role)
        if dialog.exec_():
            try:
                category_data = dialog.get_category_data()
                Product.create_category(**category_data)
                self.load_categories()
                QMessageBox.information(self, "Başarılı", "Kategori başarıyla eklendi.")
            except Exception as e:
                QMessageBox.critical(self, "Hata", str(e))

    def show_edit_dialog(self, index):
        try:
            item = self.table.item(index.row(), 1)
            if not item or not item.text():
                QMessageBox.warning(self, "Uyarı", "Kategori bilgisi alınamadı!")
                return

            category_id = int(item.text())
            category = Product.get_category_by_id(category_id)

            if category:
                dialog = CategoryDialog(self, category, user_role=self.user_role)
                if dialog.exec_():
                    try:
                        category_data = dialog.get_category_data()
                        Product.update_category(category_id=category_id, **category_data)
                        self.load_categories()
                        QMessageBox.information(self, "Başarılı", "Kategori başarıyla güncellendi.")
                    except Exception as e:
                        QMessageBox.critical(self, "Hata", f"Kategori güncellenirken hata oluştu: {str(e)}")
            else:
                QMessageBox.warning(self, "Uyarı", "Kategori bulunamadı!")
        except (ValueError, TypeError) as e:
            QMessageBox.warning(self, "Uyarı", f"Geçersiz kategori ID: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Kategori düzenlenirken hata: {str(e)}")

class CategoryDialog(QDialog):
    def __init__(self, parent=None, category=None, user_role='Kasiyer'):
        super().__init__(parent)
        self.category = category
        self.user_role = user_role
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Kategori " + ("Düzenle" if self.category else "Ekle"))
        layout = QFormLayout(self)

        # Form alanları
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Kategori adı giriniz...")

        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Açıklama giriniz...")

        # Eğer kategori varsa bilgileri doldur
        if self.category:
            self.name_input.setText(self.category['name'])
            self.description_input.setText(self.category.get('description', ''))

        # Form alanlarını ekle
        layout.addRow("Ad:", self.name_input)
        layout.addRow("Açıklama:", self.description_input)

        # Butonlar
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def validate(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Uyarı", "Kategori adı boş olamaz!")
            return False
        return True

    def get_category_data(self):
        return {
            'name': self.name_input.text().strip(),
            'description': self.description_input.text().strip()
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
