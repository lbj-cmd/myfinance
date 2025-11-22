from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                               QProgressBar, QFileDialog, QFrame, QDateEdit)
from PySide6.QtCore import Qt, QThread, Signal, QDate
from PySide6.QtGui import QFont, QColor
from core.data_service import DataService
import os

class ExportCSVThread(QThread):
    """Thread for exporting CSV data asynchronously"""
    progress_updated = Signal(int)
    export_finished = Signal(bool, str)
    
    def __init__(self, file_path, filters):
        super().__init__()
        self.file_path = file_path
        self.filters = filters
        self.is_cancelled = False
    
    def run(self):
        """Run the export process"""
        try:
            # Simulate progress updates
            self.progress_updated.emit(10)
            
            # Create data service instance
            data_service = DataService()
            
            # Export data
            success = data_service.export_to_csv(self.file_path, **self.filters)
            
            if self.is_cancelled:
                self.export_finished.emit(False, "导出已取消")
                return
            
            self.progress_updated.emit(100)
            
            if success:
                self.export_finished.emit(True, f"导出成功！文件已保存到: {self.file_path}")
            else:
                self.export_finished.emit(False, "没有数据可以导出")
                
        except Exception as e:
            self.export_finished.emit(False, f"导出失败: {str(e)}")
    
    def cancel(self):
        """Cancel the export process"""
        self.is_cancelled = True

class ExportCSVDialog(QDialog):
    """Dialog for exporting CSV with filters and progress"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("导出CSV")
        self.setFixedSize(400, 300)
        self.setModal(True)
        
        # Initialize variables
        self.export_thread = None
        
        # Initialize UI
        self.init_ui()
        
    def init_ui(self):
        """Initialize export CSV dialog UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title_label = QLabel("导出交易记录")
        title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Filter section
        filter_frame = QFrame()
        filter_layout = QVBoxLayout(filter_frame)
        filter_layout.setSpacing(15)
        
        # Date range filter
        date_layout = QHBoxLayout()
        date_layout.setSpacing(10)
        
        start_date_label = QLabel("开始日期:")
        start_date_label.setFont(QFont("Microsoft YaHei", 9))
        date_layout.addWidget(start_date_label)
        
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setCalendarPopup(True)
        self.start_date_edit.setFont(QFont("Microsoft YaHei", 9))
        # Set default to 30 days ago
        self.start_date_edit.setDate(QDate.currentDate().addDays(-30))
        date_layout.addWidget(self.start_date_edit)
        
        end_date_label = QLabel("结束日期:")
        end_date_label.setFont(QFont("Microsoft YaHei", 9))
        date_layout.addWidget(end_date_label)
        
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setCalendarPopup(True)
        self.end_date_edit.setFont(QFont("Microsoft YaHei", 9))
        self.end_date_edit.setDate(QDate.currentDate())
        date_layout.addWidget(self.end_date_edit)
        
        filter_layout.addLayout(date_layout)
        
        # Transaction type filter
        type_layout = QHBoxLayout()
        type_layout.setSpacing(10)
        
        type_label = QLabel("交易类型:")
        type_label.setFont(QFont("Microsoft YaHei", 9))
        type_layout.addWidget(type_label)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["全部", "收入", "支出"])
        self.type_combo.setFont(QFont("Microsoft YaHei", 9))
        type_layout.addWidget(self.type_combo)
        
        filter_layout.addLayout(type_layout)
        
        layout.addWidget(filter_frame)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setFont(QFont("Microsoft YaHei", 9))
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setVisible(False)
        layout.addWidget(self.status_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        # Cancel button
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFont(QFont("Microsoft YaHei", 9))
        self.cancel_button.clicked.connect(self.on_cancel)
        self.cancel_button.setVisible(False)
        button_layout.addWidget(self.cancel_button)
        
        button_layout.addStretch()
        
        # Export button
        self.export_button = QPushButton("导出")
        self.export_button.setFont(QFont("Microsoft YaHei", 9))
        self.export_button.clicked.connect(self.on_export)
        button_layout.addWidget(self.export_button)
        
        layout.addLayout(button_layout)
    
    def on_export(self):
        """Handle export button click"""
        # Get file path
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存CSV文件",
            os.path.expanduser("~") + f"/交易记录_{QDate.currentDate().toString('yyyyMMdd')}.csv",
            "CSV文件 (*.csv)"
        )
        
        if not file_path:
            return
        
        # Prepare filters
        start_date = self.start_date_edit.date().toPython()
        end_date = self.end_date_edit.date().toPython()
        
        type_filter = None
        if self.type_combo.currentText() == "收入":
            type_filter = "income"
        elif self.type_combo.currentText() == "支出":
            type_filter = "expense"
        
        filters = {
            'start_date': start_date,
            'end_date': end_date,
            'type': type_filter
        }
        
        # Create and start export thread
        self.export_thread = ExportCSVThread(file_path, filters)
        self.export_thread.progress_updated.connect(self.on_progress_updated)
        self.export_thread.export_finished.connect(self.on_export_finished)
        self.export_thread.start()
        
        # Update UI
        self.export_button.setVisible(False)
        self.cancel_button.setVisible(True)
        self.progress_bar.setVisible(True)
        self.status_label.setVisible(True)
        self.status_label.setText("正在导出...")
        self.progress_bar.setValue(0)
    
    def on_cancel(self):
        """Handle cancel button click"""
        if self.export_thread:
            self.export_thread.cancel()
            self.status_label.setText("正在取消导出...")
            self.cancel_button.setEnabled(False)
    
    def on_progress_updated(self, progress):
        """Handle progress updates"""
        self.progress_bar.setValue(progress)
    
    def on_export_finished(self, success, message):
        """Handle export finished"""
        self.progress_bar.setValue(100)
        self.status_label.setText(message)
        
        # Update UI
        self.cancel_button.setVisible(False)
        
        # Show export button again after a short delay
        self.export_button.setEnabled(False)
        self.export_button.setText("关闭")
        self.export_button.setVisible(True)
        self.export_button.clicked.disconnect()
        self.export_button.clicked.connect(self.close)
        
        # Re-enable export button if we want to allow multiple exports
        # self.export_button.setEnabled(True)
        # self.export_button.setText("导出")
        # self.export_button.clicked.connect(self.on_export)
        
        # Clean up thread
        self.export_thread = None