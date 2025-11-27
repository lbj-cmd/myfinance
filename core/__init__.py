"""财务数据处理核心模块"""

# 导出主要类和函数
from .models.transaction import (
    Transaction,
    TransactionCreate,
    TransactionUpdate,
    TransactionFilter
)
from .services.import_service import TransactionImportService
from .services.transaction_service import TransactionService
from .repositories.transaction_repository import TransactionRepository

# 版本信息
__version__ = '1.0.0'
__author__ = 'MyFinance Team'

# 便捷函数
def create_transaction_service(db_path: str = 'data/finance.db') -> TransactionService:
    """创建交易服务实例"""
    return TransactionService(db_path)

def create_import_service() -> TransactionImportService:
    """创建导入服务实例"""
    return TransactionImportService()

def create_transaction_repository(db_path: str = 'data/finance.db') -> TransactionRepository:
    """创建交易仓库实例"""
    return TransactionRepository(db_path)
