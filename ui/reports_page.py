from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, 
                               QFrame, QComboBox, QHBoxLayout, 
                               QPushButton)
from PySide6.QtCore import Qt

class ReportsPage(QWidget):
    """报表页面"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # 页面标题
        title_label = QLabel('财务报表')
        title_label.setObjectName('page_title')
        layout.addWidget(title_label)
        
        # 报表选择栏
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(15)
        
        # 时间范围选择
        time_label = QLabel('时间范围:')
        self.time_combo = QComboBox()
        self.time_combo.addItems(['本月', '上月', '本季度', '本年', '自定义'])
        self.time_combo.setFixedWidth(150)
        
        # 报表类型选择
        type_label = QLabel('报表类型:')
        self.type_combo = QComboBox()
        self.type_combo.addItems(['收支概览', '分类统计', '趋势分析', '预算对比'])
        self.type_combo.setFixedWidth(150)
        
        # 查询按钮
        self.query_btn = QPushButton('查询')
        
        filter_layout.addWidget(time_label)
        filter_layout.addWidget(self.time_combo)
        filter_layout.addWidget(type_label)
        filter_layout.addWidget(self.type_combo)
        filter_layout.addWidget(self.query_btn)
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # 报表展示区域
        report_frame = QFrame()
        report_frame.setFrameStyle(QFrame.StyledPanel | QFrame.Sunken)
        report_layout = QVBoxLayout(report_frame)
        
        # 报表标题
        report_title = QLabel('收支概览报表')
        report_title.setStyleSheet("""
            QLabel {
                font-size: 18px;
                font-weight: bold;
                margin: 10px 0;
            }
        """)
        report_layout.addWidget(report_title)
        
        # 图表占位符
        chart_placeholder = QLabel('图表展示区域')
        chart_placeholder.setAlignment(Qt.AlignCenter)
        chart_placeholder.setMinimumHeight(300)
        chart_placeholder.setStyleSheet("""
            QLabel {
                border: 1px dashed #cccccc;
                border-radius: 4px;
                background-color: rgba(255, 255, 255, 0.5);
            }
        """)
        report_layout.addWidget(chart_placeholder)
        
        # 数据表格占位符
        table_placeholder = QLabel('数据表格展示区域')
        table_placeholder.setAlignment(Qt.AlignCenter)
        table_placeholder.setMinimumHeight(200)
        table_placeholder.setStyleSheet("""
            QLabel {
                border: 1px dashed #cccccc;
                border-radius: 4px;
                background-color: rgba(255, 255, 255, 0.5);
                margin-top: 20px;
            }
        """)
        report_layout.addWidget(table_placeholder)
        
        layout.addWidget(report_frame)
