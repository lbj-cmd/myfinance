import sqlite3
import os
from datetime import datetime
from typing import List, Optional, Tuple, Dict
from .models import Transaction, TransactionCreate, TransactionUpdate, TransactionFilter


class DatabaseService:
    def __init__(self, db_path: str = 'data/finance.db'):
        """
        初始化数据库连接
        :param db_path: 数据库文件路径
        """
        self.db_path = db_path
        self.conn = None
        # 确保数据目录存在（如果不是内存数据库）
        if db_path != ':memory:':
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        # 如果是内存数据库，保持持久连接
        if db_path == ':memory:':
            self.conn = sqlite3.connect(db_path)
        self._create_tables()

    def _create_tables(self):
        """创建数据库表"""
        if self.conn:
            # 使用持久连接
            cursor = self.conn.cursor()
            # 创建交易表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    amount REAL NOT NULL,
                    type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT,
                    account TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            ''')
            self.conn.commit()
        else:
            # 使用临时连接
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # 创建交易表
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS transactions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date TEXT NOT NULL,
                        amount REAL NOT NULL,
                        type TEXT NOT NULL,
                        category TEXT NOT NULL,
                        description TEXT,
                        account TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                ''')
                conn.commit()

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None

    def _dict_factory(self, cursor, row):
        """将查询结果转换为字典"""
        d = {}
        for idx, col in enumerate(cursor.description):
            d[col[0]] = row[idx]
        return d

    def add_transaction(self, transaction: TransactionCreate) -> Optional[Transaction]:
        """
        添加交易记录
        :param transaction: 交易数据
        :return: 添加后的交易对象（包含ID）
        """
        try:
            if self.conn:
                # 使用持久连接
                self.conn.row_factory = self._dict_factory
                cursor = self.conn.cursor()
                created_at = datetime.now()
                updated_at = created_at
                cursor.execute('''
                    INSERT INTO transactions (date, amount, type, category, description, account, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    transaction.date.strftime('%Y-%m-%d %H:%M:%S'),
                    transaction.amount,
                    transaction.type,
                    transaction.category,
                    transaction.description,
                    transaction.account,
                    created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    updated_at.strftime('%Y-%m-%d %H:%M:%S')
                ))
                self.conn.commit()
                transaction_id = cursor.lastrowid

                # 查询刚插入的记录
                cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
                row = cursor.fetchone()
            else:
                # 使用临时连接
                with sqlite3.connect(self.db_path) as conn:
                    conn.row_factory = self._dict_factory
                    cursor = conn.cursor()
                    created_at = datetime.now()
                    updated_at = created_at
                    cursor.execute('''
                        INSERT INTO transactions (date, amount, type, category, description, account, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        transaction.date.strftime('%Y-%m-%d %H:%M:%S'),
                        transaction.amount,
                        transaction.type,
                        transaction.category,
                        transaction.description,
                        transaction.account,
                        created_at.strftime('%Y-%m-%d %H:%M:%S'),
                        updated_at.strftime('%Y-%m-%d %H:%M:%S')
                    ))
                    conn.commit()
                    transaction_id = cursor.lastrowid

                    # 查询刚插入的记录
                    cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
                    row = cursor.fetchone()

            if row:
                return Transaction(
                    id=row['id'],
                    date=datetime.strptime(row['date'], '%Y-%m-%d %H:%M:%S'),
                    amount=row['amount'],
                    type=row['type'],
                    category=row['category'],
                    description=row['description'],
                    account=row['account'],
                    created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S'),
                    updated_at=datetime.strptime(row['updated_at'], '%Y-%m-%d %H:%M:%S')
                )
            return None
        except Exception as e:
            print(f'添加交易失败: {str(e)}')
            return None

    def get_transaction_by_id(self, transaction_id: int) -> Optional[Transaction]:
        """
        根据ID获取交易记录
        :param transaction_id: 交易ID
        :return: 交易对象
        """
        try:
            if self.conn:
                # 使用持久连接
                self.conn.row_factory = self._dict_factory
                cursor = self.conn.cursor()
                cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
                row = cursor.fetchone()
            else:
                # 使用临时连接
                with sqlite3.connect(self.db_path) as conn:
                    conn.row_factory = self._dict_factory
                    cursor = conn.cursor()
                    cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
                    row = cursor.fetchone()

            if row:
                return Transaction(
                    id=row['id'],
                    date=datetime.strptime(row['date'], '%Y-%m-%d %H:%M:%S'),
                    amount=row['amount'],
                    type=row['type'],
                    category=row['category'],
                    description=row['description'],
                    account=row['account'],
                    created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S'),
                    updated_at=datetime.strptime(row['updated_at'], '%Y-%m-%d %H:%M:%S')
                )
            return None
        except Exception as e:
            print(f'获取交易失败: {str(e)}')
            return None

    def update_transaction(self, transaction_id: int, transaction_update: TransactionUpdate) -> Optional[Transaction]:
        """
        更新交易记录
        :param transaction_id: 交易ID
        :param transaction_update: 更新的交易数据
        :return: 更新后的交易对象
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                # 获取当前交易数据
                conn.row_factory = self._dict_factory
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
                current_row = cursor.fetchone()

                if not current_row:
                    return None

                # 合并更新数据
                updated_data = current_row.copy()
                if transaction_update.date is not None:
                    updated_data['date'] = transaction_update.date.strftime('%Y-%m-%d %H:%M:%S')
                if transaction_update.amount is not None:
                    updated_data['amount'] = transaction_update.amount
                if transaction_update.type is not None:
                    updated_data['type'] = transaction_update.type
                if transaction_update.category is not None:
                    updated_data['category'] = transaction_update.category
                if transaction_update.description is not None:
                    updated_data['description'] = transaction_update.description
                if transaction_update.account is not None:
                    updated_data['account'] = transaction_update.account
                updated_data['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                # 执行更新
                cursor.execute('''
                    UPDATE transactions SET
                        date = ?, amount = ?, type = ?, category = ?, description = ?, account = ?, updated_at = ?
                    WHERE id = ?
                ''', (
                    updated_data['date'],
                    updated_data['amount'],
                    updated_data['type'],
                    updated_data['category'],
                    updated_data['description'],
                    updated_data['account'],
                    updated_data['updated_at'],
                    transaction_id
                ))
                conn.commit()

                # 查询更新后的记录
                cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
                row = cursor.fetchone()

                if row:
                    return Transaction(
                        id=row['id'],
                        date=datetime.strptime(row['date'], '%Y-%m-%d %H:%M:%S'),
                        amount=row['amount'],
                        type=row['type'],
                        category=row['category'],
                        description=row['description'],
                        account=row['account'],
                        created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S'),
                        updated_at=datetime.strptime(row['updated_at'], '%Y-%m-%d %H:%M:%S')
                    )
            return None
        except Exception as e:
            print(f'更新交易失败: {str(e)}')
            return None

    def delete_transaction(self, transaction_id: int) -> bool:
        """
        删除交易记录
        :param transaction_id: 交易ID
        :return: 是否删除成功
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM transactions WHERE id = ?', (transaction_id,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f'删除交易失败: {str(e)}')
            return False

    def get_transactions(self, filters: Optional[TransactionFilter] = None, limit: int = 100, offset: int = 0) -> List[Transaction]:
        """
        获取交易记录列表，支持多条件筛选
        :param filters: 筛选条件
        :param limit: 限制返回数量
        :param offset: 偏移量
        :return: 交易列表
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = self._dict_factory
                cursor = conn.cursor()

                # 构建查询语句
                query = 'SELECT * FROM transactions WHERE 1=1'
                params = []

                if filters:
                    if filters.start_date is not None:
                        query += ' AND date >= ?'
                        params.append(filters.start_date.strftime('%Y-%m-%d %H:%M:%S'))
                    if filters.end_date is not None:
                        query += ' AND date <= ?'
                        params.append(filters.end_date.strftime('%Y-%m-%d %H:%M:%S'))
                    if filters.type is not None:
                        query += ' AND type = ?'
                        params.append(filters.type)
                    if filters.category is not None:
                        query += ' AND category = ?'
                        params.append(filters.category)
                    if filters.min_amount is not None:
                        query += ' AND amount >= ?'
                        params.append(filters.min_amount)
                    if filters.max_amount is not None:
                        query += ' AND amount <= ?'
                        params.append(filters.max_amount)
                    if filters.account is not None:
                        query += ' AND account = ?'
                        params.append(filters.account)
                    if filters.description is not None:
                        query += ' AND description LIKE ?'
                        params.append(f'%{filters.description}%')

                # 添加排序和分页
                query += ' ORDER BY date DESC, id DESC LIMIT ? OFFSET ?'
                params.extend([limit, offset])

                # 执行查询
                cursor.execute(query, params)
                rows = cursor.fetchall()

                # 转换为Transaction对象
                transactions = []
                for row in rows:
                    transactions.append(Transaction(
                        id=row['id'],
                        date=datetime.strptime(row['date'], '%Y-%m-%d %H:%M:%S'),
                        amount=row['amount'],
                        type=row['type'],
                        category=row['category'],
                        description=row['description'],
                        account=row['account'],
                        created_at=datetime.strptime(row['created_at'], '%Y-%m-%d %H:%M:%S'),
                        updated_at=datetime.strptime(row['updated_at'], '%Y-%m-%d %H:%M:%S')
                    ))

                return transactions
        except Exception as e:
            print(f'获取交易列表失败: {str(e)}')
            return []

    def get_transaction_count(self, filters: Optional[TransactionFilter] = None) -> int:
        """
        获取交易记录总数，支持多条件筛选
        :param filters: 筛选条件
        :return: 交易总数
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()

                # 构建查询语句
                query = 'SELECT COUNT(*) FROM transactions WHERE 1=1'
                params = []

                if filters:
                    if filters.start_date is not None:
                        query += ' AND date >= ?'
                        params.append(filters.start_date.strftime('%Y-%m-%d %H:%M:%S'))
                    if filters.end_date is not None:
                        query += ' AND date <= ?'
                        params.append(filters.end_date.strftime('%Y-%m-%d %H:%M:%S'))
                    if filters.type is not None:
                        query += ' AND type = ?'
                        params.append(filters.type)
                    if filters.category is not None:
                        query += ' AND category = ?'
                        params.append(filters.category)
                    if filters.min_amount is not None:
                        query += ' AND amount >= ?'
                        params.append(filters.min_amount)
                    if filters.max_amount is not None:
                        query += ' AND amount <= ?'
                        params.append(filters.max_amount)
                    if filters.account is not None:
                        query += ' AND account = ?'
                        params.append(filters.account)
                    if filters.description is not None:
                        query += ' AND description LIKE ?'
                        params.append(f'%{filters.description}%')

                # 执行查询
                cursor.execute(query, params)
                count = cursor.fetchone()[0]

                return count
        except Exception as e:
            print(f'获取交易总数失败: {str(e)}')
            return 0

    def add_transactions_batch(self, transactions: List[TransactionCreate]) -> Tuple[int, List[Dict]]:
        """
        批量添加交易记录
        :param transactions: 交易列表
        :return: 成功添加的数量和错误信息列表
        """
        success_count = 0
        errors = []

        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                created_at = datetime.now()
                updated_at = created_at

                for i, transaction in enumerate(transactions):
                    try:
                        cursor.execute('''
                            INSERT INTO transactions (date, amount, type, category, description, account, created_at, updated_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            transaction.date.strftime('%Y-%m-%d %H:%M:%S'),
                            transaction.amount,
                            transaction.type,
                            transaction.category,
                            transaction.description,
                            transaction.account,
                            created_at.strftime('%Y-%m-%d %H:%M:%S'),
                            updated_at.strftime('%Y-%m-%d %H:%M:%S')
                        ))
                        success_count += 1
                    except Exception as e:
                        errors.append({
                            'index': i,
                            'error': str(e),
                            'data': transaction.dict()
                        })

                conn.commit()

        except Exception as e:
            errors.append({'error': f'批量添加失败: {str(e)}'})

        return success_count, errors
