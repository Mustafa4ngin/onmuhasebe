from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QTableWidget, QTableWidgetItem, QComboBox,
                            QHeaderView, QGroupBox, QGridLayout)
from PyQt5.QtCore import Qt
from PyQt5.QtChart import QChart, QChartView, QBarSeries, QBarSet, QBarCategoryAxis, QValueAxis
from datetime import datetime, timedelta
from src.models.product import Product

class StatisticsWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_statistics()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # Üst kısım - Periyot seçimi
        top_layout = QHBoxLayout()
        self.period_combo = QComboBox()
        self.period_combo.addItems(["Günlük", "Haftalık", "Aylık", "Yıllık"])
        self.period_combo.currentIndexChanged.connect(self.load_statistics)
        top_layout.addWidget(QLabel("Periyot:"))
        top_layout.addWidget(self.period_combo)
        top_layout.addStretch()

        # Özet bilgiler
        summary_group = QGroupBox("Özet Bilgiler")
        summary_layout = QGridLayout()
        self.total_sales_label = QLabel("Toplam Satış: 0")
        self.total_revenue_label = QLabel("Toplam Gelir: 0.00 TL")
        self.total_products_label = QLabel("Toplam Ürün: 0")
        self.total_categories_label = QLabel("Toplam Kategori: 0")

        summary_layout.addWidget(self.total_sales_label, 0, 0)
        summary_layout.addWidget(self.total_revenue_label, 0, 1)
        summary_layout.addWidget(self.total_products_label, 1, 0)
        summary_layout.addWidget(self.total_categories_label, 1, 1)
        summary_group.setLayout(summary_layout)

        # Grafik
        self.chart_view = QChartView()
        self.chart_view.setMinimumHeight(300)

        # Tablolar
        tables_layout = QHBoxLayout()

        # Ürün satışları tablosu
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(4)
        self.products_table.setHorizontalHeaderLabels([
            "Ürün", "Kategori", "Satış Adedi", "Toplam Gelir"
        ])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Kategori satışları tablosu
        self.categories_table = QTableWidget()
        self.categories_table.setColumnCount(4)
        self.categories_table.setHorizontalHeaderLabels([
            "Kategori", "Ürün Sayısı", "Satış Adedi", "Toplam Gelir"
        ])
        self.categories_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        tables_layout.addWidget(self.products_table)
        tables_layout.addWidget(self.categories_table)

        # Layout'a ekle
        layout.addLayout(top_layout)
        layout.addWidget(summary_group)
        layout.addWidget(self.chart_view)
        layout.addLayout(tables_layout)

    def load_statistics(self):
        try:
            period = self.period_combo.currentText().lower()

            # Satış istatistiklerini yükle
            try:
                sales_stats = Product.get_sales_statistics(period)
                if not sales_stats:
                    sales_stats = []
            except Exception as e:
                print(f"Satış istatistikleri alınırken hata: {e}")
                sales_stats = []

            # Grafik güncelle
            self.update_chart(sales_stats)

            # Tabloları güncelle
            self.update_tables(sales_stats)

            # Özet bilgileri güncelle
            self.update_summary(sales_stats)

        except Exception as e:
            print(f"İstatistikler yüklenirken hata: {str(e)}")
            # Hata durumunda boş veriler göster
            self.update_chart([])
            self.update_tables([])
            self.update_summary([])

    def update_chart(self, stats):
        try:
            if not stats:
                stats = []

            chart = QChart()
            series = QBarSeries()

            # Verileri hazırla
            revenue_set = QBarSet("Gelir")
            categories = []

            for stat in stats:
                if not stat:
                    continue
                try:
                    revenue = float(stat.get('total_revenue', 0) or 0)
                    revenue_set.append(revenue)

                    period = stat.get('period')
                    if period:
                        if hasattr(period, 'strftime'):
                            categories.append(str(period.strftime('%d.%m.%Y')))
                        else:
                            categories.append(str(period))
                    else:
                        categories.append('-')
                except (ValueError, TypeError, AttributeError) as e:
                    print(f"İstatistik verisi işlenirken hata: {e}")
                    continue

            if len(categories) == 0:
                categories = ['Veri Yok']

            series.append(revenue_set)
            chart.addSeries(series)

            # Eksenleri ayarla
            axis_x = QBarCategoryAxis()
            axis_x.append(categories)
            chart.addAxis(axis_x, Qt.AlignBottom)
            series.attachAxis(axis_x)

            axis_y = QValueAxis()
            chart.addAxis(axis_y, Qt.AlignLeft)
            series.attachAxis(axis_y)

            chart.setTitle("Satış Gelirleri")
            chart.setAnimationOptions(QChart.SeriesAnimations)

            self.chart_view.setChart(chart)
        except Exception as e:
            print(f"Grafik güncellenirken hata: {e}")
            # Boş grafik göster
            chart = QChart()
            chart.setTitle("Satış Gelirleri (Veri yok)")
            self.chart_view.setChart(chart)

    def update_tables(self, stats):
        try:
            # Ürün tablosunu güncelle
            try:
                product_stats = Product.get_product_sales_statistics()
                if not product_stats:
                    product_stats = []
            except Exception as e:
                print(f"Ürün istatistikleri alınırken hata: {e}")
                product_stats = []

            self.products_table.setRowCount(len(product_stats))

            for row, stat in enumerate(product_stats):
                if not stat:
                    continue
                try:
                    item_product_name = QTableWidgetItem(str(stat.get('product_name', '-')))
                    item_product_name.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                    self.products_table.setItem(row, 0, item_product_name)

                    item_category_name = QTableWidgetItem(str(stat.get('category_name', '-')))
                    item_category_name.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                    self.products_table.setItem(row, 1, item_category_name)

                    item_quantity_sold = QTableWidgetItem(str(stat.get('total_quantity_sold', 0) or 0))
                    item_quantity_sold.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                    self.products_table.setItem(row, 2, item_quantity_sold)

                    revenue = float(stat.get('total_revenue', 0) or 0)
                    item_revenue = QTableWidgetItem(f"{revenue:.2f} TL")
                    item_revenue.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                    self.products_table.setItem(row, 3, item_revenue)
                except (KeyError, ValueError, TypeError) as e:
                    print(f"Ürün istatistiği {row} işlenirken hata: {e}")
                    continue

            # Kategori tablosunu güncelle
            try:
                category_stats = Product.get_category_sales_statistics()
                if not category_stats:
                    category_stats = []
            except Exception as e:
                print(f"Kategori istatistikleri alınırken hata: {e}")
                category_stats = []

            self.categories_table.setRowCount(len(category_stats))

            for row, stat in enumerate(category_stats):
                if not stat:
                    continue
                try:
                    item_category_name = QTableWidgetItem(str(stat.get('category_name', '-')))
                    item_category_name.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                    self.categories_table.setItem(row, 0, item_category_name)

                    item_total_products = QTableWidgetItem(str(stat.get('total_products', 0) or 0))
                    item_total_products.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                    self.categories_table.setItem(row, 1, item_total_products)

                    item_quantity_sold = QTableWidgetItem(str(stat.get('total_quantity_sold', 0) or 0))
                    item_quantity_sold.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                    self.categories_table.setItem(row, 2, item_quantity_sold)

                    revenue = float(stat.get('total_revenue', 0) or 0)
                    item_revenue = QTableWidgetItem(f"{revenue:.2f} TL")
                    item_revenue.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                    self.categories_table.setItem(row, 3, item_revenue)
                except (KeyError, ValueError, TypeError) as e:
                    print(f"Kategori istatistiği {row} işlenirken hata: {e}")
                    continue
        except Exception as e:
            print(f"Tablolar güncellenirken hata: {e}")

    def update_summary(self, stats):
        try:
            if not stats:
                stats = []

            total_sales = 0
            total_revenue = 0.0

            for stat in stats:
                if not stat:
                    continue
                try:
                    total_sales += int(stat.get('total_sales', 0) or 0)
                    total_revenue += float(stat.get('total_revenue', 0) or 0)
                except (ValueError, TypeError):
                    continue

            self.total_sales_label.setText(f"Toplam Satış: {total_sales}")
            self.total_revenue_label.setText(f"Toplam Gelir: {total_revenue:.2f} TL")

            # Ürün ve kategori sayılarını güncelle
            try:
                products = Product.get_all()
                product_count = len(products) if products else 0
            except Exception:
                product_count = 0

            try:
                categories = Product.get_categories()
                category_count = len(categories) if categories else 0
            except Exception:
                category_count = 0

            self.total_products_label.setText(f"Toplam Ürün: {product_count}")
            self.total_categories_label.setText(f"Toplam Kategori: {category_count}")
        except Exception as e:
            print(f"Özet güncellenirken hata: {e}")
            self.total_sales_label.setText("Toplam Satış: 0")
            self.total_revenue_label.setText("Toplam Gelir: 0.00 TL")
            self.total_products_label.setText("Toplam Ürün: 0")
            self.total_categories_label.setText("Toplam Kategori: 0")
