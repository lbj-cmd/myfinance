from typing import List, Optional, Tuple, Dict
from datetime import datetime
from .models import Transaction, TransactionCreate, TransactionUpdate, TransactionFilter
from .etl_service import ETLServices
from .database import DatabaseService

class FinanceService:
    """财务核心服务类，整合所有核心业务逻辑"""

    def __init__(self, db_path: str = 'data/finance.db'):
        """
        初始化财务服务
        :param db_path: 数据库文件路径
        """
        self.db_service = DatabaseService(db_path)
        self.etl_service = ETLServices()

    # 交易管理
    def add_transaction(self, transaction_data: TransactionCreate) -> Optional[Transaction]:
        """
        添加交易记录
        :param transaction_data: 交易数据
        :return: 添加后的交易对象
        """
        return self.db_service.add_transaction(transaction_data)

    def get_transaction(self, transaction_id: int) -> Optional[Transaction]:
        """
        获取交易记录
        :param transaction_id: 交易ID
        :return: 交易对象
        """
        return self.db_service.get_transaction_by_id(transaction_id)

    def update_transaction(self, transaction_id: int, transaction_data: TransactionUpdate) -> Optional[Transaction]:
        """
        更新交易记录
        :param transaction_id: 交易ID
        :param transaction_data: 更新的交易数据
        :return: 更新后的交易对象
        """
        return self.db_service.update_transaction(transaction_id, transaction_data)

    def delete_transaction(self, transaction_id: int) -> bool:
        """
        删除交易记录
        :param transaction_id: 交易ID
        :return: 是否删除成功
        """
        return self.db_service.delete_transaction(transaction_id)

    def get_transactions(self, filters: Optional[TransactionFilter] = None, limit: int = 100, offset: int = 0) -> List[Transaction]:
        """
        获取交易记录列表
        :param filters: 筛选条件
        :param limit: 限制返回数量
        :param offset: 偏移量
        :return: 交易列表
        """
        return self.db_service.get_transactions(filters, limit, offset)

    def get_transaction_count(self, filters: Optional[TransactionFilter] = None) -> int:
        """
        获取交易记录总数
        :param filters: 筛选条件
        :return: 交易总数
        """
        return self.db_service.get_transaction_count(filters)

    def add_transactions_batch(self, transactions_data: List[TransactionCreate]) -> Tuple[int, List[Dict]]:
        """
        批量添加交易记录
        :param transactions_data: 交易数据列表
        :return: 成功添加的数量和错误信息列表
        """
        return self.db_service.add_transactions_batch(transactions_data)

    # ETL相关
    def import_csv(self, file_path: str) -> Tuple[List[Transaction], List[Dict]]:
        """
        导入CSV文件
        :param file_path: CSV文件路径
        :return: 成功导入的交易列表和错误信息列表
        """
        # 1. 导入并清洗数据
        transactions, import_errors = self.etl_service.import_csv(file_path)

        if not transactions:
            return [], import_errors

        # 2. 批量添加到数据库
        transaction_creates = [TransactionCreate(**t.dict()) for t in transactions]
        success_count, db_errors = self.db_service.add_transactions_batch(transaction_creates)

        # 3. 准备结果
        if db_errors:
            import_errors.extend(db_errors)

        # 4. 获取实际添加到数据库的交易
        if success_count > 0:
            # 查询最近添加的交易
            recent_transactions = self.db_service.get_transactions(limit=success_count)
            return recent_transactions, import_errors
        else:
            return [], import_errors

    def export_to_csv(self, file_path: str, filters: Optional[TransactionFilter] = None) -> bool:
        """
        导出交易数据到CSV文件
        :param file_path: 导出文件路径
        :param filters: 筛选条件
        :return: 是否导出成功
        """
        # 获取所有符合条件的交易
        transactions = self.db_service.get_transactions(filters, limit=10000)  # 限制最多导出10000条
        if not transactions:
            return False

        # 导出到CSV
        return self.etl_service.export_to_csv(transactions, file_path)

    # 统计相关
    def get_monthly_summary(self, year: int, month: int, account: Optional[str] = None) -> Dict:
        """
        获取月度财务摘要
        :param year: 年份
        :param month: 月份
        :param account: 账户名称（可选）
        :return: 月度摘要数据
        """
        # 构建日期范围
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1) - timedelta(seconds=1)
        else:
            end_date = datetime(year, month + 1, 1) - timedelta(seconds=1)

        # 构建筛选条件
        filters = TransactionFilter(
            start_date=start_date,
            end_date=end_date,
            account=account
        )

        # 获取所有交易
        transactions = self.db_service.get_transactions(filters, limit=1000)

        # 计算总收入、总支出
        total_income = 0.0
        total_expense = 0.0
        category_stats = {}

        for transaction in transactions:
            if transaction.type == 'income':
                total_income += transaction.amount
            elif transaction.type == 'expense':
                total_expense += transaction.amount
                # 统计分类支出
                if transaction.category not in category_stats:
                    category_stats[transaction.category] = 0.0
                category_stats[transaction.category] += transaction.amount

        # 排序分类统计
        sorted_category_stats = dict(sorted(category_stats.items(), key=lambda item: item[1], reverse=True))

        return {
            'year': year,
            'month': month,
            'total_income': total_income,
            'total_expense': total_expense,
            'balance': total_income - total_expense,
            'transaction_count': len(transactions),
            'category_stats': sorted_category_stats
        }

    def get_daily_summary(self, date: datetime, account: Optional[str] = None) -> Dict:
        """
        获取每日财务摘要
        :param date: 日期
        :param account: 账户名称（可选）
        :return: 每日摘要数据
        """
        # 构建日期范围
        start_date = datetime(date.year, date.month, date.day)
        end_date = start_date + timedelta(days=1) - timedelta(seconds=1)

        # 构建筛选条件
        filters = TransactionFilter(
            start_date=start_date,
            end_date=end_date,
            account=account
        )

        # 获取所有交易
        transactions = self.db_service.get_transactions(filters, limit=1000)

        # 计算总收入、总支出
        total_income = 0.0
        total_expense = 0.0
        category_stats = {}

        for transaction in transactions:
            if transaction.type == 'income':
                total_income += transaction.amount
            elif transaction.type == 'expense':
                total_expense += transaction.amount
                # 统计分类支出
                if transaction.category not in category_stats:
                    category_stats[transaction.category] = 0.0
                category_stats[transaction.category] += transaction.amount

        # 排序分类统计
        sorted_category_stats = dict(sorted(category_stats.items(), key=lambda item: item[1], reverse=True))

        return {
            'date': date.strftime('%Y-%m-%d'),
            'total_income': total_income,
            'total_expense': total_expense,
            'balance': total_income - total_expense,
            'transaction_count': len(transactions),
            'category_stats': sorted_category_stats,
            'transactions': transactions
        }

# 创建全局实例
finance_service = FinanceService()
