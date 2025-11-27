from PySide6.QtWidgets import QStyledItemDelegate, QStyle
from PySide6.QtGui import QColor, QTextOption
from PySide6.QtCore import Qt, QRect

class CurrencyDelegate(QStyledItemDelegate):
    """自定义表格委托，用于显示货币格式和颜色区分收入/支出"""
    
    def paint(self, painter, option, index):
        """重写paint方法，自定义单元格渲染"""
        # 获取数据
        amount = index.data(Qt.DisplayRole)
        type_ = index.siblingAtColumn(2).data(Qt.DisplayRole)  # 假设类型在第3列（索引2）
        
        # 保存原始样式
        original_palette = option.palette
        
        # 设置文字颜色
        if type_ == '支出':
            option.palette.setColor(option.palette.text, QColor('#ff4757'))  # 红色
        elif type_ == '收入':
            option.palette.setColor(option.palette.text, QColor('#2ed573'))  # 绿色
        
        # 格式化金额为货币样式
        if isinstance(amount, (int, float)):
            text = f'¥{amount:,.2f}'
        else:
            text = str(amount)
        
        # 设置文字对齐
        option.displayAlignment = Qt.AlignRight | Qt.AlignVCenter
        
        # 绘制背景
        if option.state & QStyle.State_Selected:
            painter.fillRect(option.rect, option.palette.highlight())
        
        # 绘制文字
        painter.save()
        if option.state & QStyle.State_Selected:
            painter.setPen(option.palette.highlightedText().color())
        else:
            painter.setPen(option.palette.text().color())
        
        # 计算文字位置
        text_rect = option.rect.adjusted(5, 0, -5, 0)
        text_option = QTextOption()
        text_option.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        painter.drawText(text_rect, text, text_option)
        painter.restore()
    
    def sizeHint(self, option, index):
        """重写sizeHint方法，设置单元格大小"""
        size = super().sizeHint(option, index)
        size.setHeight(40)  # 设置行高
        return size
