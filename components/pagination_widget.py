from PySide6.QtWidgets import (QWidget, QHBoxLayout, QPushButton, 
                               QLabel, QSpinBox, QSizePolicy)
from PySide6.QtCore import Qt, Signal

class PaginationWidget(QWidget):
    """分页控制组件"""
    
    # 信号：当前页码改变
    page_changed = Signal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_page = 1
        self.total_pages = 1
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # 上一页按钮
        self.btn_prev = QPushButton('上一页')
        self.btn_prev.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn_prev.clicked.connect(self.on_prev_clicked)
        
        # 页码显示
        self.label_page = QLabel(f'第 {self.current_page} 页 / 共 {self.total_pages} 页')
        self.label_page.setAlignment(Qt.AlignCenter)
        
        # 页码输入框
        self.spin_page = QSpinBox()
        self.spin_page.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.spin_page.setMinimum(1)
        self.spin_page.setMaximum(self.total_pages)
        self.spin_page.setValue(self.current_page)
        self.spin_page.valueChanged.connect(self.on_page_changed)
        
        # 下一页按钮
        self.btn_next = QPushButton('下一页')
        self.btn_next.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.btn_next.clicked.connect(self.on_next_clicked)
        
        # 添加到布局
        layout.addWidget(self.btn_prev)
        layout.addWidget(self.label_page)
        layout.addWidget(self.spin_page)
        layout.addWidget(self.btn_next)
        
        # 调整按钮状态
        self.update_buttons()
    
    def set_total_pages(self, total_pages):
        """设置总页数"""
        self.total_pages = max(1, total_pages)
        self.spin_page.setMaximum(self.total_pages)
        self.current_page = min(self.current_page, self.total_pages)
        self.update_display()
        self.update_buttons()
    
    def get_current_page(self):
        """获取当前页码"""
        return self.current_page
    
    def on_prev_clicked(self):
        """上一页按钮点击事件"""
        if self.current_page > 1:
            self.current_page -= 1
            self.update_display()
            self.update_buttons()
            self.page_changed.emit(self.current_page)
    
    def on_next_clicked(self):
        """下一页按钮点击事件"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.update_display()
            self.update_buttons()
            self.page_changed.emit(self.current_page)
    
    def on_page_changed(self, value):
        """页码输入框改变事件"""
        if value != self.current_page and 1 <= value <= self.total_pages:
            self.current_page = value
            self.update_display()
            self.update_buttons()
            self.page_changed.emit(self.current_page)
    
    def update_display(self):
        """更新显示"""
        self.label_page.setText(f'第 {self.current_page} 页 / 共 {self.total_pages} 页')
        self.spin_page.setValue(self.current_page)
    
    def update_buttons(self):
        """更新按钮状态"""
        self.btn_prev.setEnabled(self.current_page > 1)
        self.btn_next.setEnabled(self.current_page < self.total_pages)
