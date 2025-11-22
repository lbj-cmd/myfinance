from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor
from utils.theme_manager import ThemeManager
from core.data_service import DataService
from ui.charts import MonthlyIncomeExpenseChart, CategoryPieChart

class DashboardPage(QWidget):
    """Dashboard overview page"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("概览")
        
        # Initialize data service
        self.data_service = DataService()
        
        # Initialize UI
        self.init_ui()
        
        # Load data
        self.load_data()
        
    def init_ui(self):
        """Initialize dashboard UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title_label = QLabel("财务概览")
        title_label.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        layout.addWidget(title_label)
        
        # Stats cards grid
        stats_grid = QGridLayout()
        stats_grid.setSpacing(15)
        
        # Create stat cards
        self.create_stat_card(stats_grid, 0, 0, "总收入", "¥0.00", "📈", QColor(46, 204, 113), "income_card")
        self.create_stat_card(stats_grid, 0, 1, "总支出", "¥0.00", "📉", QColor(231, 76, 60), "expense_card")
        self.create_stat_card(stats_grid, 1, 0, "结余", "¥0.00", "💰", QColor(52, 152, 219), "balance_card")
        self.create_stat_card(stats_grid, 1, 1, "本月预算", "¥10,000.00", "🎯", QColor(155, 89, 182))
        
        layout.addLayout(stats_grid)
        
        # Charts section
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)
        
        # Monthly income/expense chart
        self.monthly_chart = MonthlyIncomeExpenseChart()
        self.monthly_chart.setFixedHeight(300)
        charts_layout.addWidget(self.monthly_chart)
        
        # Category pie chart
        self.category_chart = CategoryPieChart()
        self.category_chart.setFixedHeight(300)
        charts_layout.addWidget(self.category_chart)
        
        layout.addLayout(charts_layout)
        
        # Recent transactions section
        recent_frame = QFrame()
        recent_layout = QVBoxLayout(recent_frame)
        recent_layout.setContentsMargins(15, 15, 15, 15)
        
        recent_title = QLabel("最近交易")
        recent_title.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        recent_layout.addWidget(recent_title)
        
        # Add recent transactions placeholder
        self.recent_transactions_layout = QVBoxLayout()
        recent_layout.addLayout(self.recent_transactions_layout)
        
        layout.addWidget(recent_frame)
        
        # Apply initial theme
        self.update_theme()
        
    def load_data(self):
        """Load dashboard data from data service"""
        try:
            # Get current year
            current_year = QDate.currentDate().year()
            
            # Get statistics
            stats = self.data_service.get_statistics()
            
            # Update stat cards
            self.update_stat_cards(stats)
            
            # Get monthly trend data
            monthly_trend = self.data_service.get_monthly_trend(current_year)
            self.monthly_chart.set_data(monthly_trend['monthly_data'])
            
            # Get category stats
            category_stats = stats['category_stats']
            # Add type information to category stats
            for stat in category_stats:
                # Determine type based on total_amount (positive for income, negative for expense)
                stat['type'] = 'income' if stat['total_amount'] > 0 else 'expense'
            self.category_chart.set_data(category_stats, type_filter='expense')
            
            # Get recent transactions
            recent_transactions, _ = self.data_service.get_transactions(page=1, page_size=5)
            self.update_recent_transactions(recent_transactions)
            
        except Exception as e:
            print(f"加载仪表盘数据失败: {str(e)}")
    
    def update_stat_cards(self, stats):
        """Update statistics cards with real data"""
        # Update income card
        income_card = self.findChild(QFrame, "income_card")
        if income_card:
            value_label = income_card.findChild(QLabel, "value_label")
            if value_label:
                value_label.setText(f"¥{stats['total_income']:.2f}")
        
        # Update expense card
        expense_card = self.findChild(QFrame, "expense_card")
        if expense_card:
            value_label = expense_card.findChild(QLabel, "value_label")
            if value_label:
                value_label.setText(f"¥{stats['total_expense']:.2f}")
        
        # Update balance card
        balance_card = self.findChild(QFrame, "balance_card")
        if balance_card:
            value_label = balance_card.findChild(QLabel, "value_label")
            if value_label:
                value_label.setText(f"¥{stats['balance']:.2f}")
    
    def update_recent_transactions(self, transactions):
        """Update recent transactions list"""
        # Clear existing items
        for i in reversed(range(self.recent_transactions_layout.count())):
            widget = self.recent_transactions_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        # Add new transactions
        for t in transactions:
            description = t.description
            amount = f"¥{t.amount:.2f}" if t.type == 'income' else f"-¥{t.amount:.2f}"
            date = t.date.strftime('%Y-%m-%d')
            transaction_widget = self.create_transaction_item(description, amount, date)
            self.recent_transactions_layout.addWidget(transaction_widget)
    
    def create_stat_card(self, grid: QGridLayout, row: int, col: int, title: str, value: str, icon: str, color: QColor, card_id: str = None):
        """Create a statistics card"""
        card = QFrame()
        card.setFixedHeight(100)
        if card_id:
            card.setObjectName(card_id)
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(15, 10, 15, 10)
        
        # Icon section
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Arial", 24))
        icon_label.setFixedWidth(40)
        icon_label.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(icon_label)
        
        # Vertical line separator
        separator = QFrame()
        separator.setFrameShape(QFrame.VLine)
        separator.setFixedWidth(1)
        separator.setStyleSheet("background-color: #bdc3c7;")
        card_layout.addWidget(separator)
        
        # Content section
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(15, 0, 0, 0)
        content_layout.setSpacing(5)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Microsoft YaHei", 10))
        content_layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        value_label.setStyleSheet(f"color: {color.name()};")
        value_label.setObjectName("value_label")
        content_layout.addWidget(value_label)
        
        card_layout.addLayout(content_layout)
        
        grid.addWidget(card, row, col)
        
    def create_transaction_item(self, description: str, amount: str, date: str) -> QWidget:
        """Create a transaction list item"""
        item = QWidget()
        item.setFixedHeight(40)
        layout = QHBoxLayout(item)
        layout.setContentsMargins(0, 0, 0, 0)
        
        desc_label = QLabel(description)
        desc_label.setFont(QFont("Microsoft YaHei", 9))
        layout.addWidget(desc_label)
        
        # Spacer
        layout.addStretch()
        
        date_label = QLabel(date)
        date_label.setFont(QFont("Microsoft YaHei", 8))
        date_label.setStyleSheet("color: #7f8c8d;")
        date_label.setFixedWidth(60)
        date_label.setAlignment(Qt.AlignRight)
        layout.addWidget(date_label)
        
        amount_label = QLabel(amount)
        amount_label.setFont(QFont("Microsoft YaHei", 9, QFont.Bold))
        amount_label.setFixedWidth(80)
        amount_label.setAlignment(Qt.AlignRight)
        # Set color based on amount (positive/negative)
        if amount.startswith("-"):
            amount_label.setStyleSheet("color: #e74c3c;")
        else:
            amount_label.setStyleSheet("color: #2ecc71;")
        layout.addWidget(amount_label)
        
        return item
        
    def update_theme(self):
        """Update dashboard styles when theme changes"""
        theme = ThemeManager.get_current_theme()
        
        # Update stat cards
        for child in self.findChildren(QFrame):
            if child.height() == 100:  # Identify stat cards
                if theme == "dark":
                    child.setStyleSheet("QFrame { background-color: #34495e; border-radius: 8px; }")
                else:
                    child.setStyleSheet("QFrame { background-color: white; border-radius: 8px; }")
                    
        # Update recent transactions frame
        recent_frames = [f for f in self.findChildren(QFrame) if f.height() != 100 and f.frameShape() == QFrame.NoFrame]
        if recent_frames:
            if theme == "dark":
                recent_frames[0].setStyleSheet("QFrame { background-color: #34495e; border-radius: 8px; }")
            else:
                recent_frames[0].setStyleSheet("QFrame { background-color: white; border-radius: 8px; }")