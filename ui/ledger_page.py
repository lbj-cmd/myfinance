from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QTableView, 
                               QHBoxLayout, QFrame)
from PySide6.QtGui import QStandardItemModel, QStandardItem
from PySide6.QtCore import Qt
from utils.mock_data_generator import MockDataGenerator
from components.custom_delegate import CurrencyDelegate
from components.pagination_widget import PaginationWidget

class LedgerPage(QWidget):
    """账本页面"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.page_size = 20  # 每页显示20条记录
        self.current_page = 1
        self.data = []
        self.model = None
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 0)
        layout.setSpacing(20)
        
        # 页面标题
        title_label = QLabel('账本记录')
        title_label.setObjectName('page_title')
        layout.addWidget(title_label)
        
        # 表格容器
        table_frame = QFrame()
        table_frame.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        table_layout = QVBoxLayout(table_frame)
        
        # 表格
        self.table_view = QTableView()
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QTableView.SelectRows)
        self.table_view.setSelectionMode(QTableView.SingleSelection)
        self.table_view.horizontalHeader().setStretchLastSection(True)
        
        # 设置自定义委托（金额列）
        self.currency_delegate = CurrencyDelegate()
        
        table_layout.addWidget(self.table_view)
        layout.addWidget(table_frame)
        
        # 分页组件
        self.pagination = PaginationWidget()
        self.pagination.setObjectName('pagination_widget')
        self.pagination.page_changed.connect(self.on_page_changed)
        layout.addWidget(self.pagination)
    
    def load_data(self):
        """加载数据"""
        # 生成模拟数据
        generator = MockDataGenerator()
        self.data = generator.generate_data(100)
        
        # 初始化模型
        self.model = QStandardItemModel(0, 7)
        self.model.setHorizontalHeaderLabels(['ID', '日期', '类型', '分类', '描述', '金额', '支付方式'])
        
        # 设置表格模型
        self.table_view.setModel(self.model)
        
        # 设置委托
        self.table_view.setItemDelegateForColumn(5, self.currency_delegate)  # 金额列在索引5
        
        # 计算总页数
        total_pages = (len(self.data) + self.page_size - 1) // self.page_size
        self.pagination.set_total_pages(total_pages)
        
        # 显示第一页
        self.show_page(1)
    
    def show_page(self, page):
        """显示指定页码的数据"""
        self.current_page = page
        
        # 清空模型
        self.model.removeRows(0, self.model.rowCount())
        
        # 计算数据范围
        start = (page - 1) * self.page_size
        end = min(start + self.page_size, len(self.data))
        
        # 添加数据到模型
        for i in range(start, end):
            item = self.data[i]
            row = [
                QStandardItem(str(item['id'])),
                QStandardItem(item['date']),
                QStandardItem(item['type']),
                QStandardItem(item['category']),
                QStandardItem(item['description']),
                QStandardItem(str(item['amount'])),
                QStandardItem(item['payment'])
            ]
            # 设置文本对齐
            row[0].setTextAlignment(Qt.AlignCenter)
            row[1].setTextAlignment(Qt.AlignCenter)
            row[2].setTextAlignment(Qt.AlignCenter)
            row[3].setTextAlignment(Qt.AlignCenter)
            row[5].setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            row[6].setTextAlignment(Qt.AlignCenter)
            
            self.model.appendRow(row)
        
        # 调整列宽
        self.table_view.resizeColumnsToContents()
    
    def on_page_changed(self, page):
        """页码改变事件"""
        self.show_page(page)
