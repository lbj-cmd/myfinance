from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableView, 
                               QPushButton, QSpinBox, QComboBox, QFrame, QAbstractItemView, 
                               QFileDialog, QMessageBox)
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex, QSortFilterProxyModel
from PySide6.QtGui import QFont, QColor
from utils.theme_manager import ThemeManager
from core.data_service import DataService
from utils.export_thread import ExportThread
from components.currency_delegate import CurrencyDelegate
from components.progress_dialog import ProgressDialog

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
        self.current_filter = "全部"
        
        # Initialize data service
        self.data_service = DataService()
        
        # Initialize data
        self.transactions = []
        self.load_transactions()
        
        # Initialize UI
        self.init_ui()
        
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
        
        # Filter dropdown
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["全部", "收入", "支出"])
        self.filter_combo.setFont(QFont("Microsoft YaHei", 9))
        self.filter_combo.currentTextChanged.connect(self.on_filter_change)
        header_layout.addWidget(self.filter_combo)
        
        # Export button
        self.export_button = QPushButton("导出CSV")
        self.export_button.setFont(QFont("Microsoft YaHei", 9))
        self.export_button.clicked.connect(self.on_export_clicked)
        header_layout.addWidget(self.export_button)
        
        layout.addLayout(header_layout)
        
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
        
        # Create model and proxy
        self.model = LedgerTableModel(self.transactions)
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
        
        # Initialize export thread
        self.export_thread = None
        
    def on_filter_change(self, filter_text: str):
        """Handle filter dropdown changes"""
        self.current_filter = filter_text
        self.current_page = 1  # Reset to first page when filter changes
        self.load_transactions()
        self.update_pagination()
            
    def on_page_size_change(self, size: int):
        """Handle page size changes"""
        self.page_size = size
        self.current_page = 1  # Reset to first page when page size changes
        self.load_transactions()
        self.update_pagination()
        
    def on_prev_page(self):
        """Go to previous page"""
        if self.current_page > 1:
            self.current_page -= 1
            self.load_transactions()
            self.update_pagination()
            
    def on_next_page(self):
        """Go to next page"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.load_transactions()
            self.update_pagination()
            
    def update_pagination(self):
        """Update pagination UI"""
        # Update page info
        self.page_info_label.setText(f"第 {self.current_page} 页，共 {self.total_pages} 页")
        
        # Update button states
        self.prev_button.setEnabled(self.current_page > 1)
        self.next_button.setEnabled(self.current_page < self.total_pages)
        
        # Update table model
        self.model = LedgerTableModel(self.transactions)
        self.proxy_model.setSourceModel(self.model)
        self.table_view.setModel(self.proxy_model)
        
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
        else:
            self.table_view.setStyleSheet(
                "QTableView { background-color: white; color: #2c3e50; border: 1px solid #bdc3c7; border-radius: 4px; }"
                "QTableView::item { padding: 8px; }"
                "QTableView::item:selected { background-color: #3498db; color: white; }"
                "QHeaderView::section { background-color: #ecf0f1; color: #2c3e50; padding: 8px; border: none; border-bottom: 1px solid #bdc3c7; }"
            )
            
    def on_export_clicked(self):
        """Handle export button click"""
        # Open file dialog to select save location
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出CSV文件",
            "",
            "CSV Files (*.csv);;All Files (*)"
        )
        
        if not file_path:
            return  # User canceled
            
        # Ensure file has .csv extension
        if not file_path.endswith('.csv'):
            file_path += '.csv'
            
        # Create progress dialog
        progress_dialog = ProgressDialog(self, "导出数据", "正在导出CSV文件...")
        progress_dialog.cancel_clicked.connect(self.on_export_canceled)
        
        # Create export thread
        transaction_type = None
        if self.current_filter == "收入":
            transaction_type = "income"
        elif self.current_filter == "支出":
            transaction_type = "expense"
            
        self.export_thread = ExportThread(file_path, filters={'type': transaction_type})
        self.export_thread.progress_updated.connect(progress_dialog.update_progress)
        self.export_thread.export_finished.connect(self.on_export_finished)
        
        # Start thread
        self.export_thread.start()
        
        # Show progress dialog
        progress_dialog.exec()
        
    def on_export_canceled(self):
        """Handle export cancellation"""
        if self.export_thread and self.export_thread.isRunning():
            self.export_thread.stop()
            self.export_thread.wait()
            
    def on_export_finished(self, success: bool, message: str):
        """Handle export finished"""
        # Show message box with result
        if success:
            QMessageBox.information(self, "导出成功", message)
        else:
            QMessageBox.critical(self, "导出失败", message)
            
        # Clean up thread
        self.export_thread = None

    def load_transactions(self):
        """Load transactions from data service"""
        # Convert filter text to type (income/expense)
        transaction_type = None
        if self.current_filter == "收入":
            transaction_type = "income"
        elif self.current_filter == "支出":
            transaction_type = "expense"
        
        # Get transactions from data service
        self.transactions, self.total_items = self.data_service.get_transactions(
            type=transaction_type,
            page=self.current_page,
            page_size=self.page_size
        )
        
        # Convert TransactionDB objects to dictionary format for the model
        self.transactions = [{
            "id": t.id,
            "date": t.date.strftime("%Y-%m-%d"),
            "category": t.category,
            "description": t.description,
            "amount": t.amount if t.type == "income" else -t.amount,
            "type": "收入" if t.type == "income" else "支出"
        } for t in self.transactions]
        
        # Update total pages
        self.total_pages = (self.total_items + self.page_size - 1) // self.page_size

class LedgerTableModel(QAbstractTableModel):
    """Custom table model for ledger data"""
    
    def __init__(self, data: list):
        super().__init__()
        self._data = data
        self.headers = ["日期", "分类", "描述", "金额", "类型"]
        
    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self._data)
        
    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self.headers)
        
    def data(self, index: QModelIndex, role: int = Qt.DisplayRole):
        if not index.isValid():
            return None
            
        row = index.row()
        col = index.column()
        item = self._data[row]
        
        if role == Qt.DisplayRole:
            if col == 0:
                return item["date"]
            elif col == 1:
                return item["category"]
            elif col == 2:
                return item["description"]
            elif col == 3:
                return item["amount"]
            elif col == 4:
                return item["type"]
                
        return None
        
    def headerData(self, section: int, orientation: Qt.Orientation, role: int = Qt.DisplayRole):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return self.headers[section]
        return None