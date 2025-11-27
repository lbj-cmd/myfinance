from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout, QComboBox
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor
from utils.theme_manager import ThemeManager
from core.data_service import DataService
from ui.charts import ChartWidget
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class DashboardPage(QWidget):
    """Dashboard overview page"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("概览")
        
        # Initialize data service
        self.data_service = DataService()
        
        # Current year for statistics
        self.current_year = datetime.now().year
        
        # Initialize UI
        self.init_ui()
        
        # Load initial data
        self.load_data()
        
    def init_ui(self):
        """Initialize dashboard UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Header section
        header_layout = QHBoxLayout()
        
        title_label = QLabel("财务概览")
        title_label.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        header_layout.addWidget(title_label)
        
        # Year selector
        year_label = QLabel("年份:")
        year_label.setFont(QFont("Microsoft YaHei", 9))
        header_layout.addWidget(year_label)
        
        self.year_combo = QComboBox()
        current_year = datetime.now().year
        for year in range(current_year - 5, current_year + 1):
            self.year_combo.addItem(str(year), year)
        self.year_combo.setCurrentText(str(current_year))
        self.year_combo.setFont(QFont("Microsoft YaHei", 9))
        self.year_combo.currentTextChanged.connect(self.on_year_change)
        header_layout.addWidget(self.year_combo)
        
        # Spacer
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        
        # Stats cards grid
        stats_grid = QGridLayout()
        stats_grid.setSpacing(15)
        
        # Create stat cards (will be updated with real data)
        self.income_card = self.create_stat_card(stats_grid, 0, 0, "总收入", "¥0.00", "📈", QColor(46, 204, 113))
        self.expense_card = self.create_stat_card(stats_grid, 0, 1, "总支出", "¥0.00", "📉", QColor(231, 76, 60))
        self.balance_card = self.create_stat_card(stats_grid, 1, 0, "结余", "¥0.00", "💰", QColor(52, 152, 219))
        self.transaction_count_card = self.create_stat_card(stats_grid, 1, 1, "交易次数", "0", "📊", QColor(155, 89, 182))
        
        layout.addLayout(stats_grid)
        
        # Charts section
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)
        
        # Monthly income/expense chart
        monthly_chart_frame = QFrame()
        monthly_chart_layout = QVBoxLayout(monthly_chart_frame)
        monthly_chart_layout.setContentsMargins(15, 15, 15, 15)
        
        monthly_chart_title = QLabel("月度收支对比")
        monthly_chart_title.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        monthly_chart_layout.addWidget(monthly_chart_title)
        
        self.monthly_chart = ChartWidget()
        monthly_chart_layout.addWidget(self.monthly_chart)
        charts_layout.addWidget(monthly_chart_frame, 1)
        
        # Category pie chart
        category_chart_frame = QFrame()
        category_chart_layout = QVBoxLayout(category_chart_frame)
        category_chart_layout.setContentsMargins(15, 15, 15, 15)
        
        category_chart_title = QLabel("支出分类占比")
        category_chart_title.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        category_chart_layout.addWidget(category_chart_title)
        
        self.category_chart = ChartWidget()
        category_chart_layout.addWidget(self.category_chart)
        charts_layout.addWidget(category_chart_frame, 1)
        
        layout.addLayout(charts_layout)
        
        # Recent transactions section
        recent_frame = QFrame()
        recent_layout = QVBoxLayout(recent_frame)
        recent_layout.setContentsMargins(15, 15, 15, 15)
        
        recent_title = QLabel("最近交易")
        recent_title.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        recent_layout.addWidget(recent_title)
        
        # Container for recent transactions (will be updated with real data)
        self.recent_transactions_container = QVBoxLayout()
        self.recent_transactions_container.setSpacing(5)
        recent_layout.addLayout(self.recent_transactions_container)
        
        layout.addWidget(recent_frame)
        
        # Apply initial theme
        self.update_theme()
        
    def create_stat_card(self, grid: QGridLayout, row: int, col: int, title: str, value: str, icon: str, color: QColor):
        """Create a statistics card"""
        card = QFrame()
        card.setFixedHeight(100)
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
        content_layout.addWidget(value_label)
        
        card_layout.addLayout(content_layout)
        
        grid.addWidget(card, row, col)
        
        # Return the value label so we can update it later
        return value_label
        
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
        
    def load_data(self):
        """Load data from data service"""
        try:
            # Get current month statistics
            current_month = datetime.now().month
            start_date = datetime(self.current_year, current_month, 1)
            if current_month == 12:
                end_date = datetime(self.current_year, current_month, 31)
            else:
                end_date = datetime(self.current_year, current_month + 1, 1) - timedelta(days=1)
            
            # Get statistics for current month
            stats = self.data_service.get_statistics(start_date=start_date, end_date=end_date)
            
            # Update stat cards
            self.income_card.setText(f"¥{stats['total_income']:.2f}")
            self.expense_card.setText(f"¥{stats['total_expense']:.2f}")
            self.balance_card.setText(f"¥{stats['balance']:.2f}")
            self.transaction_count_card.setText(str(stats['total_transactions']))
            
            # Get monthly trend data for the selected year
            monthly_trend = self.data_service.get_monthly_trend(self.current_year)
            
            # Update monthly income/expense chart
            self.monthly_chart.draw_monthly_income_expense_chart(monthly_trend['monthly_data'])
            
            # Get top expense categories
            top_expense_categories = self.data_service.get_top_categories(limit=5, type='expense')
            
            # Update category pie chart
            self.category_chart.draw_category_pie_chart(top_expense_categories, title="支出分类占比")
            
            # Get recent transactions
            recent_transactions, _ = self.data_service.get_transactions(page=1, page_size=5)
            
            # Update recent transactions list
            self.update_recent_transactions(recent_transactions)
            
        except Exception as e:
            logger.error(f"加载数据失败: {str(e)}")
    
    def update_recent_transactions(self, transactions):
        """Update recent transactions list"""
        # Clear existing transactions
        while self.recent_transactions_container.count() > 0:
            item = self.recent_transactions_container.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
        
        # Add new transactions
        for transaction in transactions:
            amount = f"¥{transaction.amount:.2f}"
            date = transaction.date.strftime("%Y-%m-%d")
            transaction_widget = self.create_transaction_item(transaction.description, amount, date)
            self.recent_transactions_container.addWidget(transaction_widget)
    
    def on_year_change(self, year_text):
        """Handle year change"""
        self.current_year = int(year_text)
        self.load_data()
    
    def update_theme(self):
        """Update dashboard styles when theme changes"""
        theme = ThemeManager.get_current_theme()
        
        # Update stat cards and chart frames
        for child in self.findChildren(QFrame):
            is_chart_frame = False
            if hasattr(child, "layout"):
                layout = child.layout()
                if layout and layout.count() > 1:
                    widget = layout.itemAt(1).widget()
                    is_chart_frame = isinstance(widget, ChartWidget)
            
            if child.height() == 100 or is_chart_frame:
                if theme == "dark":
                    child.setStyleSheet("QFrame { background-color: #34495e; border-radius: 8px; }")
                else:
                    child.setStyleSheet("QFrame { background-color: white; border-radius: 8px; }")
                    
        # Update recent transactions frame
        recent_frames = []
        for f in self.findChildren(QFrame):
            if f.height() != 100:
                is_chart_frame = False
                if hasattr(f, "layout"):
                    layout = f.layout()
                    if layout and layout.count() > 1:
                        widget = layout.itemAt(1).widget()
                        is_chart_frame = isinstance(widget, ChartWidget)
                if not is_chart_frame:
                    recent_frames.append(f)
        if recent_frames:
            if theme == "dark":
                recent_frames[0].setStyleSheet("QFrame { background-color: #34495e; border-radius: 8px; }")
            else:
                recent_frames[0].setStyleSheet("QFrame { background-color: white; border-radius: 8px; }")
        
        # Update charts theme
        self.monthly_chart.update_theme()
        self.category_chart.update_theme()
        
        # Redraw charts to apply theme changes
        self.load_data()