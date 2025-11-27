from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox, QGridLayout
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt
from utils.mock_data import MockDataGenerator

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("page_container")
        self.data = MockDataGenerator.generate_summary_data()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 标题
        title_label = QLabel("财务概览")
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        layout.addWidget(title_label)
        
        # 统计卡片
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        
        # 总收入
        income_card = self.create_stat_card("总收入", f"¥{self.data['total_income']:,.2f}", "#4caf50")
        stats_layout.addWidget(income_card)
        
        # 总支出
        expense_card = self.create_stat_card("总支出", f"¥{self.data['total_expense']:,.2f}", "#f44336")
        stats_layout.addWidget(expense_card)
        
        # 净收入
        net_card = self.create_stat_card("净收入", f"¥{self.data['net_income']:,.2f}", "#2196f3")
        stats_layout.addWidget(net_card)
        
        layout.addLayout(stats_layout)
        
        # 分类统计
        categories_layout = QHBoxLayout()
        categories_layout.setSpacing(15)
        
        # 收入分类
        income_categories = self.create_category_group("收入分类", self.data['income_categories'])
        categories_layout.addWidget(income_categories)
        
        # 支出分类
        expense_categories = self.create_category_group("支出分类", self.data['expense_categories'])
        categories_layout.addWidget(expense_categories)
        
        layout.addLayout(categories_layout)
        
        # 填充空间
        layout.addStretch()
    
    def create_stat_card(self, title, value, color):
        card = QGroupBox()
        card_layout = QVBoxLayout(card)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Arial", 12))
        title_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setFont(QFont("Arial", 18, QFont.Bold))
        value_label.setStyleSheet(f"color: {color};")
        value_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(value_label)
        
        return card
    
    def create_category_group(self, title, categories):
        group = QGroupBox(title)
        group_layout = QGridLayout(group)
        
        for i, category in enumerate(categories):
            name_label = QLabel(category['name'])
            amount_label = QLabel(f"¥{category['amount']:,.2f}")
            amount_label.setAlignment(Qt.AlignRight)
            
            # 计算百分比
            total = sum(cat['amount'] for cat in categories)
            percentage = (category['amount'] / total * 100) if total != 0 else 0
            percentage_label = QLabel(f"({percentage:.1f}%)")
            percentage_label.setAlignment(Qt.AlignRight)
            percentage_label.setStyleSheet("color: #666666;")
            
            group_layout.addWidget(name_label, i, 0)
            group_layout.addWidget(amount_label, i, 1)
            group_layout.addWidget(percentage_label, i, 2)
        
        return group