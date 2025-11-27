from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableView, 
                               QPushButton, QSpinBox, QComboBox, QFrame, QAbstractItemView)
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex, QSortFilterProxyModel
from PySide6.QtGui import QFont, QColor
from utils.theme_manager import ThemeManager
from utils.mock_data_generator import MockDataGenerator
from components.currency_delegate import CurrencyDelegate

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
        
        # Initialize data
        self.mock_data = MockDataGenerator.generate_transactions(100)
        self.total_items = len(self.mock_data)
        self.total_pages = (self.total_items + self.page_size - 1) // self.page_size
        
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
        self.model = LedgerTableModel(self.mock_data)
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
        
    def on_filter_change(self, filter_text: str):
        """Handle filter dropdown changes"""
        if filter_text == "全部":
            self.proxy_model.setFilterFixedString("")
        else:
            self.proxy_model.setFilterFixedString(filter_text)
            self.proxy_model.setFilterKeyColumn(4)  # Filter by type column
            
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
        self.page_info_label.setText(f"第 {self.current_page} 页，共 {self.total_pages} 页")
        
        # Update button states
        self.prev_button.setEnabled(self.current_page > 1)
        self.next_button.setEnabled(self.current_page < self.total_pages)
        
        # Update table display
        start_idx = (self.current_page - 1) * self.page_size
        end_idx = min(start_idx + self.page_size, self.total_items)
        
        # Note: In a real application, you would fetch only the necessary data
        # For mock data, we're showing all data and letting the proxy handle filtering
        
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