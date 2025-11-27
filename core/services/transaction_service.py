from typing import List, Optional, Dict, Tuple
from datetime import datetime, timedelta
from core.models.transaction import Transaction, TransactionCreate, TransactionUpdate, TransactionFilter
from core.repositories.transaction_repository import TransactionRepository
from core.services.import_service import TransactionImportService


class TransactionService:
    """交易业务服务层"""
    
    def __init__(self, db_path: str = 'data/finance.db'):
        """初始化服务"""
        self.repository = TransactionRepository(db_path)
        self.import_service = TransactionImportService()
    
    def create_transaction(self, transaction_data: TransactionCreate) -> Transaction:
        """创建新交易"""
        return self.repository.create(transaction_data)
    
    def get_transaction(self, transaction_id: int) -> Optional[Transaction]:
        """根据ID获取交易"""
        return self.repository.get_by_id(transaction_id)
    
    def update_transaction(self, transaction_id: int, transaction_data: TransactionUpdate) -> Optional[Transaction]:
        """更新交易"""
        return self.repository.update(transaction_id, transaction_data)
    
    def delete_transaction(self, transaction_id: int) -> bool:
        """删除交易"""
        return self.repository.delete(transaction_id)
    
    def get_transactions(self, filters: TransactionFilter) -> Tuple[List[Transaction], int]:
        """根据筛选条件获取交易列表"""
        return self.repository.filter(filters)
    
    def get_all_transactions(self, limit: int = 100, offset: int = 0) -> Tuple[List[Transaction], int]:
        """获取所有交易（带分页）"""
        return self.repository.get_all(limit, offset)
    
    def get_transaction_summary(self, start_date: Optional[datetime] = None, 
                              end_date: Optional[datetime] = None) -> Dict:
        """获取交易汇总信息"""
        return self.repository.get_summary(start_date, end_date)
    
    def import_transactions_from_csv(self, file_path: str, 
                                   date_column: str = 'date',
                                   description_column: str = 'description',
                                   amount_column: str = 'amount',
                                   category_column: Optional[str] = None,
                                   type_column: Optional[str] = None,
                                   account_column: str = 'account',
                                   notes_column: Optional[str] = None,
                                   encoding: str = 'utf-8') -> Dict:
        """从CSV文件导入交易数据"""
        # 导入并验证数据
        transactions, errors = self.import_service.import_csv(
            file_path=file_path,
            date_column=date_column,
            description_column=description_column,
            amount_column=amount_column,
            category_column=category_column,
            type_column=type_column,
            account_column=account_column,
            notes_column=notes_column,
            encoding=encoding
        )
        
        # 批量创建有效交易
        inserted_transactions = []
        if transactions:
            inserted_transactions = self.repository.bulk_create(transactions)
        
        # 准备结果
        stats = self.import_service.get_stats()
        result = {
            'success': len(inserted_transactions) > 0,
            'total_records': stats['total_records'],
            'imported_records': len(inserted_transactions),
            'failed_records': len(errors),
            'auto_categorized': stats['auto_categorized'],
            'manual_categorized': stats['manual_categorized'],
            'errors': errors,
            'imported_transactions': inserted_transactions
        }
        
        return result
    
    def get_category_statistics(self, start_date: Optional[datetime] = None, 
                               end_date: Optional[datetime] = None) -> List[Dict]:
        """获取分类统计信息"""
        summary = self.repository.get_summary(start_date, end_date)
        return summary['category_breakdown']
    
    def get_account_statistics(self, start_date: Optional[datetime] = None, 
                              end_date: Optional[datetime] = None) -> List[Dict]:
        """获取账户统计信息"""
        summary = self.repository.get_summary(start_date, end_date)
        return summary['account_breakdown']
    
    def get_daily_summary(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """获取指定时间段内的每日汇总"""
        # 获取该时间段内的所有交易
        filters = TransactionFilter(
            start_date=start_date,
            end_date=end_date,
            limit=10000  # 假设最多10000条记录
        )
        
        transactions, _ = self.repository.filter(filters)
        
        # 按日期分组统计
        daily_summary = {}
        for transaction in transactions:
            date_str = transaction.date.strftime('%Y-%m-%d')
            if date_str not in daily_summary:
                daily_summary[date_str] = {
                    'date': date_str,
                    'total_income': 0.0,
                    'total_expense': 0.0,
                    'transaction_count': 0
                }
            
            if transaction.type == 'income':
                daily_summary[date_str]['total_income'] += transaction.amount
            else:
                daily_summary[date_str]['total_expense'] += transaction.amount
            
            daily_summary[date_str]['transaction_count'] += 1
        
        # 转换为列表并排序
        summary_list = sorted(daily_summary.values(), key=lambda x: x['date'])
        
        # 计算每日净收入
        for item in summary_list:
            item['net_income'] = item['total_income'] - item['total_expense']
            # 保留两位小数
            item['total_income'] = round(item['total_income'], 2)
            item['total_expense'] = round(item['total_expense'], 2)
            item['net_income'] = round(item['net_income'], 2)
        
        return summary_list
    
    def get_monthly_summary(self, year: int = None) -> List[Dict]:
        """获取月度汇总"""
        if year is None:
            year = datetime.now().year
        
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31, 23, 59, 59)
        
        # 获取该年度的所有交易
        filters = TransactionFilter(
            start_date=start_date,
            end_date=end_date,
            limit=10000
        )
        
        transactions, _ = self.repository.filter(filters)
        
        # 按月分组统计
        monthly_summary = {}
        for transaction in transactions:
            month_key = transaction.date.strftime('%Y-%m')
            if month_key not in monthly_summary:
                monthly_summary[month_key] = {
                    'month': month_key,
                    'total_income': 0.0,
                    'total_expense': 0.0,
                    'transaction_count': 0
                }
            
            if transaction.type == 'income':
                monthly_summary[month_key]['total_income'] += transaction.amount
            else:
                monthly_summary[month_key]['total_expense'] += transaction.amount
            
            monthly_summary[month_key]['transaction_count'] += 1
        
        # 转换为列表并排序
        summary_list = sorted(monthly_summary.values(), key=lambda x: x['month'])
        
        # 计算月度净收入
        for item in summary_list:
            item['net_income'] = item['total_income'] - item['total_expense']
            item['total_income'] = round(item['total_income'], 2)
            item['total_expense'] = round(item['total_expense'], 2)
            item['net_income'] = round(item['net_income'], 2)
        
        return summary_list
    
    def get_top_categories(self, period: str = 'month', limit: int = 5) -> List[Dict]:
        """获取支出最多的分类"""
        # 确定时间范围
        now = datetime.now()
        if period == 'week':
            # 最近7天
            start_date = now - timedelta(days=7)
        elif period == 'month':
            # 本月
            start_date = datetime(now.year, now.month, 1)
        elif period == 'year':
            # 本年
            start_date = datetime(now.year, 1, 1)
        else:
            # 默认本月
            start_date = datetime(now.year, now.month, 1)
        
        end_date = now
        
        # 获取分类统计
        category_stats = self.get_category_statistics(start_date, end_date)
        
        # 筛选支出分类并排序
        expense_categories = [
            stat for stat in category_stats 
            if stat['type'] == 'expense'
        ]
        
        # 按支出金额排序
        sorted_categories = sorted(expense_categories, 
                                 key=lambda x: x['total_amount'], 
                                 reverse=True)[:limit]
        
        return sorted_categories
