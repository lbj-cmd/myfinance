from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, 
                               QGridLayout, QFrame)
from PySide6.QtCore import Qt

class OverviewPage(QWidget):
    """概览页面"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 页面标题
        title_label = QLabel('财务概览')
        title_label.setObjectName('page_title')
        layout.addWidget(title_label)
        
        # 统计卡片网格
        grid_layout = QGridLayout()
        grid_layout.setSpacing(20)
        
        # 总收入卡片
        income_card = self.create_stat_card('总收入', '¥12,500.00', '#2ed573')
        grid_layout.addWidget(income_card, 0, 0)
        
        # 总支出卡片
        expense_card = self.create_stat_card('总支出', '¥8,250.00', '#ff4757')
        grid_layout.addWidget(expense_card, 0, 1)
        
        # 结余卡片
        balance_card = self.create_stat_card('结余', '¥4,250.00', '#2196f3')
        grid_layout.addWidget(balance_card, 1, 0)
        
        # 本月预算卡片
        budget_card = self.create_stat_card('本月预算', '¥10,000.00', '#ffa726')
        grid_layout.addWidget(budget_card, 1, 1)
        
        layout.addLayout(grid_layout)
        
        # 占位符，用于后续添加图表
        chart_placeholder = QLabel('图表区域')
        chart_placeholder.setAlignment(Qt.AlignCenter)
        chart_placeholder.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        chart_placeholder.setMinimumHeight(300)
        layout.addWidget(chart_placeholder)
    
    def create_stat_card(self, title, value, color):
        """创建统计卡片"""
        card = QFrame()
        card.setFrameStyle(QFrame.StyledPanel | QFrame.Raised)
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
                padding: 20px;
                border: 1px solid #e0e0e0;
            }
        """)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        # 标题
        title_label = QLabel(title)
        title_label.setStyleSheet("""
            QLabel {
                color: #666666;
                font-size: 14px;
                font-weight: 500;
            }
        """)
        layout.addWidget(title_label)
        
        # 数值
        value_label = QLabel(value)
        value_label.setStyleSheet(f"""
            QLabel {{
                color: {color};
                font-size: 28px;
                font-weight: bold;
            }}
        """)
        layout.addWidget(value_label)
        
        return card
