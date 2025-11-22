from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
from utils.theme_manager import ThemeManager
import numpy as np
import matplotlib.font_manager as fm

# 设置全局字体为支持中文的字体
plt.rcParams['axes.unicode_minus'] = False

class ChartWidget(QWidget):
    """Base chart widget for matplotlib integration"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        # Create matplotlib figure and canvas with dynamic size
        self.figure = Figure(dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas)
        
        # Connect resize event to adjust chart size
        self.resizeEvent = self.on_resize
        
        # Set font properties for Chinese display
        self.font_prop = None
        self.set_font_properties()
    
    def set_font_properties(self):
        """Set font properties for Chinese display"""
        # 优先使用系统中的微软雅黑或黑体，如果不存在则使用默认字体
        font_path = None
        # 直接指定常见中文字体路径（针对Windows系统）
        common_font_paths = [
            'C:/Windows/Fonts/msyh.ttc',  # 微软雅黑
            'C:/Windows/Fonts/simhei.ttf',  # 黑体
            'C:/Windows/Fonts/simsun.ttc',  # 宋体
        ]
        
        # 检查常见字体路径是否存在
        for path in common_font_paths:
            import os
            if os.path.exists(path):
                font_path = path
                break
        
        # 如果没有找到常见字体，再搜索系统字体
        if not font_path:
            for font in fm.findSystemFonts():
                if 'msyh.ttc' in font.lower() or 'simhei.ttf' in font.lower() or 'simsun.ttc' in font.lower():
                    font_path = font
                    break
        
        if font_path:
            # 添加字体到matplotlib字体管理器
            fm.fontManager.addfont(font_path)
            self.font_prop = fm.FontProperties(fname=font_path)
            print(f"成功加载中文字体: {font_path}")
        else:
            self.font_prop = fm.FontProperties(family='sans-serif')
            print("未找到中文字体，使用默认字体")
        
        # Connect theme change signal - should use existing instance instead of creating new one
        # ThemeManager().theme_changed.connect(self.update_theme)
        
        # Initialize theme - wait until data is set before drawing
        # self.update_theme()
    
    def on_resize(self, event):
        """Handle widget resize event to adjust chart size"""
        # Get widget size
        width = self.width()
        height = self.height()
        
        # Set figure size (convert pixels to inches)
        dpi = self.figure.get_dpi()
        self.figure.set_size_inches(width / dpi, height / dpi)
        
        # Redraw chart
        self.draw_chart()
    
    def update_theme(self):
        """Update chart theme based on current theme"""
        theme = ThemeManager.get_current_theme()
        
        if theme == "dark":
            plt.style.use('dark_background')
            self.figure.patch.set_facecolor('#2c3e50')
        else:
            plt.style.use('default')
            self.figure.patch.set_facecolor('white')
        
        # Redraw the chart
        self.draw_chart()
    
    def draw_chart(self):
        """Abstract method to draw the chart"""
        pass

class MonthlyIncomeExpenseChart(ChartWidget):
    """Monthly income and expense bar chart"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.monthly_data = []
        self.set_data([])
    
    def set_data(self, monthly_data):
        """Set monthly income and expense data"""
        # Check if monthly_data is a dictionary with 'monthly_data' key (as returned by get_monthly_trend)
        if isinstance(monthly_data, dict) and 'monthly_data' in monthly_data:
            self.monthly_data = monthly_data['monthly_data']
        else:
            self.monthly_data = monthly_data
        self.draw_chart()
    
    def draw_chart(self):
        """Draw the monthly income and expense bar chart"""
        self.figure.clear()
        
        if not self.monthly_data:
            # Show empty state
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, '暂无月度数据', ha='center', va='center', fontsize=12, fontproperties=self.font_prop)
            ax.axis('off')
            self.figure.tight_layout()
            self.canvas.draw()
            return
        
        # Extract data
        months = [data['month'] for data in self.monthly_data]
        income = [data['income'] for data in self.monthly_data]
        expense = [data['expense'] for data in self.monthly_data]
        
        # Create bar chart
        ax = self.figure.add_subplot(111)
        
        # Set x positions
        x = np.arange(len(months))
        width = 0.35
        
        # Plot bars
        ax.bar(x - width/2, income, width, label='收入', color='#2ecc71')
        ax.bar(x + width/2, expense, width, label='支出', color='#e74c3c')
        
        # Set labels and title with font properties
        ax.set_xlabel('月份', fontproperties=self.font_prop)
        ax.set_ylabel('金额 (¥)', fontproperties=self.font_prop)
        ax.set_title('月度收支情况', pad=20, fontproperties=self.font_prop, fontsize=14)
        ax.set_xticks(x)
        ax.set_xticklabels([f'{month}月' for month in months], fontproperties=self.font_prop)
        
        # Set legend font
        legend = ax.legend(prop=self.font_prop)
        
        # Rotate x labels
        plt.xticks(rotation=45, ha='right')
        
        # Add grid
        ax.grid(True, alpha=0.3)
        
        # Adjust layout with more padding
        self.figure.subplots_adjust(left=0.15, right=0.95, top=0.85, bottom=0.25)
        
        # Redraw canvas
        self.canvas.draw()

class CategoryPieChart(ChartWidget):
    """Category percentage pie chart"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.category_data = []
        self.type_filter = None  # 'income' or 'expense'
    
    def set_data(self, category_data, type_filter=None):
        """Set category data and type filter"""
        self.category_data = category_data
        self.type_filter = type_filter
        self.draw_chart()
    
    def draw_chart(self):
        """Draw the category percentage pie chart"""
        self.figure.clear()
        
        if not self.category_data:
            # Show empty state
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, '暂无分类数据', ha='center', va='center', fontsize=12, fontproperties=self.font_prop)
            ax.axis('off')
            self.figure.tight_layout()
            self.canvas.draw()
            return
        
        # Filter data by type if specified
        filtered_data = self.category_data
        if self.type_filter:
            filtered_data = [data for data in self.category_data if data['type'] == self.type_filter]
        
        if not filtered_data:
            # Show empty state for filtered data
            ax = self.figure.add_subplot(111)
            ax.text(0.5, 0.5, f'暂无{"收入" if self.type_filter == "income" else "支出"}分类数据', 
                    ha='center', va='center', fontsize=12, fontproperties=self.font_prop)
            ax.axis('off')
            self.figure.tight_layout()
            self.canvas.draw()
            return
        
        # Extract data
        categories = [data['category'] for data in filtered_data]
        amounts = [data['amount'] for data in filtered_data]
        
        # Create pie chart
        ax = self.figure.add_subplot(111)
        
        # Set title with padding and font properties
        if self.type_filter == 'income':
            ax.set_title('收入分类占比', pad=20, fontproperties=self.font_prop, fontsize=14)
        elif self.type_filter == 'expense':
            ax.set_title('支出分类占比', pad=20, fontproperties=self.font_prop, fontsize=14)
        else:
            ax.set_title('分类占比', pad=20, fontproperties=self.font_prop, fontsize=14)
        
        # Plot pie chart
        wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%',
                                          startangle=90, shadow=False)
        
        # Customize text with font properties
        for text in texts:
            text.set_fontsize(9)
            text.set_fontproperties(self.font_prop)
        for autotext in autotexts:
            autotext.set_fontsize(8)
            autotext.set_color('white')
            autotext.set_fontproperties(self.font_prop)
        
        # Add legend with font properties
        ax.legend(wedges, categories, title="分类", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1),
                  prop=self.font_prop, title_fontproperties=self.font_prop)
        
        # Equal aspect ratio ensures that pie is drawn as a circle.
        ax.axis('equal')
        
        # Adjust layout with more padding
        self.figure.subplots_adjust(left=0.05, right=0.75, top=0.85, bottom=0.15)
        
        # Redraw canvas
        self.canvas.draw()