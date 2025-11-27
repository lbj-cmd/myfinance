from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableView, QHeaderView, QHBoxLayout, QLineEdit, QComboBox, QLabel
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt, QAbstractTableModel
from utils.mock_data import MockDataGenerator
from components.custom_delegate import AmountDelegate, DateDelegate, CategoryDelegate
from components.pagination import PaginationWidget

class LedgerTableModel(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data
        self._headers = ["日期", "分类", "类型", "金额", "账户", "备注"]
    
    def rowCount(self, parent):
        return len(self._data)
    
    def columnCount(self, parent):
        return len(self._headers)
    
    def data(self, index, role):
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
                return item["category_type"]
            elif col == 3:
                return item["amount"]
            elif col == 4:
                return item["account"]
            elif col == 5:
                return item["remarks"]
        
        return None
    
    def headerData(self, section, orientation, role):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return self._headers[section]
        return None
    
    def get_filtered_data(self, filters):
        filtered = self._data.copy()
        
        # 按日期筛选
        if filters.get("date"):
            filtered = [item for item in filtered if filters["date"] in item["date"]]
        
        # 按分类筛选
        if filters.get("category") and filters["category"] != "全部":
            filtered = [item for item in filtered if item["category"] == filters["category"]]
        
        # 按类型筛选
        if filters.get("type") and filters["type"] != "全部":
            filtered = [item for item in filtered if item["category_type"] == filters["type"]]
        
        # 按账户筛选
        if filters.get("account") and filters["account"] != "全部":
            filtered = [item for item in filtered if item["account"] == filters["account"]]
        
        return filtered

class LedgerPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("page_container")
        self.all_data = MockDataGenerator.generate_ledger_data(100)
        self.filtered_data = self.all_data.copy()
        self.current_page_data = []
        
        self.init_ui()
        self.setup_pagination()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 标题
        title_label = QLabel("账本")
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        layout.addWidget(title_label)
        
        # 筛选栏
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        
        # 日期筛选
        date_label = QLabel("日期:")
        filter_layout.addWidget(date_label)
        self.date_edit = QLineEdit()
        self.date_edit.setPlaceholderText("YYYY-MM-DD")
        self.date_edit.textChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.date_edit)
        
        # 分类筛选
        category_label = QLabel("分类:")
        filter_layout.addWidget(category_label)
        self.category_combo = QComboBox()
        self.category_combo.addItem("全部")
        categories = list(set(item["category"] for item in self.all_data))
        self.category_combo.addItems(sorted(categories))
        self.category_combo.currentTextChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.category_combo)
        
        # 类型筛选
        type_label = QLabel("类型:")
        filter_layout.addWidget(type_label)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["全部", "收入", "支出"])
        self.type_combo.currentTextChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.type_combo)
        
        # 账户筛选
        account_label = QLabel("账户:")
        filter_layout.addWidget(account_label)
        self.account_combo = QComboBox()
        self.account_combo.addItem("全部")
        accounts = list(set(item["account"] for item in self.all_data))
        self.account_combo.addItems(sorted(accounts))
        self.account_combo.currentTextChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.account_combo)
        
        filter_layout.addStretch()
        layout.addLayout(filter_layout)
        
        # 表格
        self.table_view = QTableView()
        self.model = LedgerTableModel(self.all_data)
        self.table_view.setModel(self.model)
        
        # 设置委托
        self.table_view.setItemDelegateForColumn(0, DateDelegate())
        self.table_view.setItemDelegateForColumn(1, CategoryDelegate())
        self.table_view.setItemDelegateForColumn(3, AmountDelegate())
        
        # 设置列宽
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.Stretch)
        
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QTableView.SelectRows)
        layout.addWidget(self.table_view)
        
        # 分页控件
        self.pagination = PaginationWidget()
        self.pagination.page_changed.connect(self.on_page_changed)
        self.pagination.page_size_changed.connect(self.on_page_size_changed)
        layout.addWidget(self.pagination)
    
    def setup_pagination(self):
        self.pagination.set_total_items(len(self.filtered_data))
        self.update_current_page_data()
    
    def update_current_page_data(self):
        page = self.pagination.current_page
        page_size = self.pagination.page_size
        start = (page - 1) * page_size
        end = start + page_size
        
        self.current_page_data = self.filtered_data[start:end]
        self.model = LedgerTableModel(self.current_page_data)
        self.table_view.setModel(self.model)
        
        # 重新设置委托
        self.table_view.setItemDelegateForColumn(0, DateDelegate())
        self.table_view.setItemDelegateForColumn(1, CategoryDelegate())
        self.table_view.setItemDelegateForColumn(3, AmountDelegate())
    
    def on_filter_changed(self):
        filters = {
            "date": self.date_edit.text(),
            "category": self.category_combo.currentText(),
            "type": self.type_combo.currentText(),
            "account": self.account_combo.currentText()
        }
        
        self.filtered_data = self.model.get_filtered_data(filters)
        self.pagination.set_total_items(len(self.filtered_data))
        self.update_current_page_data()
    
    def on_page_changed(self, page):
        self.update_current_page_data()
    
    def on_page_size_changed(self, page_size):
        self.update_current_page_data()