from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableView, 
                               QPushButton, QSpinBox, QComboBox, QFrame, QAbstractItemView, 
                               QDateEdit, QMessageBox, QFileDialog)
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex, QSortFilterProxyModel, QDate
from PySide6.QtGui import QFont, QColor
from utils.theme_manager import ThemeManager
from core.data_service import DataService
from components.currency_delegate import CurrencyDelegate
from utils.csv_exporter import CSVExporter
from components.progress_dialog import ProgressDialog
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class LedgerPage(QWidget):
    """Ledger page with transaction table and pagination"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("账本")
        
        # Pagination settings
        self.current_page = 1
        self.page_size = 20
        self.total_pages = 0
        self.total_items = 0
        
        # Filter settings
        self.filters = {
            'start_date': None,
            'end_date': None,
            'type': None,
            'category': None
        }
        
        # Initialize data service
        self.data_service = DataService()
        
        # Flag to prevent recursive calls
        self._loading_data = False
        
        # Initialize UI
        self.init_ui()
        
        # Load initial data
        self.load_data()
        
    def init_ui(self):
        """Initialize ledger UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Header section
        header_layout = QHBoxLayout()
        
        title_label = QLabel("交易记录")
        title_label.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        header_layout.addWidget(title_label)
        
        # Spacer
        header_layout.addStretch()
        
        # Export button
        self.export_button = QPushButton("导出CSV")
        self.export_button.setFont(QFont("Microsoft YaHei", 9))
        self.export_button.clicked.connect(self.on_export_csv)
        header_layout.addWidget(self.export_button)
        
        layout.addLayout(header_layout)
        
        # Filter section
        filter_layout = QHBoxLayout()
        
        # Date filters
        start_date_label = QLabel("开始日期:")
        start_date_label.setFont(QFont("Microsoft YaHei", 9))
        filter_layout.addWidget(start_date_label)
        
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setCalendarPopup(True)
        self.start_date_edit.setFont(QFont("Microsoft YaHei", 9))
        self.start_date_edit.setDate(QDate.currentDate().addMonths(-1))
        self.start_date_edit.dateChanged.connect(self.on_filter_change)
        filter_layout.addWidget(self.start_date_edit)
        
        end_date_label = QLabel("结束日期:")
        end_date_label.setFont(QFont("Microsoft YaHei", 9))
        filter_layout.addWidget(end_date_label)
        
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setCalendarPopup(True)
        self.end_date_edit.setFont(QFont("Microsoft YaHei", 9))
        self.end_date_edit.setDate(QDate.currentDate())
        self.end_date_edit.dateChanged.connect(self.on_filter_change)
        filter_layout.addWidget(self.end_date_edit)
        
        # Type filter
        type_label = QLabel("类型:")
        type_label.setFont(QFont("Microsoft YaHei", 9))
        filter_layout.addWidget(type_label)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["全部", "income", "expense"])
        self.type_combo.setFont(QFont("Microsoft YaHei", 9))
        self.type_combo.currentTextChanged.connect(self.on_filter_change)
        filter_layout.addWidget(self.type_combo)
        
        # Category filter
        category_label = QLabel("分类:")
        category_label.setFont(QFont("Microsoft YaHei", 9))
        filter_layout.addWidget(category_label)
        
        self.category_combo = QComboBox()
        self.category_combo.addItem("全部")
        self.category_combo.setFont(QFont("Microsoft YaHei", 9))
        self.category_combo.currentTextChanged.connect(self.on_filter_change)
        filter_layout.addWidget(self.category_combo)
        
        # Reset filter button
        reset_button = QPushButton("重置筛选")
        reset_button.setFont(QFont("Microsoft YaHei", 9))
        reset_button.clicked.connect(self.on_reset_filter)
        filter_layout.addWidget(reset_button)
        
        layout.addLayout(filter_layout)
        
        # Table view
        self.table_view = QTableView()
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table_view.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table_view.setSortingEnabled(True)
        
        # Set column widths
        self.table_view.setColumnWidth(0, 100)  # Date
        self.table_view.setColumnWidth(1, 150)  # Category
        self.table_view.setColumnWidth(2, 250)  # Description
        self.table_view.setColumnWidth(3, 120)  # Amount
        self.table_view.setColumnWidth(4, 100)  # Type
        self.table_view.setColumnWidth(5, 100)  # Account
        
        # Create model and proxy
        self.model = LedgerTableModel([])
        self.proxy_model = QSortFilterProxyModel()
        self.proxy_model.setSourceModel(self.model)
        self.table_view.setModel(self.proxy_model)
        
        # Set custom delegate for currency formatting
        self.currency_delegate = CurrencyDelegate()
        self.table_view.setItemDelegateForColumn(3, self.currency_delegate)
        
        layout.addWidget(self.table_view)
        
        # Pagination section
        pagination_layout = QHBoxLayout()
        
        # Page info
        self.page_info_label = QLabel(f"第 {self.current_page} 页，共 {self.total_pages} 页")
        self.page_info_label.setFont(QFont("Microsoft YaHei", 9))
        pagination_layout.addWidget(self.page_info_label)
        
        # Spacer
        pagination_layout.addStretch()
        
        # Page size
        page_size_layout = QHBoxLayout()
        page_size_label = QLabel("每页显示：")
        page_size_label.setFont(QFont("Microsoft YaHei", 9))
        page_size_layout.addWidget(page_size_label)
        
        self.page_size_spin = QSpinBox()
        self.page_size_spin.setRange(10, 100)
        self.page_size_spin.setValue(self.page_size)
        self.page_size_spin.setFont(QFont("Microsoft YaHei", 9))
        self.page_size_spin.valueChanged.connect(self.on_page_size_change)
        page_size_layout.addWidget(self.page_size_spin)
        
        pagination_layout.addLayout(page_size_layout)
        
        # Navigation buttons
        self.prev_button = QPushButton("上一页")
        self.prev_button.setFont(QFont("Microsoft YaHei", 9))
        self.prev_button.setEnabled(self.current_page > 1)
        self.prev_button.clicked.connect(self.on_prev_page)
        pagination_layout.addWidget(self.prev_button)
        
        self.next_button = QPushButton("下一页")
        self.next_button.setFont(QFont("Microsoft YaHei", 9))
        self.next_button.setEnabled(self.current_page < self.total_pages)
        self.next_button.clicked.connect(self.on_next_page)
        pagination_layout.addWidget(self.next_button)
        
        layout.addLayout(pagination_layout)
        
        # Apply initial theme
        self.update_theme()
        
    def on_filter_change(self, _=None):
        """Handle filter changes"""
        # Update filters
        self.filters['start_date'] = self.start_date_edit.date().toPython()
        self.filters['end_date'] = self.end_date_edit.date().toPython()
        
        type_text = self.type_combo.currentText()
        self.filters['type'] = type_text if type_text != "全部" else None
        
        category_text = self.category_combo.currentText()
        self.filters['category'] = category_text if category_text != "全部" else None
        
        # Reset to first page
        self.current_page = 1
        
        # Load filtered data
        self.load_data()
        
    def on_reset_filter(self):
        """Reset all filters"""
        self.start_date_edit.setDate(QDate.currentDate().addMonths(-1))
        self.end_date_edit.setDate(QDate.currentDate())
        self.type_combo.setCurrentText("全部")
        self.category_combo.setCurrentText("全部")
        
    def load_data(self):
        """Load data from data service"""
        # Prevent recursive calls
        if self._loading_data:
            return
            
        try:
            self._loading_data = True
            
            # Prepare filter parameters
            filter_params = {}
            if self.filters['start_date']:
                filter_params['start_date'] = datetime.combine(self.filters['start_date'], datetime.min.time())
            if self.filters['end_date']:
                filter_params['end_date'] = datetime.combine(self.filters['end_date'], datetime.max.time())
            if self.filters['type']:
                filter_params['type'] = self.filters['type']
            if self.filters['category']:
                filter_params['category'] = self.filters['category']
            
            # Get data from data service
            transactions, self.total_items = self.data_service.get_transactions(
                page=self.current_page,
                page_size=self.page_size,
                **filter_params
            )
            
            # Update model
            self.model.update_data(transactions)
            
            # Update pagination
            self.total_pages = (self.total_items + self.page_size - 1) // self.page_size
            self.update_pagination()
            
            # Update categories in combo box - 移除递归调用风险
            if not hasattr(self, '_categories_updated'):
                self._categories_updated = False
                self.update_categories()
                self._categories_updated = True
            
        except Exception as e:
            logger.error(f"加载数据失败: {str(e)}")
            QMessageBox.critical(self, "错误", f"加载数据失败: {str(e)}")
        finally:
            self._loading_data = False
    
    def update_categories(self):
        """Update categories in combo box"""
        try:
            # 避免递归调用
            if hasattr(self, '_updating_categories') and self._updating_categories:
                return
            
            self._updating_categories = True
            
            categories = self.data_service.get_categories()
            current_text = self.category_combo.currentText()
            
            # 断开信号连接以避免触发不必要的信号
            self.category_combo.currentTextChanged.disconnect(self.on_filter_change)
            
            # 更新分类列表
            self.category_combo.clear()
            self.category_combo.addItem("全部")
            self.category_combo.addItems(categories)
            
            # 恢复当前选中项
            if current_text in categories:
                self.category_combo.setCurrentText(current_text)
            
            # 重新连接信号
            self.category_combo.currentTextChanged.connect(self.on_filter_change)
            
            self._updating_categories = False
            
        except Exception as e:
            logger.error(f"获取分类失败: {str(e)}")
            self._updating_categories = False
    
    def on_export_csv(self):
        """Export data to CSV file"""
        # Open file dialog to select save path
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出CSV文件",
            f"交易记录_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
        
        # Create progress dialog
        progress_dialog = ProgressDialog(
            title="导出CSV",
            message="正在导出数据，请稍候...",
            parent=self
        )
        
        # Create CSV exporter thread
        self.exporter = CSVExporter(file_path, self.filters)
        
        # Connect signals
        self.exporter.progress_updated.connect(progress_dialog.set_progress)
        self.exporter.export_finished.connect(self.on_export_finished)
        self.exporter.export_failed.connect(self.on_export_failed)
        progress_dialog.cancel_clicked.connect(self.exporter.stop)
        
        # Start export
        self.exporter.start()
        progress_dialog.exec()
    
    def on_export_finished(self, success, file_path):
        """Handle export finished"""
        if success:
            QMessageBox.information(self, "成功", f"数据已成功导出到: {file_path}")
        else:
            QMessageBox.warning(self, "警告", "没有数据可以导出")
    
    def on_export_failed(self, error_message):
        """Handle export failed"""
        QMessageBox.critical(self, "错误", f"导出失败: {error_message}")
            
    def on_page_size_change(self, size: int):
        """Handle page size changes"""
        self.page_size = size
        self.total_pages = (self.total_items + self.page_size - 1) // self.page_size
        self.current_page = 1
        self.update_pagination()
        
    def on_prev_page(self):
        """Go to previous page"""
        if self.current_page > 1:
            self.current_page -= 1
            self.update_pagination()
            
    def on_next_page(self):
        """Go to next page"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.update_pagination()
            
    def update_pagination(self):
        """Update pagination UI"""
        # Update page info
        self.page_info_label.setText(f"第 {self.current_page} 页，共 {self.total_pages} 页 ({self.total_items} 条记录)")
        
        # Update button states
        self.prev_button.setEnabled(self.current_page > 1)
        self.next_button.setEnabled(self.current_page < self.total_pages)
        
    def update_theme(self):
        """Update ledger styles when theme changes"""
        theme = ThemeManager.get_current_theme()
        
        # Update table view
        if theme == "dark":
            self.table_view.setStyleSheet(
                "QTableView { background-color: #2c3e50; color: #ecf0f1; border: none; }"
                "QTableView::item { padding: 8px; }"
                "QTableView::item:selected { background-color: #3498db; }"
                "QHeaderView::section { background-color: #34495e; color: #ecf0f1; padding: 8px; border: none; }"
            )
            self.type_combo.setStyleSheet("background-color: #34495e; color: #ecf0f1; border: 1px solid #555;")
            self.category_combo.setStyleSheet("background-color: #34495e; color: #ecf0f1; border: 1px solid #555;")
            self.start_date_edit.setStyleSheet("background-color: #34495e; color: #ecf0f1; border: 1px solid #555;")
            self.end_date_edit.setStyleSheet("background-color: #34495e; color: #ecf0f1; border: 1px solid #555;")
            # Update export button
            self.export_button.setStyleSheet("background-color: #3498db; color: white; border: none; padding: 5px 10px; border-radius: 4px;")
            # Use enterEvent and leaveEvent for hover effect
            self.export_button.enterEvent = lambda event: self.export_button.setStyleSheet("background-color: #2980b9; color: white; border: none; padding: 5px 10px; border-radius: 4px;")
            self.export_button.leaveEvent = lambda event: self.export_button.setStyleSheet("background-color: #3498db; color: white; border: none; padding: 5px 10px; border-radius: 4px;")
        else:
            self.table_view.setStyleSheet(
                "QTableView { background-color: white; color: #2c3e50; border: 1px solid #bdc3c7; border-radius: 4px; }"
                "QTableView::item { padding: 8px; }"
                "QTableView::item:selected { background-color: #3498db; color: white; }"
                "QHeaderView::section { background-color: #ecf0f1; color: #2c3e50; padding: 8px; border: none; border-bottom: 1px solid #bdc3c7; }"
            )
            self.type_combo.setStyleSheet("background-color: white; color: #2c3e50; border: 1px solid #bdc3c7;")
            self.category_combo.setStyleSheet("background-color: white; color: #2c3e50; border: 1px solid #bdc3c7;")
            self.start_date_edit.setStyleSheet("background-color: white; color: #2c3e50; border: 1px solid #bdc3c7;")
            self.end_date_edit.setStyleSheet("background-color: white; color: #2c3e50; border: 1px solid #bdc3c7;")
            # Update export button
            self.export_button.setStyleSheet("background-color: #3498db; color: white; border: none; padding: 5px 10px; border-radius: 4px;")
            # Use enterEvent and leaveEvent for hover effect
            self.export_button.enterEvent = lambda event: self.export_button.setStyleSheet("background-color: #2980b9; color: white; border: none; padding: 5px 10px; border-radius: 4px;")
            self.export_button.leaveEvent = lambda event: self.export_button.setStyleSheet("background-color: #3498db; color: white; border: none; padding: 5px 10px; border-radius: 4px;")

class LedgerTableModel(QAbstractTableModel):
    """Custom table model for ledger data"""
    
    def __init__(self, data: list):
        super().__init__()
        self._data = data
        self.headers = ["日期", "分类", "描述", "金额", "类型", "账户"]
        
    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self._data)
        
    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self.headers)
        
    def update_data(self, data: list):
        """Update model data"""
        self.beginResetModel()
        self._data = data
        self.endResetModel()
        
    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):
        if not index.isValid():
            return None
            
        row = index.row()
        col = index.column()
        item = self._data[row]
        
        if role == Qt.DisplayRole:
            if col == 0:
                return item.date.strftime("%Y-%m-%d")  # 格式化日期显示
            elif col == 1:
                return item.category
            elif col == 2:
                return item.description
            elif col == 3:
                return item.amount
            elif col == 4:
                return item.type
            elif col == 5:
                return item.account
                
        return None
        
    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return self.headers[section]
        return None