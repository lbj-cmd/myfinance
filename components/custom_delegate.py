from PySide6.QtWidgets import QStyledItemDelegate, QStyle
from PySide6.QtCore import Qt, QModelIndex
from PySide6.QtGui import QPalette, QColor

class AmountDelegate(QStyledItemDelegate):
    """自定义委托，用于显示金额：收入绿色，支出红色，格式化货币"""
    
    def paint(self, painter, option, index):
        # 获取数据
        amount = index.data(Qt.DisplayRole)
        category_type = index.siblingAtColumn(2).data(Qt.DisplayRole)  # 假设第3列是分类类型
        
        # 复制选项以避免修改原始选项
        opt = option
        opt.displayAlignment = Qt.AlignRight | Qt.AlignVCenter
        
        # 根据收支类型设置颜色
        if category_type == "收入":
            opt.palette.setColor(QPalette.Text, QColor("#4caf50"))  # 绿色
        elif category_type == "支出":
            opt.palette.setColor(QPalette.Text, QColor("#f44336"))  # 红色
        
        # 格式化金额为货币格式
        text = f"¥{amount:,.2f}"
        
        # 绘制文本
        self.initStyleOption(opt, index)
        opt.text = text
        
        # 绘制背景
        if opt.state & QStyle.State_Selected:
            painter.fillRect(opt.rect, opt.palette.highlight())
        
        # 绘制文本
        painter.save()
        painter.setPen(opt.palette.color(QPalette.Text))
        painter.drawText(opt.rect, Qt.AlignRight | Qt.AlignVCenter, text)
        painter.restore()
    
    def displayText(self, value, locale):
        # 这里主要用于排序，实际显示在paint中处理
        return str(value)

class DateDelegate(QStyledItemDelegate):
    """自定义委托，用于显示日期格式"""
    
    def displayText(self, value, locale):
        return value  # 假设日期已经是格式化好的字符串

class CategoryDelegate(QStyledItemDelegate):
    """自定义委托，用于显示分类"""
    
    def displayText(self, value, locale):
        return value