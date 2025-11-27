from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, 
                               QVBoxLayout, QPushButton, QStackedWidget)
from PySide6.QtCore import Qt
from ui.overview_page import OverviewPage
from ui.ledger_page import LedgerPage
from ui.reports_page import ReportsPage
from ui.settings_page import SettingsPage

class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self):
        super().__init__()
        self.is_dark_mode = False
        self.init_ui()
        self.load_theme()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle('我的财务软件')
        self.setGeometry(100, 100, 1200, 800)
        
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 侧边栏
        self.sidebar = self.create_sidebar()
        main_layout.addWidget(self.sidebar)
        
        # 页面堆叠
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget, 1)
        
        # 创建页面
        self.create_pages()
    
    def create_sidebar(self):
        """创建侧边栏"""
        sidebar = QWidget()
        sidebar.setObjectName('sidebar')
        sidebar.setFixedWidth(200)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(0)
        
        # 侧边栏按钮
        self.btn_overview = self.create_sidebar_button('概览')
        self.btn_ledger = self.create_sidebar_button('账本')
        self.btn_reports = self.create_sidebar_button('报表')
        self.btn_settings = self.create_sidebar_button('设置')
        
        # 添加按钮到布局
        layout.addWidget(self.btn_overview)
        layout.addWidget(self.btn_ledger)
        layout.addWidget(self.btn_reports)
        layout.addWidget(self.btn_settings)
        layout.addStretch()
        
        # 按钮组
        self.button_group = [self.btn_overview, self.btn_ledger, 
                            self.btn_reports, self.btn_settings]
        
        return sidebar
    
    def create_sidebar_button(self, text):
        """创建侧边栏按钮"""
        button = QPushButton(text)
        button.setObjectName('sidebar_button')
        button.setCheckable(True)
        button.clicked.connect(self.on_sidebar_button_clicked)
        return button
    
    def create_pages(self):
        """创建页面"""
        self.overview_page = OverviewPage()
        self.ledger_page = LedgerPage()
        self.reports_page = ReportsPage()
        self.settings_page = SettingsPage()
        
        # 添加页面到堆叠部件
        self.stacked_widget.addWidget(self.overview_page)
        self.stacked_widget.addWidget(self.ledger_page)
        self.stacked_widget.addWidget(self.reports_page)
        self.stacked_widget.addWidget(self.settings_page)
        
        # 连接设置页面的深色模式信号
        self.settings_page.dark_mode_changed.connect(self.on_dark_mode_changed)
        
        # 默认显示概览页面
        self.btn_overview.setChecked(True)
        self.stacked_widget.setCurrentIndex(0)
    
    def on_sidebar_button_clicked(self):
        """侧边栏按钮点击事件"""
        sender = self.sender()
        if not sender.isChecked():
            sender.setChecked(True)
            return
        
        # 取消其他按钮的选中状态
        for button in self.button_group:
            if button != sender:
                button.setChecked(False)
        
        # 切换页面
        if sender == self.btn_overview:
            self.stacked_widget.setCurrentIndex(0)
        elif sender == self.btn_ledger:
            self.stacked_widget.setCurrentIndex(1)
        elif sender == self.btn_reports:
            self.stacked_widget.setCurrentIndex(2)
        elif sender == self.btn_settings:
            self.stacked_widget.setCurrentIndex(3)
    
    def on_dark_mode_changed(self, is_dark):
        """深色模式改变事件"""
        self.is_dark_mode = is_dark
        self.load_theme()
    
    def load_theme(self):
        """加载主题"""
        if self.is_dark_mode:
            theme_file = 'styles/dark_theme.qss'
        else:
            theme_file = 'styles/light_theme.qss'
        
        try:
            with open(theme_file, 'r', encoding='utf-8') as f:
                style_sheet = f.read()
                print(f"成功加载主题文件: {theme_file}")
                print(f"样式表长度: {len(style_sheet)}")
                self.setStyleSheet(style_sheet)
                print("样式表已设置")
                # 强制更新UI
                self.update()
                self.centralWidget().update()
        except Exception as e:
            print(f"加载主题失败: {e}")
