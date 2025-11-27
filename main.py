import sys
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QStackedWidget
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

from ui.dashboard import DashboardPage
from ui.ledger import LedgerPage
from ui.reports import ReportsPage
from ui.settings import SettingsPage
from utils.theme_manager import ThemeManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MyFinance - 专业财务软件")
        self.setGeometry(100, 100, 1200, 800)
        
        # 主题管理器
        self.theme_manager = ThemeManager(self)
        
        # 创建主部件
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        # 主布局
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建侧边栏
        self.create_sidebar(main_layout)
        
        # 创建页面堆叠
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)
        
        # 创建页面
        self.create_pages()
        
        # 应用初始主题
        self.theme_manager.apply_theme()
        
    def create_sidebar(self, layout):
        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)
        
        # 标题
        title_label = QLabel("MyFinance")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Arial", 16, QFont.Bold))
        title_label.setFixedHeight(60)
        sidebar_layout.addWidget(title_label)
        
        # 导航按钮
        self.nav_buttons = []
        nav_items = [
            ("概览", "dashboard"),
            ("账本", "ledger"),
            ("报表", "reports"),
            ("设置", "settings")
        ]
        
        for text, page in nav_items:
            button = QPushButton(text)
            button.setFixedHeight(50)
            button.setFont(QFont("Arial", 12))
            button.setProperty("page", page)
            button.clicked.connect(self.on_nav_button_clicked)
            self.nav_buttons.append(button)
            sidebar_layout.addWidget(button)
        
        # 填充空间
        sidebar_layout.addStretch()
        
        layout.addWidget(sidebar)
        
    def create_pages(self):
        self.dashboard_page = DashboardPage()
        self.ledger_page = LedgerPage()
        self.reports_page = ReportsPage()
        self.settings_page = SettingsPage(self.theme_manager)
        
        self.stacked_widget.addWidget(self.dashboard_page)
        self.stacked_widget.addWidget(self.ledger_page)
        self.stacked_widget.addWidget(self.reports_page)
        self.stacked_widget.addWidget(self.settings_page)
        
    def on_nav_button_clicked(self):
        button = self.sender()
        page = button.property("page")
        
        # 更新按钮样式
        for btn in self.nav_buttons:
            btn.setProperty("active", btn == button)
            self.theme_manager.apply_theme()
        
        # 切换页面
        if page == "dashboard":
            self.stacked_widget.setCurrentWidget(self.dashboard_page)
        elif page == "ledger":
            self.stacked_widget.setCurrentWidget(self.ledger_page)
        elif page == "reports":
            self.stacked_widget.setCurrentWidget(self.reports_page)
        elif page == "settings":
            self.stacked_widget.setCurrentWidget(self.settings_page)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())