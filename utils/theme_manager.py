from PySide6.QtCore import QObject, Signal, QSettings
from PySide6.QtGui import QPalette, QColor

class ThemeManager(QObject):
    """Manages application theme (dark/light mode)"""
    theme_changed = Signal(str)
    
    # Theme constants
    LIGHT_THEME = "light"
    DARK_THEME = "dark"
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.settings = QSettings("MyFinance", "Theme")
        self.current_theme = self.settings.value("current_theme", self.LIGHT_THEME)
        
    @classmethod
    def get_current_theme(cls) -> str:
        """Get current theme from settings"""
        settings = QSettings("MyFinance", "Theme")
        return settings.value("current_theme", cls.LIGHT_THEME)
        
    def toggle_theme(self):
        """Toggle between dark and light themes"""
        if self.current_theme == self.LIGHT_THEME:
            self.set_dark_theme()
        else:
            self.set_light_theme()
            
    def set_light_theme(self):
        """Apply light theme"""
        self.current_theme = self.LIGHT_THEME
        self.settings.setValue("current_theme", self.current_theme)
        self.apply_theme()
        self.theme_changed.emit(self.current_theme)
        
    def set_dark_theme(self):
        """Apply dark theme"""
        self.current_theme = self.DARK_THEME
        self.settings.setValue("current_theme", self.current_theme)
        self.apply_theme()
        self.theme_changed.emit(self.current_theme)
        
    def apply_theme(self):
        """Apply the current theme to the application"""
        if not self.parent:
            return
            
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        palette = QPalette()
        
        if self.current_theme == self.DARK_THEME:
            # Dark theme colors
            palette.setColor(QPalette.Window, QColor(44, 62, 80))
            palette.setColor(QPalette.WindowText, QColor(236, 240, 241))
            palette.setColor(QPalette.Base, QColor(35, 53, 70))
            palette.setColor(QPalette.AlternateBase, QColor(52, 73, 94))
            palette.setColor(QPalette.ToolTipBase, QColor(236, 240, 241))
            palette.setColor(QPalette.ToolTipText, QColor(236, 240, 241))
            palette.setColor(QPalette.Text, QColor(236, 240, 241))
            palette.setColor(QPalette.Button, QColor(52, 73, 94))
            palette.setColor(QPalette.ButtonText, QColor(236, 240, 241))
            palette.setColor(QPalette.BrightText, QColor(231, 76, 60))
            palette.setColor(QPalette.Link, QColor(52, 152, 219))
            palette.setColor(QPalette.Highlight, QColor(52, 152, 219))
            palette.setColor(QPalette.HighlightedText, QColor(236, 240, 241))
            palette.setColor(QPalette.Disabled, QPalette.Text, QColor(149, 165, 166))
            palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(149, 165, 166))
        else:
            # Light theme colors
            palette.setColor(QPalette.Window, QColor(240, 240, 240))
            palette.setColor(QPalette.WindowText, QColor(44, 62, 80))
            palette.setColor(QPalette.Base, QColor(255, 255, 255))
            palette.setColor(QPalette.AlternateBase, QColor(245, 245, 245))
            palette.setColor(QPalette.ToolTipBase, QColor(255, 255, 255))
            palette.setColor(QPalette.ToolTipText, QColor(44, 62, 80))
            palette.setColor(QPalette.Text, QColor(44, 62, 80))
            palette.setColor(QPalette.Button, QColor(240, 240, 240))
            palette.setColor(QPalette.ButtonText, QColor(44, 62, 80))
            palette.setColor(QPalette.BrightText, QColor(231, 76, 60))
            palette.setColor(QPalette.Link, QColor(52, 152, 219))
            palette.setColor(QPalette.Highlight, QColor(52, 152, 219))
            palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255))
            palette.setColor(QPalette.Disabled, QPalette.Text, QColor(149, 165, 166))
            palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(149, 165, 166))
            
        app.setPalette(palette)
        
        # Update sidebar theme
        if hasattr(self.parent, 'sidebar'):
            self.parent.sidebar.update_theme()
            
        # Update all pages theme
        if hasattr(self.parent, 'pages'):
            for page in self.parent.pages.values():
                if hasattr(page, 'update_theme'):
                    page.update_theme()