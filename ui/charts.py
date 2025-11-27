import matplotlib
matplotlib.use('QtAgg')
from PySide6.QtWidgets import QWidget, QVBoxLayout, QSizePolicy
from PySide6.QtCore import Qt
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from utils.theme_manager import ThemeManager
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 设置matplotlib支持中文显示
# 尝试加载Microsoft YaHei字体
font_path = 'C:/Windows/Fonts/msyh.ttc'
if fm.fontManager.findfont('Microsoft YaHei') is None:
    try:
        fm.fontManager.addfont(font_path)
        plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
    except:
        # 如果Microsoft YaHei不可用，使用其他中文字体
        plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
else:
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False

class ChartWidget(QWidget):
    """封装Matplotlib图表的自定义Qt组件"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(600, 400)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # 确保在创建图表前应用字体设置
        self.apply_font_settings()
        
        # 创建Matplotlib Figure和Canvas
        self.figure = Figure(figsize=(10, 7), dpi=120)
        self.canvas = FigureCanvas(self.figure)
        
        # 设置布局
        layout = QVBoxLayout(self)
        layout.addWidget(self.canvas)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 应用主题
        self.update_theme()
    
    def apply_font_settings(self):
        """应用中文字体设置"""
        import matplotlib.font_manager as fm
        import matplotlib.pyplot as plt
        import os
        
        # 尝试加载系统中的中文字体
        font_candidates = ['Microsoft YaHei', 'SimHei', 'FangSong', 'KaiTi', 'STSong', 'Arial Unicode MS']
        
        # 检查字体是否可用
        available_fonts = [f.name for f in fm.fontManager.ttflist]
        selected_font = None
        
        for font in font_candidates:
            if font in available_fonts:
                selected_font = font
                break
        
        # 如果没有找到中文字体，尝试加载系统字体文件
        if not selected_font:
            # Windows系统字体路径
            windows_fonts = [
                'C:/Windows/Fonts/msyh.ttc',  # Microsoft YaHei
                'C:/Windows/Fonts/simhei.ttf',  # SimHei
                'C:/Windows/Fonts/simsun.ttc',  # SimSun
            ]
            
            for font_path in windows_fonts:
                if os.path.exists(font_path):
                    try:
                        fm.fontManager.addfont(font_path)
                        font_name = fm.FontProperties(fname=font_path).get_name()
                        selected_font = font_name
                        break
                    except:
                        continue
        
        # 设置字体
        if selected_font:
            plt.rcParams['font.sans-serif'] = [selected_font]
            print(f"Using font: {selected_font}")
        else:
            # 如果仍然没有找到中文字体，使用默认字体
            plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
            print("Warning: No Chinese font found, using default font.")
        
        plt.rcParams['axes.unicode_minus'] = False
        
    def update_theme(self):
        """根据当前主题更新图表样式"""
        theme = ThemeManager.get_current_theme()
        if theme == "dark":
            plt.style.use('dark_background')
            self.figure.patch.set_facecolor('#2c3e50')
        else:
            plt.style.use('default')
            self.figure.patch.set_facecolor('white')
        
    def clear(self):
        """清除图表内容"""
        self.figure.clear()
        
    def draw_monthly_income_expense_chart(self, monthly_data):
        """绘制月度收支柱状图"""
        self.clear()
        
        ax = self.figure.add_subplot(111)
        
        # 准备数据
        months = [f"{data['month']}月" for data in monthly_data]
        income = [data['income'] for data in monthly_data]
        expense = [data['expense'] for data in monthly_data]
        
        # 设置柱状图宽度
        bar_width = 0.35
        x = range(len(months))
        
        # 绘制柱状图
        ax.bar([i - bar_width/2 for i in x], income, width=bar_width, label='收入', color='#2ecc71')
        ax.bar([i + bar_width/2 for i in x], expense, width=bar_width, label='支出', color='#e74c3c')
        
        # 设置标题和标签，直接指定字体
        title_font = {'family': 'SimHei', 'size': 14}
        label_font = {'family': 'SimHei', 'size': 12}
        tick_font = {'family': 'SimHei', 'size': 10}
        
        ax.set_title('月度收支对比', fontsize=14, pad=20, fontdict=title_font)
        ax.set_xlabel('月份', fontsize=12, fontdict=label_font)
        ax.set_ylabel('金额 (¥)', fontsize=12, fontdict=label_font)
        ax.set_xticks(x)
        ax.set_xticklabels(months, fontdict=tick_font)
        ax.legend(prop=tick_font)
        
        # 添加数值标签
        for i, v in enumerate(income):
            ax.text(i - bar_width/2, v + 10, f'¥{v:.2f}', ha='center', fontsize=9, fontdict=tick_font)
        for i, v in enumerate(expense):
            ax.text(i + bar_width/2, v + 10, f'¥{v:.2f}', ha='center', fontsize=9, fontdict=tick_font)
        
        # 调整布局
        self.figure.tight_layout()
        self.canvas.draw()
        
    def draw_category_pie_chart(self, category_data, title="分类占比"):
        """绘制分类占比饼图"""
        self.clear()
        
        ax = self.figure.add_subplot(111)
        
        # 明确设置字体
        title_font = {'family': 'SimHei', 'size': 14}
        label_font = {'family': 'SimHei', 'size': 10}
        
        # 准备数据
        categories = [data['category'] for data in category_data]
        amounts = [data['total_amount'] for data in category_data]
        
        # 绘制饼图
        wedges, texts, autotexts = ax.pie(
            amounts,
            labels=categories,
            autopct='%1.1f%%',
            startangle=90,
            textprops=label_font
        )
        
        # 设置标题
        ax.set_title(title, fontsize=14, pad=20, fontdict=title_font)
        
        # 调整布局
        self.figure.tight_layout()
        self.canvas.draw()
