from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QPushButton, QCheckBox, QGroupBox
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor
from utils.theme_manager import ThemeManager

class SettingsPage(QWidget):
    """Settings page with theme and application settings"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("设置")
        
        # Initialize UI
        self.init_ui()
        
    def init_ui(self):
        """Initialize settings UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title_label = QLabel("应用设置")
        title_label.setFont(QFont("Microsoft YaHei", 16, QFont.Bold))
        layout.addWidget(title_label)
        
        # Appearance settings group
        appearance_group = QGroupBox("外观设置")
        appearance_layout = QVBoxLayout(appearance_group)
        appearance_layout.setContentsMargins(15, 15, 15, 15)
        appearance_layout.setSpacing(15)
        
        # Theme switch
        theme_layout = QHBoxLayout()
        
        theme_label = QLabel("主题模式")
        theme_label.setFont(QFont("Microsoft YaHei", 10))
        theme_layout.addWidget(theme_label)
        
        # Spacer
        theme_layout.addStretch()
        
        # Toggle switch
        self.theme_switch = QPushButton("深色模式")
        self.theme_switch.setFont(QFont("Microsoft YaHei", 9))
        self.theme_switch.setCheckable(True)
        self.theme_switch.setFixedWidth(100)
        self.theme_switch.clicked.connect(self.on_theme_switch)
        
        # Set initial state
        current_theme = ThemeManager.get_current_theme()
        self.theme_switch.setChecked(current_theme == ThemeManager.DARK_THEME)
        self.update_theme_switch_text()
        
        theme_layout.addWidget(self.theme_switch)
        appearance_layout.addLayout(theme_layout)
        
        # Theme preview
        preview_layout = QHBoxLayout()
        
        light_preview = self.create_theme_preview("浅色", ThemeManager.LIGHT_THEME)
        dark_preview = self.create_theme_preview("深色", ThemeManager.DARK_THEME)
        
        preview_layout.addWidget(light_preview)
        preview_layout.addWidget(dark_preview)
        appearance_layout.addLayout(preview_layout)
        
        layout.addWidget(appearance_group)
        
        # Application settings group
        app_group = QGroupBox("应用设置")
        app_layout = QVBoxLayout(app_group)
        app_layout.setContentsMargins(15, 15, 15, 15)
        app_layout.setSpacing(15)
        
        # Notifications
        notify_layout = QHBoxLayout()
        notify_label = QLabel("启用通知")
        notify_label.setFont(QFont("Microsoft YaHei", 10))
        notify_layout.addWidget(notify_label)
        notify_layout.addStretch()
        self.notify_check = QCheckBox()
        notify_layout.addWidget(self.notify_check)
        app_layout.addLayout(notify_layout)
        
        # Auto backup
        backup_layout = QHBoxLayout()
        backup_label = QLabel("自动备份")
        backup_label.setFont(QFont("Microsoft YaHei", 10))
        backup_layout.addWidget(backup_label)
        backup_layout.addStretch()
        self.backup_check = QCheckBox()
        backup_layout.addWidget(self.backup_check)
        app_layout.addLayout(backup_layout)
        
        # Currency format
        currency_layout = QHBoxLayout()
        currency_label = QLabel("货币格式")
        currency_label.setFont(QFont("Microsoft YaHei", 10))
        currency_layout.addWidget(currency_label)
        currency_layout.addStretch()
        self.currency_button = QPushButton("¥ 人民币")
        self.currency_button.setFont(QFont("Microsoft YaHei", 9))
        self.currency_button.setFixedWidth(100)
        currency_layout.addWidget(self.currency_button)
        app_layout.addLayout(currency_layout)
        
        layout.addWidget(app_group)
        
        # About section
        about_frame = QFrame()
        about_layout = QVBoxLayout(about_frame)
        about_layout.setContentsMargins(15, 15, 15, 15)
        
        about_title = QLabel("关于 MyFinance")
        about_title.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        about_layout.addWidget(about_title)
        
        version_label = QLabel("版本: v1.0.0")
        version_label.setFont(QFont("Microsoft YaHei", 9))
        about_layout.addWidget(version_label)
        
        desc_label = QLabel("专业级财务管理软件，帮助您更好地管理个人财务。")
        desc_label.setFont(QFont("Microsoft YaHei", 9))
        desc_label.setWordWrap(True)
        about_layout.addWidget(desc_label)
        
        layout.addWidget(about_frame)
        
        # Apply initial theme
        self.update_theme()
        
    def create_theme_preview(self, name: str, theme: str) -> QWidget:
        """Create a theme preview widget"""
        preview = QWidget()
        preview.setFixedWidth(120)
        preview.setFixedHeight(80)
        layout = QVBoxLayout(preview)
        layout.setContentsMargins(5, 5, 5, 5)
        
        # Preview title
        title_label = QLabel(name)
        title_label.setFont(QFont("Microsoft YaHei", 9))
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Preview content
        content = QFrame()
        content.setFixedHeight(50)
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(5, 5, 5, 5)
        
        # Top bar
        top_bar = QFrame()
        top_bar.setFixedHeight(10)
        content_layout.addWidget(top_bar)
        
        # Content area
        content_area = QFrame()
        content_area.setFixedHeight(25)
        content_area_layout = QHBoxLayout(content_area)
        content_area_layout.setContentsMargins(0, 0, 0, 0)
        
        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(20)
        content_area_layout.addWidget(sidebar)
        
        # Main content
        main_content = QFrame()
        content_area_layout.addWidget(main_content)
        
        content_layout.addWidget(content_area)
        
        layout.addWidget(content)
        
        # Apply theme colors
        if theme == ThemeManager.DARK_THEME:
            content.setStyleSheet(
                "QFrame { background-color: #2c3e50; border-radius: 4px; }"
                "QFrame#top_bar { background-color: #34495e; }"
                "QFrame#sidebar { background-color: #34495e; }"
                "QFrame#main_content { background-color: #2c3e50; }"
            )
        else:
            content.setStyleSheet(
                "QFrame { background-color: #ecf0f1; border-radius: 4px; }"
                "QFrame#top_bar { background-color: #bdc3c7; }"
                "QFrame#sidebar { background-color: #bdc3c7; }"
                "QFrame#main_content { background-color: #ffffff; }"
            )
            
        return preview
        
    def on_theme_switch(self, checked: bool):
        """Handle theme switch toggle"""
        if self.parent and hasattr(self.parent, 'theme_manager'):
            self.parent.theme_manager.toggle_theme()
            self.update_theme_switch_text()
            
    def update_theme_switch_text(self):
        """Update theme switch button text"""
        current_theme = ThemeManager.get_current_theme()
        if current_theme == ThemeManager.DARK_THEME:
            self.theme_switch.setText("深色模式")
        else:
            self.theme_switch.setText("浅色模式")
            
    def update_theme(self):
        """Update settings styles when theme changes"""
        theme = ThemeManager.get_current_theme()
        
        # Update group boxes
        for group in self.findChildren(QGroupBox):
            if theme == "dark":
                group.setStyleSheet(
                    "QGroupBox { background-color: #34495e; border: 1px solid #4a5f7a; border-radius: 8px; margin-top: 10px; }"
                    "QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px 0 5px; color: #ecf0f1; }"
                )
            else:
                group.setStyleSheet(
                    "QGroupBox { background-color: white; border: 1px solid #bdc3c7; border-radius: 8px; margin-top: 10px; }"
                    "QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px 0 5px; color: #2c3e50; }"
                )
                
        # Update about frame
        about_frames = [f for f in self.findChildren(QFrame) if f.frameShape() == QFrame.NoFrame and not isinstance(f.parent(), QGroupBox)]
        for frame in about_frames:
            if theme == "dark":
                frame.setStyleSheet("QFrame { background-color: #34495e; border-radius: 8px; }")
            else:
                frame.setStyleSheet("QFrame { background-color: white; border-radius: 8px; }")