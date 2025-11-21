from PySide6.QtWidgets import QStyledItemDelegate, QStyleOptionViewItem, QWidget, QStyle
from PySide6.QtCore import Qt, QModelIndex
from PySide6.QtGui import QPalette, QColor, QTextOption

class CurrencyDelegate(QStyledItemDelegate):
    """Custom delegate for formatting currency values in QTableView"""
    
    def paint(self, painter, option, index):
        """Paint the currency value with proper formatting and color"""
        # Get the value from the model
        value = index.data(Qt.DisplayRole)
        
        if value is None:
            return
            
        # Format the currency value
        try:
            amount = float(value)
            formatted_text = f"¥{abs(amount):,.2f}"
        except (ValueError, TypeError):
            formatted_text = str(value)
            
        # Create a copy of the option to modify
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        
        # Set text alignment to right
        opt.displayAlignment = Qt.AlignRight | Qt.AlignVCenter
        
        # Set text color based on amount (positive/negative)
        palette = opt.palette
        if amount < 0:
            # Expense - red color
            palette.setColor(QPalette.Text, QColor(231, 76, 60))
        else:
            # Income - green color
            palette.setColor(QPalette.Text, QColor(46, 204, 113))
            
        opt.palette = palette
        
        # Draw the item
        opt.widget.style().drawControl(QStyle.CE_ItemViewItem, opt, painter, opt.widget)
        
    def displayText(self, value, locale):
        """Return the formatted display text"""
        if value is None:
            return ""
            
        try:
            amount = float(value)
            return f"¥{abs(amount):,.2f}"
        except (ValueError, TypeError):
            return str(value)