from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, 
                               QCheckBox, QFrame, QHBoxLayout)
from PySide6.QtCore import Qt, Signal

class SettingsPage(QWidget):
    """设置页面"""
    
    # 信号：深色模式开关改变
    dark_mode_changed = Signal(bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 页面标题
        title_label = QLabel('设置')
        title_label.setObjectName('page_title')
        layout.addWidget(title_label)
        
        # 外观设置区域
        appearance_frame = QFrame()
        appearance_frame.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        appearance_layout = QVBoxLayout(appearance_frame)
        appearance_layout.setContentsMargins(20, 20, 20, 20)
        appearance_layout.setSpacing(15)
        
        # 外观设置标题
        appearance_title = QLabel('外观设置')
        appearance_title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                margin-bottom: 10px;
            }
        """)
        appearance_layout.addWidget(appearance_title)
        
        # 深色模式开关
        dark_mode_layout = QHBoxLayout()
        dark_mode_layout.setSpacing(10)
        
        self.dark_mode_checkbox = QCheckBox('深色模式')
        self.dark_mode_checkbox.setChecked(False)
        self.dark_mode_checkbox.stateChanged.connect(self.on_dark_mode_changed)
        
        dark_mode_layout.addWidget(self.dark_mode_checkbox)
        dark_mode_layout.addStretch()
        
        appearance_layout.addLayout(dark_mode_layout)
        
        layout.addWidget(appearance_frame)
        
        # 其他设置区域
        other_frame = QFrame()
        other_frame.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        other_frame_layout = QVBoxLayout(other_frame)
        other_frame_layout.setContentsMargins(20, 20, 20, 20)
        other_frame_layout.setSpacing(15)
        
        # 其他设置标题
        other_title = QLabel('其他设置')
        other_title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                margin-bottom: 10px;
            }
        """)
        other_frame_layout.addWidget(other_title)
        
        # 占位符设置项
        placeholder_label = QLabel('更多设置项将在后续版本中添加...')
        placeholder_label.setStyleSheet("""
            QLabel {
                color: #999999;
                font-style: italic;
            }
        """)
        other_frame_layout.addWidget(placeholder_label)
        
        layout.addWidget(other_frame)
        
        layout.addStretch()
    
    def on_dark_mode_changed(self, state):
        """深色模式开关改变事件"""
        is_dark = (state == Qt.Checked)
        self.dark_mode_changed.emit(is_dark)
    
    def set_dark_mode(self, is_dark):
        """设置深色模式状态"""
        self.dark_mode_checkbox.setChecked(is_dark)
