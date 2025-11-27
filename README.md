# MyFinance - 专业财务软件

一个基于 Python + PySide6 开发的专业级财务软件 UI 框架。

## 技术栈

- **Python 3.8+** - 编程语言
- **PySide6** - Qt 框架的 Python 绑定，用于构建桌面应用

## 项目结构

```
myfinance/
├── main.py                 # 主应用入口
├── ui/                     # UI 页面目录
│   ├── dashboard.py        # 概览页面
│   ├── ledger.py           # 账本页面
│   ├── reports.py          # 报表页面
│   └── settings.py         # 设置页面
├── components/             # 自定义组件目录
│   ├── custom_delegate.py  # 自定义表格委托
│   └── pagination.py       # 分页控件
├── utils/                  # 工具类目录
│   ├── theme_manager.py    # 主题管理器
│   └── mock_data.py        # Mock 数据生成器
├── requirements.txt        # 项目依赖
└── README.md              # 项目说明
```

## 核心功能

### 1. 架构设计
- **侧边栏导航 (Sidebar)** - 采用现代化侧边栏导航设计
- **多页面堆叠 (QStackedWidget)** - 实现页面无切换
- **四个主要页面**：概览、账本、报表、设置

### 2. 高级表格 (Ledger)
- **Mock 数据生成** - 自动生成 100 条测试数据
- **自定义单元格渲染** - 使用 QStyledItemDelegate 实现：
  - 支出金额显示红色
  - 收入金额显示绿色
  - 货币格式化为 ¥XXX,XXX.XX
- **分页控制栏** - 支持分页显示和每页数量调整
- **筛选功能** - 按日期、分类、类型、账户筛选数据

### 3. 主题引擎
- **深色模式** - 支持实时切换深色/浅色主题
- **全局 QSS 样式** - 统一管理应用程序样式
- **无缝切换** - 主题切换无需重启应用

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行应用

```bash
python main.py
```

## 页面说明

### 概览页面 (Dashboard)
- 显示总收入、总支出、净收入统计
- 收入分类和支出分类占比
- 可视化统计卡片

### 账本页面 (Ledger)
- 显示所有财务交易记录
- 支持分页浏览
- 提供多种筛选条件
- 自定义金额颜色显示

### 报表页面 (Reports)
- 月度财务报表
- 年度概览统计
- 储蓄率计算
- 数据趋势分析

### 设置页面 (Settings)
- 深色模式切换
- 账户信息管理
- 数据备份和恢复
- 数据导出功能

## 开发说明

### 自定义主题

主题样式定义在 `utils/theme_manager.py` 中，包含：
- `apply_light_theme()` - 浅色主题样式
- `apply_dark_theme()` - 深色主题样式

### 添加新页面

1. 在 `ui/` 目录下创建新的页面文件
2. 继承自 `QWidget` 并实现页面 UI
3. 在 `main.py` 中注册新页面
4. 在侧边栏添加导航按钮

### 自定义表格委托

在 `components/custom_delegate.py` 中添加新的委托类，继承自 `QStyledItemDelegate`，重写 `paint()` 和 `displayText()` 方法。

## 许可证

MIT License

## 作者

MyFinance Team