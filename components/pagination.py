from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QSpinBox, QComboBox
from PySide6.QtCore import Signal

class PaginationWidget(QWidget):
    page_changed = Signal(int)  # 当前页码变化信号
    page_size_changed = Signal(int)  # 每页显示数量变化信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_page = 1
        self.total_pages = 1
        self.total_items = 0
        self.page_size = 20
        
        self.init_ui()
    
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 10)
        layout.setSpacing(10)
        
        # 首页按钮
        self.first_btn = QPushButton("首页")
        self.first_btn.clicked.connect(self.go_to_first_page)
        layout.addWidget(self.first_btn)
        
        # 上一页按钮
        self.prev_btn = QPushButton("上一页")
        self.prev_btn.clicked.connect(self.go_to_prev_page)
        layout.addWidget(self.prev_btn)
        
        # 页码显示
        self.page_label = QLabel("第 1 页 / 共 1 页")
        layout.addWidget(self.page_label)
        
        # 下一页按钮
        self.next_btn = QPushButton("下一页")
        self.next_btn.clicked.connect(self.go_to_next_page)
        layout.addWidget(self.next_btn)
        
        # 末页按钮
        self.last_btn = QPushButton("末页")
        self.last_btn.clicked.connect(self.go_to_last_page)
        layout.addWidget(self.last_btn)
        
        # 分隔符
        layout.addStretch()
        
        # 跳转到页码
        self.jump_label = QLabel("跳转到:")
        layout.addWidget(self.jump_label)
        
        self.jump_spinbox = QSpinBox()
        self.jump_spinbox.setMinimum(1)
        self.jump_spinbox.setMaximum(1)
        self.jump_spinbox.valueChanged.connect(self.jump_to_page)
        layout.addWidget(self.jump_spinbox)
        
        # 分隔符
        layout.addStretch()
        
        # 每页显示数量
        self.page_size_label = QLabel("每页显示:")
        layout.addWidget(self.page_size_label)
        
        self.page_size_combo = QComboBox()
        self.page_size_combo.addItems(["10", "20", "50", "100"])
        self.page_size_combo.setCurrentText(str(self.page_size))
        self.page_size_combo.currentTextChanged.connect(self.on_page_size_changed)
        layout.addWidget(self.page_size_combo)
        
        # 总数显示
        self.total_label = QLabel("共 0 条记录")
        layout.addWidget(self.total_label)
        
        # 更新按钮状态
        self.update_buttons()
    
    def set_total_items(self, total_items):
        self.total_items = total_items
        self.calculate_total_pages()
        self.update_display()
    
    def set_page_size(self, page_size):
        self.page_size = page_size
        self.calculate_total_pages()
        self.update_display()
    
    def calculate_total_pages(self):
        if self.page_size == 0:
            self.total_pages = 0
        else:
            self.total_pages = (self.total_items + self.page_size - 1) // self.page_size
        
        if self.current_page > self.total_pages:
            self.current_page = self.total_pages or 1
        
        self.jump_spinbox.setMaximum(self.total_pages or 1)
    
    def update_display(self):
        self.page_label.setText(f"第 {self.current_page} 页 / 共 {self.total_pages} 页")
        self.total_label.setText(f"共 {self.total_items} 条记录")
        self.jump_spinbox.setValue(self.current_page)
        self.update_buttons()
    
    def update_buttons(self):
        # 禁用首页和上一页按钮当在第一页时
        is_first_page = self.current_page == 1
        self.first_btn.setEnabled(not is_first_page)
        self.prev_btn.setEnabled(not is_first_page)
        
        # 禁用下一页和末页按钮当在最后一页时
        is_last_page = self.current_page == self.total_pages or self.total_pages == 0
        self.next_btn.setEnabled(not is_last_page)
        self.last_btn.setEnabled(not is_last_page)
    
    def go_to_first_page(self):
        if self.current_page != 1:
            self.current_page = 1
            self.update_display()
            self.page_changed.emit(self.current_page)
    
    def go_to_prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.update_display()
            self.page_changed.emit(self.current_page)
    
    def go_to_next_page(self):
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.update_display()
            self.page_changed.emit(self.current_page)
    
    def go_to_last_page(self):
        if self.current_page != self.total_pages:
            self.current_page = self.total_pages
            self.update_display()
            self.page_changed.emit(self.current_page)
    
    def jump_to_page(self, page):
        if 1 <= page <= self.total_pages and page != self.current_page:
            self.current_page = page
            self.update_display()
            self.page_changed.emit(self.current_page)
    
    def on_page_size_changed(self, text):
        new_page_size = int(text)
        if new_page_size != self.page_size:
            self.set_page_size(new_page_size)
            self.page_size_changed.emit(new_page_size)