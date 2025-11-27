from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QProgressBar, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

class ProgressDialog(QDialog):
    """Progress dialog for asynchronous operations"""
    
    # Signal
    cancel_clicked = Signal()
    
    def __init__(self, parent=None, title: str = "正在处理...", message: str = "请稍候"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(300, 120)
        
        # Initialize UI
        self.init_ui(message)
        
    def init_ui(self, message: str):
        """Initialize progress dialog UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Message label
        self.message_label = QLabel(message)
        self.message_label.setFont(QFont("Microsoft YaHei", 9))
        self.message_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.message_label)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        # Buttons layout
        buttons_layout = QHBoxLayout()
        
        # Cancel button
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFont(QFont("Microsoft YaHei", 9))
        self.cancel_button.clicked.connect(self.on_cancel_clicked)
        buttons_layout.addWidget(self.cancel_button)
        
        layout.addLayout(buttons_layout)
        
    def update_progress(self, value: int):
        """Update progress bar value"""
        self.progress_bar.setValue(value)
        
    def update_message(self, message: str):
        """Update message label"""
        self.message_label.setText(message)
        
    def on_cancel_clicked(self):
        """Handle cancel button click"""
        self.cancel_clicked.emit()
        self.reject()
