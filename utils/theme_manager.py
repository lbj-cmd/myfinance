from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QApplication

class ThemeManager(QObject):
    theme_changed = Signal(bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._dark_mode = False
        self._current_theme = None
        
    @property
    def dark_mode(self):
        return self._dark_mode
    
    @dark_mode.setter
    def dark_mode(self, value):
        if self._dark_mode != value:
            self._dark_mode = value
            self.apply_theme()
            self.theme_changed.emit(value)
    
    def apply_theme(self):
        if self._dark_mode:
            self.apply_dark_theme()
        else:
            self.apply_light_theme()
    
    def apply_light_theme(self):
        qss = """QMainWindow {
            background-color: #f5f5f5;
        }
        
        QWidget {
            background-color: #ffffff;
            color: #333333;
        }
        
        QPushButton {
            background-color: #e0e0e0;
            border: none;
            padding: 10px;
            border-radius: 4px;
            color: #333333;
        }
        
        QPushButton:hover {
            background-color: #bdbdbd;
        }
        
        QPushButton[pressed="true"] {
            background-color: #9e9e9e;
        }
        
        QPushButton[active="true"] {
            background-color: #2196f3;
            color: #ffffff;
        }
        
        QLabel {
            color: #333333;
        }
        
        QTableView {
            background-color: #ffffff;
            gridline-color: #e0e0e0;
            border: 1px solid #e0e0e0;
        }
        
        QTableView::item {
            padding: 8px;
            border-bottom: 1px solid #f0f0f0;
        }
        
        QTableView::item:selected {
            background-color: #e3f2fd;
            color: #1976d2;
        }
        
        QHeaderView::section {
            background-color: #f5f5f5;
            padding: 8px;
            border: 1px solid #e0e0e0;
            font-weight: bold;
        }
        
        QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
            background-color: #ffffff;
            border: 1px solid #e0e0e0;
            padding: 6px;
            border-radius: 4px;
            color: #333333;
        }
        
        QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
            border-color: #2196f3;
        }
        
        QWidget#sidebar {
            background-color: #ffffff;
            border-right: 1px solid #e0e0e0;
        }
        
        QLabel#title_label {
            background-color: #2196f3;
            color: #ffffff;
        }
        
        QPushButton#nav_button {
            background-color: transparent;
            border: none;
            text-align: left;
            padding-left: 20px;
        }
        
        QPushButton#nav_button:hover {
            background-color: #f5f5f5;
        }
        
        QPushButton#nav_button[active="true"] {
            background-color: #e3f2fd;
            color: #1976d2;
        }
        
        QWidget#page_container {
            background-color: #fafafa;
        }
        
        QGroupBox {
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            margin-top: 1ex;
            font-weight: bold;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }
        
        QScrollBar:vertical {
            background-color: #f5f5f5;
            width: 10px;
            border-radius: 5px;
        }
        
        QScrollBar::handle:vertical {
            background-color: #bdbdbd;
            border-radius: 5px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #9e9e9e;
        }"""
        
        app = QApplication.instance()
        app.setStyleSheet(qss)
    
    def apply_dark_theme(self):
        qss = """QMainWindow {
            background-color: #121212;
        }
        
        QWidget {
            background-color: #1e1e1e;
            color: #e0e0e0;
        }
        
        QPushButton {
            background-color: #2d2d30;
            border: none;
            padding: 10px;
            border-radius: 4px;
            color: #e0e0e0;
        }
        
        QPushButton:hover {
            background-color: #3e3e42;
        }
        
        QPushButton[pressed="true"] {
            background-color: #4e4e52;
        }
        
        QPushButton[active="true"] {
            background-color: #1976d2;
            color: #ffffff;
        }
        
        QLabel {
            color: #e0e0e0;
        }
        
        QTableView {
            background-color: #2d2d30;
            gridline-color: #3e3e42;
            border: 1px solid #3e3e42;
        }
        
        QTableView::item {
            padding: 8px;
            border-bottom: 1px solid #3e3e42;
        }
        
        QTableView::item:selected {
            background-color: #1976d2;
            color: #ffffff;
        }
        
        QHeaderView::section {
            background-color: #2d2d30;
            padding: 8px;
            border: 1px solid #3e3e42;
            font-weight: bold;
            color: #e0e0e0;
        }
        
        QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
            background-color: #2d2d30;
            border: 1px solid #3e3e42;
            padding: 6px;
            border-radius: 4px;
            color: #e0e0e0;
        }
        
        QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
            border-color: #1976d2;
        }
        
        QWidget#sidebar {
            background-color: #1e1e1e;
            border-right: 1px solid #3e3e42;
        }
        
        QLabel#title_label {
            background-color: #1976d2;
            color: #ffffff;
        }
        
        QPushButton#nav_button {
            background-color: transparent;
            border: none;
            text-align: left;
            padding-left: 20px;
        }
        
        QPushButton#nav_button:hover {
            background-color: #2d2d30;
        }
        
        QPushButton#nav_button[active="true"] {
            background-color: #1976d2;
            color: #ffffff;
        }
        
        QWidget#page_container {
            background-color: #1e1e1e;
        }
        
        QGroupBox {
            border: 1px solid #3e3e42;
            border-radius: 4px;
            margin-top: 1ex;
            font-weight: bold;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            color: #e0e0e0;
        }
        
        QScrollBar:vertical {
            background-color: #2d2d30;
            width: 10px;
            border-radius: 5px;
        }
        
        QScrollBar::handle:vertical {
            background-color: #4e4e52;
            border-radius: 5px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #5e5e62;
        }"""
        
        app = QApplication.instance()
        app.setStyleSheet(qss)