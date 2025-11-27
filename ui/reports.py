import random
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox, QTableView, QHeaderView
from PySide6.QtGui import QFont, QColor
from PySide6.QtCore import Qt, QAbstractTableModel
from utils.mock_data import MockDataGenerator

class ReportsTableModel(QAbstractTableModel):
    def __init__(self, data):
        super().__init__()
        self._data = data
        self._headers = ["月份", "总收入", "总支出", "净收入", "储蓄率"]
    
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
                return item["month"]
            elif col == 1:
                return f"¥{item['income']:,.2f}"
            elif col == 2:
                return f"¥{item['expense']:,.2f}"
            elif col == 3:
                return f"¥{item['net']:,.2f}"
            elif col == 4:
                return f"{item['savings_rate']:.1f}%"
        
        elif role == Qt.ForegroundRole:
            if col == 3:
                return QColor("#4caf50") if item['net'] > 0 else QColor("#f44336")
            elif col == 4:
                return QColor("#4caf50") if item['savings_rate'] > 30 else QColor("#ff9800")
        
        return None
    
    def headerData(self, section, orientation, role):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return self._headers[section]
        return None

class ReportsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("page_container")
        self.data = self.generate_report_data()
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 标题
        title_label = QLabel("财务报表")
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        layout.addWidget(title_label)
        
        # 年度概览
        yearly_overview = self.create_yearly_overview()
        layout.addWidget(yearly_overview)
        
        # 月度报表
        monthly_report = self.create_monthly_report()
        layout.addWidget(monthly_report)
        
        # 填充空间
        layout.addStretch()
    
    def generate_report_data(self):
        # 生成最近6个月的报表数据
        data = []
        current_year = 2024
        
        for month in reversed(range(1, 7)):
            income = round(8000 + month * 500 + random.uniform(-1000, 2000), 2)
            expense = round(5000 + month * 300 + random.uniform(-800, 1500), 2)
            net = income - expense
            savings_rate = (net / income * 100) if income != 0 else 0
            
            data.append({
                "month": f"{current_year}-{month:02d}",
                "income": income,
                "expense": expense,
                "net": net,
                "savings_rate": savings_rate
            })
        
        return data
    
    def create_yearly_overview(self):
        group = QGroupBox("年度概览")
        layout = QHBoxLayout(group)
        
        # 计算年度总计
        total_income = sum(item['income'] for item in self.data)
        total_expense = sum(item['expense'] for item in self.data)
        total_net = sum(item['net'] for item in self.data)
        avg_savings_rate = sum(item['savings_rate'] for item in self.data) / len(self.data)
        
        # 创建统计卡片
        income_label = QLabel(f"总收入: ¥{total_income:,.2f}")
        income_label.setFont(QFont("Arial", 14))
        income_label.setStyleSheet("color: #4caf50;")
        layout.addWidget(income_label)
        
        expense_label = QLabel(f"总支出: ¥{total_expense:,.2f}")
        expense_label.setFont(QFont("Arial", 14))
        expense_label.setStyleSheet("color: #f44336;")
        layout.addWidget(expense_label)
        
        net_label = QLabel(f"净收入: ¥{total_net:,.2f}")
        net_label.setFont(QFont("Arial", 14))
        net_label.setStyleSheet("color: #2196f3;")
        layout.addWidget(net_label)
        
        savings_label = QLabel(f"平均储蓄率: {avg_savings_rate:.1f}%")
        savings_label.setFont(QFont("Arial", 14))
        layout.addWidget(savings_label)
        
        layout.addStretch()
        
        return group
    
    def create_monthly_report(self):
        group = QGroupBox("月度报表")
        layout = QVBoxLayout(group)
        
        # 创建表格
        self.table_view = QTableView()
        self.model = ReportsTableModel(self.data)
        self.table_view.setModel(self.model)
        
        # 设置列宽
        header = self.table_view.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        
        self.table_view.setAlternatingRowColors(True)
        self.table_view.setSelectionBehavior(QTableView.SelectRows)
        layout.addWidget(self.table_view)
        
        return group