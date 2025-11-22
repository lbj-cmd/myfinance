from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor
from utils.theme_manager import ThemeManager

class DashboardPage(QWidget):
    """Dashboard overview page"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("概览")
        
        # Initialize UI
        self.init_ui()
        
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
        self.create_stat_card(stats_grid, 0, 0, "总收入", "¥12,345.67", "📈", QColor(46, 204, 113))
        self.create_stat_card(stats_grid, 0, 1, "总支出", "¥8,901.23", "📉", QColor(231, 76, 60))
        self.create_stat_card(stats_grid, 1, 0, "结余", "¥3,444.44", "💰", QColor(52, 152, 219))
        self.create_stat_card(stats_grid, 1, 1, "本月预算", "¥10,000.00", "🎯", QColor(155, 89, 182))
        
        layout.addLayout(stats_grid)
        
        # Recent transactions section
        recent_frame = QFrame()
        recent_layout = QVBoxLayout(recent_frame)
        recent_layout.setContentsMargins(15, 15, 15, 15)
        
        recent_title = QLabel("最近交易")
        recent_title.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        recent_layout.addWidget(recent_title)
        
        # Add mock recent transactions
        for i in range(5):
            transaction_widget = self.create_transaction_item(f"交易 {i+1}", f"¥{100+i*50}.00", f"2024-01-{15+i}")
            recent_layout.addWidget(transaction_widget)
            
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