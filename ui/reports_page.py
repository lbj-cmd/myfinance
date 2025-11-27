from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout, QProgressBar
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from utils.theme_manager import ThemeManager
from core.data_service import DataService
from ui.charts import ChartWidget
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class ReportsPage(QWidget):
    """Reports and analytics page"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("报表")
        
        # Initialize data service
        self.data_service = DataService()
        
        # Initialize UI
        self.init_ui()
        
        # Load initial data
        self.load_data()
        
    def init_ui(self):
        """Initialize reports UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title_label = QLabel("财务报表")
        title_label.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        layout.addWidget(title_label)
        
        # Monthly summary cards
        summary_grid = QGridLayout()
        summary_grid.setSpacing(15)
        
        # Create summary cards
        self.create_summary_card(summary_grid, 0, 0, "本月收入", "¥12,345.67", "目标: ¥15,000.00", 82)
        self.create_summary_card(summary_grid, 0, 1, "本月支出", "¥8,901.23", "预算: ¥10,000.00", 89)
        self.create_summary_card(summary_grid, 1, 0, "储蓄率", "27.9%", "目标: 30%", 93)
        self.create_summary_card(summary_grid, 1, 1, "投资收益", "¥1,234.56", "收益率: 4.5%", 100)
        
        layout.addLayout(summary_grid)
        
        # Category breakdown section
        category_frame = QFrame()
        category_layout = QVBoxLayout(category_frame)
        category_layout.setContentsMargins(15, 15, 15, 15)
        
        category_title = QLabel("支出分类 breakdown")
        category_title.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        category_layout.addWidget(category_title)
        
        # Add category items
        categories = [
            ("餐饮", 25, QColor(231, 76, 60)),
            ("交通", 15, QColor(52, 152, 219)),
            ("购物", 20, QColor(155, 89, 182)),
            ("娱乐", 10, QColor(243, 156, 18)),
            ("医疗", 8, QColor(46, 204, 113)),
            ("其他", 22, QColor(149, 165, 166))
        ]
        
        for name, percentage, color in categories:
            self.create_category_item(category_layout, name, percentage, color)
            
        layout.addWidget(category_frame)
        
        # Charts section
        charts_frame = QFrame()
        charts_layout = QHBoxLayout(charts_frame)
        charts_layout.setContentsMargins(15, 15, 15, 15)
        charts_layout.setSpacing(15)
        
        # Monthly trend chart
        monthly_chart_frame = QFrame()
        monthly_chart_layout = QVBoxLayout(monthly_chart_frame)
        monthly_chart_layout.setContentsMargins(10, 10, 10, 10)
        
        monthly_chart_title = QLabel("月度趋势图")
        monthly_chart_title.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        monthly_chart_title.setAlignment(Qt.AlignCenter)
        monthly_chart_layout.addWidget(monthly_chart_title)
        
        self.monthly_chart = ChartWidget()
        monthly_chart_layout.addWidget(self.monthly_chart)
        charts_layout.addWidget(monthly_chart_frame)
        
        # Income vs Expense chart
        income_expense_chart_frame = QFrame()
        income_expense_chart_layout = QVBoxLayout(income_expense_chart_frame)
        income_expense_chart_layout.setContentsMargins(10, 10, 10, 10)
        
        income_expense_chart_title = QLabel("收支对比图")
        income_expense_chart_title.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        income_expense_chart_title.setAlignment(Qt.AlignCenter)
        income_expense_chart_layout.addWidget(income_expense_chart_title)
        
        self.income_expense_chart = ChartWidget()
        income_expense_chart_layout.addWidget(self.income_expense_chart)
        charts_layout.addWidget(income_expense_chart_frame)
        
        layout.addWidget(charts_frame)
        
        # Apply initial theme
        self.update_theme()
    
    def load_data(self):
        """Load data from data service and update charts"""
        try:
            # Get current year data
            current_year = datetime.now().year
            
            # Get monthly trend data
            monthly_trend = self.data_service.get_monthly_trend(current_year)
            
            # Update monthly trend chart
            self.monthly_chart.draw_monthly_income_expense_chart(monthly_trend['monthly_data'])
            
            # Get top expense categories
            top_expense_categories = self.data_service.get_top_categories(limit=5, type='expense')
            
            # Update income vs expense chart
            self.income_expense_chart.draw_category_pie_chart(top_expense_categories, title="支出分类占比")
            
        except Exception as e:
            logger.error(f"加载数据失败: {str(e)}")
        
    def create_summary_card(self, grid: QGridLayout, row: int, col: int, title: str, value: str, subtitle: str, progress: int):
        """Create a summary card with progress bar"""
        card = QFrame()
        card.setFixedHeight(120)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 10, 15, 10)
        card_layout.setSpacing(10)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Microsoft YaHei", 10))
        card_layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        value_label.setStyleSheet("color: #3498db;")
        card_layout.addWidget(value_label)
        
        subtitle_label = QLabel(subtitle)
        subtitle_label.setFont(QFont("Microsoft YaHei", 8))
        subtitle_label.setStyleSheet("color: #7f8c8d;")
        card_layout.addWidget(subtitle_label)
        
        # Progress bar
        progress_bar = QProgressBar()
        progress_bar.setValue(progress)
        progress_bar.setTextVisible(False)
        progress_bar.setFixedHeight(6)
        card_layout.addWidget(progress_bar)
        
        grid.addWidget(card, row, col)
        
    def create_category_item(self, layout: QVBoxLayout, name: str, percentage: int, color: QColor):
        """Create a category breakdown item"""
        item = QWidget()
        item.setFixedHeight(40)
        item_layout = QHBoxLayout(item)
        item_layout.setContentsMargins(0, 0, 0, 0)
        
        # Color indicator
        indicator = QFrame()
        indicator.setFixedWidth(4)
        indicator.setStyleSheet(f"background-color: {color.name()};")
        item_layout.addWidget(indicator)
        
        # Name
        name_label = QLabel(name)
        name_label.setFont(QFont("Microsoft YaHei", 9))
        name_label.setFixedWidth(80)
        name_label.setContentsMargins(10, 0, 0, 0)
        item_layout.addWidget(name_label)
        
        # Spacer
        item_layout.addStretch()
        
        # Percentage
        percentage_label = QLabel(f"{percentage}%")
        percentage_label.setFont(QFont("Microsoft YaHei", 9, QFont.Bold))
        percentage_label.setFixedWidth(40)
        percentage_label.setAlignment(Qt.AlignRight)
        item_layout.addWidget(percentage_label)
        
        # Progress bar
        progress_bar = QProgressBar()
        progress_bar.setValue(percentage)
        progress_bar.setTextVisible(False)
        progress_bar.setFixedHeight(12)
        progress_bar.setFixedWidth(150)
        item_layout.addWidget(progress_bar)
        
        layout.addWidget(item)
        
    def create_chart_placeholder(self, title: str) -> QFrame:
        """Create a chart placeholder"""
        chart = QFrame()
        chart.setFixedHeight(200)
        chart_layout = QVBoxLayout(chart)
        chart_layout.setContentsMargins(10, 10, 10, 10)
        
        chart_title = QLabel(title)
        chart_title.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        chart_title.setAlignment(Qt.AlignCenter)
        chart_layout.addWidget(chart_title)
        
        # Placeholder content
        placeholder = QLabel("📊 图表区域")
        placeholder.setFont(QFont("Arial", 24))
        placeholder.setAlignment(Qt.AlignCenter)
        placeholder.setStyleSheet("color: #bdc3c7;")
        chart_layout.addWidget(placeholder)
        
        return chart
        
    def update_theme(self):
        """Update reports styles when theme changes"""
        theme = ThemeManager.get_current_theme()
        
        # Update summary cards
        for child in self.findChildren(QFrame):
            if child.height() == 120:  # Identify summary cards
                if theme == "dark":
                    child.setStyleSheet("QFrame { background-color: #34495e; border-radius: 8px; }")
                else:
                    child.setStyleSheet("QFrame { background-color: white; border-radius: 8px; }")
                    
        # Update category and charts frames
        other_frames = [f for f in self.findChildren(QFrame) if f.height() != 120 and f.frameShape() == QFrame.NoFrame]
        for frame in other_frames:
            if theme == "dark":
                frame.setStyleSheet("QFrame { background-color: #34495e; border-radius: 8px; }")
            else:
                frame.setStyleSheet("QFrame { background-color: white; border-radius: 8px; }")
                
        # Update progress bars
        for progress_bar in self.findChildren(QProgressBar):
            if theme == "dark":
                progress_bar.setStyleSheet(
                    "QProgressBar { background-color: #2c3e50; border-radius: 3px; }"
                    "QProgressBar::chunk { background-color: #3498db; border-radius: 3px; }"
                )
            else:
                progress_bar.setStyleSheet(
                    "QProgressBar { background-color: #ecf0f1; border-radius: 3px; }"
                    "QProgressBar::chunk { background-color: #3498db; border-radius: 3px; }"
                )
        
        # Update charts theme
        self.monthly_chart.update_theme()
        self.income_expense_chart.update_theme()
        
        # Redraw charts to apply theme changes
        self.load_data()