from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QProgressBar, QPushButton, QHBoxLayout
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

class ProgressDialog(QDialog):
    """进度条弹窗组件"""
    cancel_clicked = Signal()  # 取消按钮点击信号
    
    def __init__(self, title="请稍候...", message="正在处理中...", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(350, 120)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowContextHelpButtonHint)
        
        self.init_ui(message)
        
    def init_ui(self, message):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 消息标签
        self.message_label = QLabel(message)
        self.message_label.setFont(QFont("Microsoft YaHei", 9))
        self.message_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.message_label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        # 按钮布局
        button_layout = QHBoxLayout()
        
        # 取消按钮
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFont(QFont("Microsoft YaHei", 9))
        self.cancel_button.clicked.connect(self.on_cancel_clicked)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        
    def set_progress(self, value):
        """设置进度条值"""
        self.progress_bar.setValue(value)
        
    def set_message(self, message):
        """设置消息文本"""
        self.message_label.setText(message)
        
    def on_cancel_clicked(self):
        """取消按钮点击事件"""
        self.cancel_clicked.emit()
        self.reject()
