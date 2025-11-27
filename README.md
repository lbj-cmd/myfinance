# 我的财务软件

一个专业级的财务软件UI框架，使用Python + PySide6开发。

## 功能特性

### 架构设计
- 侧边栏导航 (Sidebar) + 多页面堆叠 (QStackedWidget) 结构
- 包含概览、账本、报表、设置四个页面

### 高级表格 (Ledger)
- MockDataGenerator 生成 100 条测试数据
- QStyledItemDelegate 自定义渲染单元格
- 支出金额显示红色，收入显示绿色
- 金额格式化为货币样式
- 底部添加分页控制栏 UI

### 主题引擎
- 设置页添加“深色模式”开关
- 支持实时切换全应用 QSS 样式

## 项目结构

```
.
├── main.py              # 主入口文件
├── main_window.py       # 主窗口
├── ui/                  # UI页面文件夹
│   ├── overview_page.py # 概览页面
│   ├── ledger_page.py   # 账本页面
│   ├── reports_page.py  # 报表页面
│   └── settings_page.py # 设置页面
├── utils/               # 工具类文件夹
│   └── mock_data_generator.py # 模拟数据生成器
├── components/          # 自定义组件文件夹
│   ├── custom_delegate.py    # 自定义表格委托
│   └── pagination_widget.py  # 分页控制组件
└── styles/              # 样式文件文件夹
    ├── light_theme.qss  # 浅色主题
    └── dark_theme.qss   # 深色主题
```

## 安装依赖

```bash
pip install pyside6
```

## 运行项目

```bash
python main.py
```

## 使用说明

1. **概览页面**：显示财务统计概览，包括总收入、总支出、结余和本月预算
2. **账本页面**：显示详细的交易记录，支持分页浏览，收入显示绿色，支出显示红色
3. **报表页面**：提供财务报表查询功能，支持不同时间范围和报表类型
4. **设置页面**：提供外观设置，支持切换深色/浅色主题

## 技术栈

- Python 3.8+
- PySide6
- QSS (Qt Style Sheets)
