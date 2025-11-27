import sqlite3
from typing import List, Optional, Dict, Tuple
from datetime import datetime
from core.models.transaction import Transaction, TransactionCreate, TransactionUpdate, TransactionFilter
import json


class TransactionRepository:
    """交易数据仓库，封装数据库操作"""
    
    def __init__(self, db_path: str = 'data/finance.db'):
        """初始化数据库连接"""
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建交易表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                description TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
                account TEXT NOT NULL,
                payee TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # 创建索引以提高查询性能
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_type ON transactions(type)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_account ON transactions(account)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_amount ON transactions(amount)')
        
        conn.commit()
        conn.close()
    
    def _dict_factory(self, cursor, row):
        """将查询结果转换为字典"""
        d = {}
        for idx, col in enumerate(cursor.description):
            d[col[0]] = row[idx]
        return d
    
    def _convert_to_transaction(self, data: Dict) -> Transaction:
        """将字典转换为Transaction对象"""
        # 转换日期格式
        for field in ['date', 'created_at', 'updated_at']:
            if data.get(field):
                data[field] = datetime.strptime(data[field], '%Y-%m-%d %H:%M:%S')
        
        return Transaction(**data)
    
    def create(self, transaction: TransactionCreate) -> Transaction:
        """创建新交易"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = self._dict_factory
        cursor = conn.cursor()
        
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO transactions 
            (date, description, amount, category, type, account, payee, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            transaction.date.strftime('%Y-%m-%d %H:%M:%S'),
            transaction.description,
            transaction.amount,
            transaction.category,
            transaction.type,
            transaction.account,
            transaction.payee,
            now,
            now
        ))
        
        transaction_id = cursor.lastrowid
        conn.commit()
        
        # 获取创建的交易
        created_transaction = self.get_by_id(transaction_id)
        
        conn.close()
        
        return created_transaction
    
    def get_by_id(self, transaction_id: int) -> Optional[Transaction]:
        """根据ID获取交易"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = self._dict_factory
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
        result = cursor.fetchone()
        
        conn.close()
        
        return self._convert_to_transaction(result) if result else None
    
    def update(self, transaction_id: int, transaction_update: TransactionUpdate) -> Optional[Transaction]:
        """更新交易"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 构建更新字段
        update_fields = []
        update_values = []
        
        if transaction_update.date is not None:
            update_fields.append('date = ?')
            update_values.append(transaction_update.date.strftime('%Y-%m-%d %H:%M:%S'))
        
        if transaction_update.description is not None:
            update_fields.append('description = ?')
            update_values.append(transaction_update.description)
        
        if transaction_update.amount is not None:
            update_fields.append('amount = ?')
            update_values.append(transaction_update.amount)
        
        if transaction_update.category is not None:
            update_fields.append('category = ?')
            update_values.append(transaction_update.category)
        
        if transaction_update.type is not None:
            update_fields.append('type = ?')
            update_values.append(transaction_update.type)
        
        if transaction_update.account is not None:
            update_fields.append('account = ?')
            update_values.append(transaction_update.account)
        
        if transaction_update.payee is not None:
            update_fields.append('payee = ?')
            update_values.append(transaction_update.payee)
        
        if not update_fields:
            conn.close()
            return self.get_by_id(transaction_id)
        
        # 添加更新时间
        update_fields.append('updated_at = ?')
        update_values.append(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # 添加ID到参数列表
        update_values.append(transaction_id)
        
        # 执行更新
        update_query = f'UPDATE transactions SET {", ".join(update_fields)} WHERE id = ?'
        cursor.execute(update_query, tuple(update_values))
        
        conn.commit()
        
        # 获取更新后的交易
        updated_transaction = self.get_by_id(transaction_id)
        
        conn.close()
        
        return updated_transaction
    
    def delete(self, transaction_id: int) -> bool:
        """删除交易"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM transactions WHERE id = ?', (transaction_id,))
        affected_rows = cursor.rowcount
        
        conn.commit()
        conn.close()
        
        return affected_rows > 0
    
    def filter(self, filters: TransactionFilter) -> Tuple[List[Transaction], int]:
        """根据筛选条件查询交易"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = self._dict_factory
        cursor = conn.cursor()
        
        # 构建查询条件
        query_conditions = []
        query_params = []
        
        if filters.start_date is not None:
            query_conditions.append('date >= ?')
            query_params.append(filters.start_date.strftime('%Y-%m-%d %H:%M:%S'))
        
        if filters.end_date is not None:
            query_conditions.append('date <= ?')
            query_params.append(filters.end_date.strftime('%Y-%m-%d %H:%M:%S'))
        
        if filters.category is not None:
            query_conditions.append('category = ?')
            query_params.append(filters.category)
        
        if filters.type is not None:
            query_conditions.append('type = ?')
            query_params.append(filters.type)
        
        if filters.account is not None:
            query_conditions.append('account = ?')
            query_params.append(filters.account)
        
        if filters.min_amount is not None:
            query_conditions.append('amount >= ?')
            query_params.append(filters.min_amount)
        
        if filters.max_amount is not None:
            query_conditions.append('amount <= ?')
            query_params.append(filters.max_amount)
        
        if filters.description_contains is not None:
            query_conditions.append('description LIKE ?')
            query_params.append(f'%{filters.description_contains}%')
        
        # 构建基础查询
        base_query = 'SELECT * FROM transactions'
        if query_conditions:
            base_query += ' WHERE ' + ' AND '.join(query_conditions)
        
        # 获取总记录数
        count_query = f'SELECT COUNT(*) as total FROM ({base_query}) AS subquery'
        cursor.execute(count_query, tuple(query_params))
        total = cursor.fetchone()['total']
        
        # 添加排序和分页
        base_query += ' ORDER BY date DESC, id DESC'
        if filters.limit is not None:
            base_query += ' LIMIT ?'
            query_params.append(filters.limit)
        
        if filters.offset is not None:
            base_query += ' OFFSET ?'
            query_params.append(filters.offset)
        
        # 执行查询
        cursor.execute(base_query, tuple(query_params))
        results = cursor.fetchall()
        
        conn.close()
        
        # 转换为Transaction对象
        transactions = [self._convert_to_transaction(result) for result in results]
        
        return transactions, total
    
    def get_all(self, limit: int = 100, offset: int = 0) -> Tuple[List[Transaction], int]:
        """获取所有交易（带分页）"""
        filters = TransactionFilter(limit=limit, offset=offset)
        return self.filter(filters)
    
    def get_summary(self, start_date: Optional[datetime] = None, 
                   end_date: Optional[datetime] = None) -> Dict:
        """获取交易汇总信息"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = self._dict_factory
        cursor = conn.cursor()
        
        query_conditions = []
        query_params = []
        
        if start_date is not None:
            query_conditions.append('date >= ?')
            query_params.append(start_date.strftime('%Y-%m-%d %H:%M:%S'))
        
        if end_date is not None:
            query_conditions.append('date <= ?')
            query_params.append(end_date.strftime('%Y-%m-%d %H:%M:%S'))
        
        base_query = 'SELECT * FROM transactions'
        if query_conditions:
            base_query += ' WHERE ' + ' AND '.join(query_conditions)
        
        # 总收支统计
        cursor.execute(f'''
            SELECT 
                SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END) as total_income,
                SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END) as total_expense,
                COUNT(*) as total_transactions
            FROM ({base_query}) AS subquery
        ''', tuple(query_params))
        summary = cursor.fetchone()
        
        # 分类统计
        cursor.execute(f'''\n            SELECT 
                category,\n                type,\n                SUM(amount) as total_amount,\n                COUNT(*) as transaction_count\n            FROM ({base_query}) AS subquery\n            GROUP BY category, type\n            ORDER BY total_amount DESC\n        ''', tuple(query_params))
        category_summary = cursor.fetchall()
        
        # 账户统计
        cursor.execute(f'''\n            SELECT \n                account,\n                type,\n                SUM(amount) as total_amount,\n                COUNT(*) as transaction_count\n            FROM ({base_query}) AS subquery\n            GROUP BY account, type\n            ORDER BY total_amount DESC\n        ''', tuple(query_params))
        account_summary = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_income': summary['total_income'] or 0,
            'total_expense': summary['total_expense'] or 0,
            'net_income': (summary['total_income'] or 0) - (summary['total_expense'] or 0),
            'total_transactions': summary['total_transactions'] or 0,
            'category_breakdown': category_summary,
            'account_breakdown': account_summary
        }
    
    def bulk_create(self, transactions: List[TransactionCreate]) -> List[Transaction]:
        """批量创建交易"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = self._dict_factory
        cursor = conn.cursor()
        
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 准备批量插入数据
        insert_data = []
        for transaction in transactions:
            insert_data.append((
                transaction.date.strftime('%Y-%m-%d %H:%M:%S'),
                transaction.description,
                transaction.amount,
                transaction.category,
                transaction.type,
                transaction.account,
                transaction.payee,
                now,
                now
            ))
        
        # 执行批量插入
        cursor.executemany('''
            INSERT INTO transactions 
            (date, description, amount, category, type, account, payee, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', insert_data)
        
        conn.commit()
        
        # 获取插入的交易ID
        last_id = cursor.lastrowid
        inserted_ids = range(last_id - len(transactions) + 1, last_id + 1)
        
        # 获取插入的交易
        inserted_transactions = []
        for transaction_id in inserted_ids:
            transaction = self.get_by_id(transaction_id)
            if transaction:
                inserted_transactions.append(transaction)
        
        conn.close()
        
        return inserted_transactions
