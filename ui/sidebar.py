from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QSpacerItem, QSizePolicy
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QIcon, QFont
from utils.theme_manager import ThemeManager

class Sidebar(QWidget):
    """Sidebar navigation component"""
    page_selected = Signal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setFixedWidth(200)
        self.current_page = "dashboard"
        
        # Initialize UI
        self.init_ui()
        
    def init_ui(self):
        """Initialize sidebar UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 20, 10, 20)
        layout.setSpacing(10)
        
        # App title
        title_label = QLabel("MyFinance")
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 20px;")
        layout.addWidget(title_label)
        
        # Navigation buttons
        self.nav_buttons = {
            "dashboard": self.create_nav_button("概览", "📊"),
            "ledger": self.create_nav_button("账本", "📋"),
            "reports": self.create_nav_button("报表", "📈"),
            "settings": self.create_nav_button("设置", "⚙️")
        }
        
        for name, button in self.nav_buttons.items():
            layout.addWidget(button)
        
        # Spacer to push buttons to top
        spacer = QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding)
        layout.addItem(spacer)
        
        # Version info
        version_label = QLabel("v1.0.0")
        version_label.setFont(QFont("Microsoft YaHei", 8))
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setStyleSheet("color: #7f8c8d;")
        layout.addWidget(version_label)
        
    def create_nav_button(self, text: str, icon: str) -> QPushButton:
        """Create a navigation button with icon and text"""
        button = QPushButton(f"{icon} {text}")
        button.setFont(QFont("Microsoft YaHei", 10))
        button.setFixedHeight(45)
        button.setStyleSheet(self.get_button_style())
        button.setCursor(Qt.PointingHandCursor)
        button.clicked.connect(lambda _, name=self.get_button_name(text): self.on_button_click(name))
        
        return button
        
    def get_button_name(self, text: str) -> str:
        """Map button text to page name"""
        mapping = {
            "概览": "dashboard",
            "账本": "ledger",
            "报表": "reports",
            "设置": "settings"
        }
        return mapping.get(text, "dashboard")
        
    def on_button_click(self, page_name: str):
        """Handle navigation button clicks"""
        self.current_page = page_name
        self.update_button_states()
        self.page_selected.emit(page_name)
        
    def update_button_states(self):
        """Update button styles based on current page"""
        for name, button in self.nav_buttons.items():
            if name == self.current_page:
                button.setStyleSheet(self.get_button_style(active=True))
            else:
                button.setStyleSheet(self.get_button_style(active=False))
                
    def get_button_style(self, active: bool = False) -> str:
        """Get button style based on active state and theme"""
        theme = ThemeManager.get_current_theme()
        
        if theme == "dark":
            if active:
                return ""
                return "QPushButton { background-color: #34495e; color: white; border-radius: 8px; padding-left: 15px; text-align: left; }"
            else:
                return "QPushButton { background-color: transparent; color: #bdc3c7; border-radius: 8px; padding-left: 15px; text-align: left; } QPushButton:hover { background-color: #34495e; }"
        else:
            if active:
                return "QPushButton { background-color: #3498db; color: white; border-radius: 8px; padding-left: 15px; text-align: left; }"
            else:
                return "QPushButton { background-color: transparent; color: #2c3e50; border-radius: 8px; padding-left: 15px; text-align: left; } QPushButton:hover { background-color: #ecf0f1; }"
                
    def update_theme(self):
        """Update sidebar styles when theme changes"""
        self.update_button_states()