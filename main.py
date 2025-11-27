import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QFont

# Import custom components and pages
from ui.sidebar import Sidebar
from ui.dashboard_page import DashboardPage
from ui.ledger_page import LedgerPage
from ui.reports_page import ReportsPage
from ui.settings_page import SettingsPage
from utils.theme_manager import ThemeManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MyFinance - 专业财务管理软件")
        self.setGeometry(100, 100, 1200, 800)
        
        # Initialize theme manager
        self.theme_manager = ThemeManager(self)
        
        # Create central widget and main layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Create sidebar
        self.sidebar = Sidebar(self)
        self.main_layout.addWidget(self.sidebar, 1)
        
        # Create stacked widget for pages
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget, 4)
        
        # Initialize pages
        self.init_pages()
        
        # Connect sidebar signal to page switching
        self.sidebar.page_selected.connect(self.switch_page)
        
        # Apply initial theme
        self.theme_manager.apply_theme()
        
    def init_pages(self):
        """Initialize all application pages"""
        self.pages = {
            "dashboard": DashboardPage(self),
            "ledger": LedgerPage(self),
            "reports": ReportsPage(self),
            "settings": SettingsPage(self)
        }
        
        for page in self.pages.values():
            self.stacked_widget.addWidget(page)
        
        # Show dashboard by default
        self.stacked_widget.setCurrentWidget(self.pages["dashboard"])
        
    def switch_page(self, page_name: str):
        """Switch to the specified page"""
        if page_name in self.pages:
            self.stacked_widget.setCurrentWidget(self.pages[page_name])
            self.setWindowTitle(f"MyFinance - {self.pages[page_name].windowTitle()}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Set application font
    font = QFont("Microsoft YaHei", 9)
    app.setFont(font)
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())