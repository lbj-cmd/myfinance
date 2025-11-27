from PySide6.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QFormLayout, QCheckBox, QLineEdit, QPushButton, QLabel, QHBoxLayout
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt

class SettingsPage(QWidget):
    def __init__(self, theme_manager):
        super().__init__()
        self.setObjectName("page_container")
        self.theme_manager = theme_manager
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 标题
        title_label = QLabel("设置")
        title_label.setFont(QFont("Arial", 20, QFont.Bold))
        layout.addWidget(title_label)
        
        # 外观设置
        appearance_group = QGroupBox("外观设置")
        appearance_layout = QFormLayout(appearance_group)
        
        # 深色模式开关
        self.dark_mode_checkbox = QCheckBox()
        self.dark_mode_checkbox.setChecked(self.theme_manager.dark_mode)
        self.dark_mode_checkbox.stateChanged.connect(self.on_dark_mode_changed)
        appearance_layout.addRow("深色模式", self.dark_mode_checkbox)
        
        layout.addWidget(appearance_group)
        
        # 账户设置
        account_group = QGroupBox("账户设置")
        account_layout = QFormLayout(account_group)
        
        # 用户名
        self.username_edit = QLineEdit()
        self.username_edit.setText("demo_user")
        account_layout.addRow("用户名", self.username_edit)
        
        # 邮箱
        self.email_edit = QLineEdit()
        self.email_edit.setText("user@example.com")
        account_layout.addRow("邮箱", self.email_edit)
        
        layout.addWidget(account_group)
        
        # 数据设置
        data_group = QGroupBox("数据设置")
        data_layout = QVBoxLayout(data_group)
        
        # 备份按钮
        backup_button = QPushButton("备份数据")
        backup_button.clicked.connect(self.on_backup_data)
        data_layout.addWidget(backup_button)
        
        # 恢复按钮
        restore_button = QPushButton("恢复数据")
        restore_button.clicked.connect(self.on_restore_data)
        data_layout.addWidget(restore_button)
        
        # 导出按钮
        export_button = QPushButton("导出数据")
        export_button.clicked.connect(self.on_export_data)
        data_layout.addWidget(export_button)
        
        layout.addWidget(data_group)
        
        # 关于
        about_group = QGroupBox("关于")
        about_layout = QVBoxLayout(about_group)
        
        version_label = QLabel("MyFinance 版本 1.0.0")
        version_label.setAlignment(Qt.AlignCenter)
        about_layout.addWidget(version_label)
        
        copyright_label = QLabel("© 2024 MyFinance. 保留所有权利。")
        copyright_label.setAlignment(Qt.AlignCenter)
        copyright_label.setStyleSheet("color: #666666;")
        about_layout.addWidget(copyright_label)
        
        layout.addWidget(about_group)
        
        # 填充空间
        layout.addStretch()
        
        # 保存按钮
        save_layout = QHBoxLayout()
        save_layout.addStretch()
        
        self.save_button = QPushButton("保存设置")
        self.save_button.setFont(QFont("Arial", 12))
        self.save_button.setStyleSheet("background-color: #2196f3; color: white; padding: 10px 20px;")
        self.save_button.clicked.connect(self.on_save_settings)
        save_layout.addWidget(self.save_button)
        
        layout.addLayout(save_layout)
    
    def on_dark_mode_changed(self, state):
        self.theme_manager.dark_mode = (state == Qt.Checked)
    
    def on_backup_data(self):
        # 备份数据逻辑
        print("备份数据")
    
    def on_restore_data(self):
        # 恢复数据逻辑
        print("恢复数据")
    
    def on_export_data(self):
        # 导出数据逻辑
        print("导出数据")
    
    def on_save_settings(self):
        # 保存设置逻辑
        username = self.username_edit.text()
        email = self.email_edit.text()
        print(f"保存设置: 用户名={username}, 邮箱={email}")