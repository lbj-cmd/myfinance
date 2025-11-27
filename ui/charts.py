from PySide6.QtWidgets import QWidget, QVBoxLayout
from PySide6.QtCore import Qt
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
from datetime import datetime

class ChartWidget(QWidget):
    """Base class for chart widgets"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        # Set Chinese font for matplotlib
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']  # Use Chinese font
        plt.rcParams['axes.unicode_minus'] = False  # Fix negative sign display
        
        # Create matplotlib figure and canvas
        self.figure = Figure(figsize=(6, 4), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.layout.addWidget(self.canvas)
        
        # Initialize plot
        self.ax = self.figure.add_subplot(111)
        
    def clear(self):
        """Clear the chart"""
        self.ax.clear()
        self.canvas.draw()

class MonthlyIncomeExpenseChart(ChartWidget):
    """Monthly income and expense bar chart"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("月度收支")
        
    def plot_data(self, monthly_data):
        """Plot monthly income and expense data
        
        Args:
            monthly_data: List of dictionaries with 'month', 'income', 'expense' keys
        """
        self.clear()
        
        # Sort data by month
        monthly_data.sort(key=lambda x: x['month'])
        
        # Extract data
        months = [f"{data['month']}月" for data in monthly_data]
        incomes = [data['income'] for data in monthly_data]
        expenses = [data['expense'] for data in monthly_data]
        
        # Set bar width
        bar_width = 0.35
        
        # Set positions for bars
        x = range(len(months))
        x_incomes = [i - bar_width/2 for i in x]
        x_expenses = [i + bar_width/2 for i in x]
        
        # Plot bars
        self.ax.bar(x_incomes, incomes, width=bar_width, label='收入', color='#2ecc71')
        self.ax.bar(x_expenses, expenses, width=bar_width, label='支出', color='#e74c3c')
        
        # Add labels and title
        self.ax.set_xlabel('月份')
        self.ax.set_ylabel('金额 (¥)')
        self.ax.set_title('月度收支情况')
        self.ax.set_xticks(x)
        self.ax.set_xticklabels(months)
        
        # Add legend
        self.ax.legend()
        
        # Add grid
        self.ax.grid(True, alpha=0.3)
        
        # Adjust layout
        self.figure.tight_layout()
        
        # Redraw canvas
        self.canvas.draw()

class CategoryPieChart(ChartWidget):
    """Category expense pie chart"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("分类支出")
        
    def plot_data(self, category_data):
        """Plot category expense data
        
        Args:
            category_data: List of dictionaries with 'category', 'total_amount' keys
        """
        self.clear()
        
        # Extract data
        categories = [data['category'] for data in category_data]
        amounts = [data['total_amount'] for data in category_data]
        
        # Plot pie chart
        wedges, texts, autotexts = self.ax.pie(
            amounts,
            labels=categories,
            autopct='%1.1f%%',
            startangle=90,
            colors=['#e74c3c', '#3498db', '#9b59b6', '#f39c12', '#1abc9c', '#2ecc71', '#34495e', '#95a5a6']
        )
        
        # Add title
        self.ax.set_title('支出分类占比')
        
        # Equal aspect ratio ensures a circular pie
        self.ax.axis('equal')
        
        # Adjust layout
        self.figure.tight_layout()
        
        # Redraw canvas
        self.canvas.draw()
