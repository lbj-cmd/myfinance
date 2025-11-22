from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
import logging
import os
import pandas as pd

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 创建数据库引擎
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finance.db")
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}  # SQLite需要设置这个参数
)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 声明基类
Base = declarative_base()


class TransactionDB(Base):
    """交易数据模型对应的数据库表"""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    date = Column(DateTime, nullable=False)
    amount = Column(Float, nullable=False)
    description = Column(String(255), nullable=False)
    category = Column(String(50), nullable=False)
    type = Column(String(20), nullable=False)  # income或expense
    account = Column(String(50), nullable=False)
    merchant = Column(String(100))
    notes = Column(String(500))
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


# 创建数据库表
Base.metadata.create_all(bind=engine)


class DataService:
    """数据存储服务"""

    def __init__(self, db: Optional[Session] = None):
        self.db = db or SessionLocal()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.db.rollback()
        self.db.close()

    def create_transaction(self, transaction_data: Dict[str, Any]) -> TransactionDB:
        """创建交易记录"""
        try:
            # 确保日期是datetime类型
            if isinstance(transaction_data['date'], str):
                transaction_data['date'] = datetime.fromisoformat(transaction_data['date'])

            transaction = TransactionDB(**transaction_data)
            self.db.add(transaction)
            self.db.commit()
            self.db.refresh(transaction)
            logger.info(f"成功创建交易记录: ID={transaction.id}")
            return transaction
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"创建交易记录失败: {str(e)}")
            raise

    def create_transactions_bulk(self, transactions_data: List[Dict[str, Any]]) -> List[TransactionDB]:
        """批量创建交易记录"""
        try:
            # 确保日期是datetime类型
            for data in transactions_data:
                if isinstance(data['date'], str):
                    data['date'] = datetime.fromisoformat(data['date'])

            transactions = []
            for data in transactions_data:
                transaction = TransactionDB(**data)
                self.db.add(transaction)
                transactions.append(transaction)
            
            self.db.commit()
            # 刷新所有对象以获取ID
            for transaction in transactions:
                self.db.refresh(transaction)
            logger.info(f"成功批量创建{len(transactions)}条交易记录")
            return transactions
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"批量创建交易记录失败: {str(e)}")
            raise

    def get_transaction_by_id(self, transaction_id: int) -> Optional[TransactionDB]:
        """根据ID获取交易记录"""
        try:
            transaction = self.db.query(TransactionDB).filter(TransactionDB.id == transaction_id).first()
            return transaction
        except SQLAlchemyError as e:
            logger.error(f"获取交易记录失败: {str(e)}")
            raise

    def get_transactions(self, 
                        start_date: Optional[datetime] = None,
                        end_date: Optional[datetime] = None,
                        min_amount: Optional[float] = None,
                        max_amount: Optional[float] = None,
                        category: Optional[str] = None,
                        type: Optional[str] = None,  # type是关键字，所以用type_会更好，但这里保持一致
                        account: Optional[str] = None,
                        merchant: Optional[str] = None,
                        description_contains: Optional[str] = None,
                        page: int = 1,
                        page_size: int = 20) -> Tuple[List[TransactionDB], int]:
        """根据筛选条件获取交易记录"""
        try:
            query = self.db.query(TransactionDB)

            # 添加筛选条件
            if start_date:
                query = query.filter(TransactionDB.date >= start_date)
            if end_date:
                query = query.filter(TransactionDB.date <= end_date)
            if min_amount is not None:
                query = query.filter(TransactionDB.amount >= min_amount)
            if max_amount is not None:
                query = query.filter(TransactionDB.amount <= max_amount)
            if category:
                query = query.filter(TransactionDB.category == category)
            if type:
                query = query.filter(TransactionDB.type == type)
            if account:
                query = query.filter(TransactionDB.account == account)
            if merchant:
                query = query.filter(TransactionDB.merchant == merchant)
            if description_contains:
                query = query.filter(TransactionDB.description.ilike(f"%{description_contains}%"))

            # 获取总记录数
            total = query.count()

            # 分页
            offset = (page - 1) * page_size
            transactions = query.order_by(TransactionDB.date.desc()).offset(offset).limit(page_size).all()

            return transactions, total
        except SQLAlchemyError as e:
            logger.error(f"获取交易记录失败: {str(e)}")
            raise

    def update_transaction(self, transaction_id: int, update_data: Dict[str, Any]) -> Optional[TransactionDB]:
        """更新交易记录"""
        try:
            transaction = self.db.query(TransactionDB).filter(TransactionDB.id == transaction_id).first()
            if not transaction:
                return None

            # 确保日期是datetime类型
            if 'date' in update_data and isinstance(update_data['date'], str):
                update_data['date'] = datetime.fromisoformat(update_data['date'])

            # 更新字段
            for key, value in update_data.items():
                if hasattr(transaction, key):
                    setattr(transaction, key, value)

            self.db.commit()
            self.db.refresh(transaction)
            logger.info(f"成功更新交易记录: ID={transaction.id}")
            return transaction
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"更新交易记录失败: {str(e)}")
            raise

    def delete_transaction(self, transaction_id: int) -> bool:
        """删除交易记录"""
        try:
            transaction = self.db.query(TransactionDB).filter(TransactionDB.id == transaction_id).first()
            if not transaction:
                return False

            self.db.delete(transaction)
            self.db.commit()
            logger.info(f"成功删除交易记录: ID={transaction_id}")
            return True
        except SQLAlchemyError as e:
            self.db.rollback()
            logger.error(f"删除交易记录失败: {str(e)}")
            raise

    def get_categories(self) -> List[str]:
        """获取所有分类"""
        try:
            categories = self.db.query(TransactionDB.category).distinct().all()
            return [category[0] for category in categories]
        except SQLAlchemyError as e:
            logger.error(f"获取分类失败: {str(e)}")
            raise

    def get_accounts(self) -> List[str]:
        """获取所有账户"""
        try:
            accounts = self.db.query(TransactionDB.account).distinct().all()
            return [account[0] for account in accounts]
        except SQLAlchemyError as e:
            logger.error(f"获取账户失败: {str(e)}")
            raise

    def get_merchants(self) -> List[str]:
        """获取所有商家"""
        try:
            merchants = self.db.query(TransactionDB.merchant).distinct().all()
            return [merchant[0] for merchant in merchants if merchant[0]]
        except SQLAlchemyError as e:
            logger.error(f"获取商家失败: {str(e)}")
            raise

    def get_statistics(self, 
                      start_date: Optional[datetime] = None,
                      end_date: Optional[datetime] = None) -> Dict[str, Any]:
        """获取统计信息"""
        try:
            query = self.db.query(TransactionDB)

            # 添加日期筛选
            if start_date:
                query = query.filter(TransactionDB.date >= start_date)
            if end_date:
                query = query.filter(TransactionDB.date <= end_date)

            # 总交易数
            total_transactions = query.count()

            # 总收入和总支出
            total_income = query.filter(TransactionDB.type == 'income').with_entities(func.sum(TransactionDB.amount)).scalar() or 0.0
            total_expense = query.filter(TransactionDB.type == 'expense').with_entities(func.sum(TransactionDB.amount)).scalar() or 0.0
            balance = total_income - total_expense

            # 按分类统计
            category_stats = query.with_entities(
                TransactionDB.category,
                func.sum(TransactionDB.amount).label('total_amount'),
                func.count(TransactionDB.id).label('transaction_count')
            ).group_by(TransactionDB.category).all()

            # 按账户统计
            account_stats = query.with_entities(
                TransactionDB.account,
                func.sum(TransactionDB.amount).label('total_amount'),
                func.count(TransactionDB.id).label('transaction_count')
            ).group_by(TransactionDB.account).all()

            # 按日期统计（天）
            daily_stats = query.with_entities(
                func.date(TransactionDB.date).label('date'),
                func.sum(TransactionDB.amount).label('total_amount'),
                func.count(TransactionDB.id).label('transaction_count')
            ).group_by(func.date(TransactionDB.date)).order_by('date').all()

            # 按月份统计
            monthly_stats = query.with_entities(
                func.strftime('%Y-%m', TransactionDB.date).label('month'),
                func.sum(TransactionDB.amount).label('total_amount'),
                func.count(TransactionDB.id).label('transaction_count')
            ).group_by(func.strftime('%Y-%m', TransactionDB.date)).order_by('month').all()

            return {
                'total_transactions': total_transactions,
                'total_income': total_income,
                'total_expense': total_expense,
                'balance': balance,
                'category_stats': [{
                    'category': stat.category,
                    'total_amount': stat.total_amount,
                    'transaction_count': stat.transaction_count
                } for stat in category_stats],
                'account_stats': [{
                    'account': stat.account,
                    'total_amount': stat.total_amount,
                    'transaction_count': stat.transaction_count
                } for stat in account_stats],
                'daily_stats': [{
                    'date': stat.date,
                    'total_amount': stat.total_amount,
                    'transaction_count': stat.transaction_count
                } for stat in daily_stats],
                'monthly_stats': [{
                    'month': stat.month,
                    'total_amount': stat.total_amount,
                    'transaction_count': stat.transaction_count
                } for stat in monthly_stats]
            }
        except SQLAlchemyError as e:
            logger.error(f"获取统计信息失败: {str(e)}")
            raise

    def get_monthly_trend(self, year: int) -> Dict[str, Any]:
        """获取月度趋势数据"""
        try:
            # 构造日期范围
            start_date = datetime(year, 1, 1)
            end_date = datetime(year, 12, 31)

            # 获取每个月的收入和支出
            monthly_data = []
            for month in range(1, 13):
                month_start = datetime(year, month, 1)
                if month == 12:
                    month_end = datetime(year, month, 31)
                else:
                    month_end = datetime(year, month + 1, 1) - timedelta(days=1)

                # 计算收入
                income = self.db.query(func.sum(TransactionDB.amount))\
                    .filter(TransactionDB.type == 'income')\
                    .filter(TransactionDB.date >= month_start)\
                    .filter(TransactionDB.date <= month_end)\
                    .scalar() or 0.0

                # 计算支出
                expense = self.db.query(func.sum(TransactionDB.amount))\
                    .filter(TransactionDB.type == 'expense')\
                    .filter(TransactionDB.date >= month_start)\
                    .filter(TransactionDB.date <= month_end)\
                    .scalar() or 0.0

                monthly_data.append({
                    'month': month,
                    'income': income,
                    'expense': expense,
                    'balance': income - expense
                })

            return {
                'year': year,
                'monthly_data': monthly_data
            }
        except SQLAlchemyError as e:
            logger.error(f"获取月度趋势数据失败: {str(e)}")
            raise

    def get_top_categories(self, limit: int = 5, type: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取 top N 分类"""
        try:
            query = self.db.query(
                TransactionDB.category,
                func.sum(TransactionDB.amount).label('total_amount'),
                func.count(TransactionDB.id).label('transaction_count')
            )

            if type:
                query = query.filter(TransactionDB.type == type)

            top_categories = query.group_by(TransactionDB.category)\
                .order_by(func.sum(TransactionDB.amount).desc())\
                .limit(limit)\
                .all()

            return [{
                'category': stat.category,
                'total_amount': stat.total_amount,
                'transaction_count': stat.transaction_count
            } for stat in top_categories]
        except SQLAlchemyError as e:
            logger.error(f"获取 top 分类失败: {str(e)}")
            raise

    def export_to_csv(self, file_path: str, **filters) -> bool:
        """导出交易数据到CSV文件"""
        try:
            # 获取符合条件的交易数据
            transactions, _ = self.get_transactions(**filters)

            if not transactions:
                logger.warning("没有数据可以导出")
                return False

            # 转换为DataFrame
            df = pd.DataFrame([{
                'id': t.id,
                'date': t.date.isoformat(),
                'amount': t.amount,
                'description': t.description,
                'category': t.category,
                'type': t.type,
                'account': t.account,
                'merchant': t.merchant,
                'notes': t.notes,
                'created_at': t.created_at.isoformat(),
                'updated_at': t.updated_at.isoformat()
            } for t in transactions])

            # 导出到CSV
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            logger.info(f"成功导出{len(transactions)}条记录到CSV文件: {file_path}")
            return True
        except Exception as e:
            logger.error(f"导出CSV文件失败: {str(e)}")
            raise


# 依赖注入函数
def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()