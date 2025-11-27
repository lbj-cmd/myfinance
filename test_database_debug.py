from core.database import DatabaseService
from core.models import TransactionCreate
from datetime import datetime
import sqlite3

# 测试1：使用DatabaseService类
print("测试1：使用DatabaseService类")
db = DatabaseService(':memory:')

# 创建测试交易数据
transaction = TransactionCreate(
    date=datetime.now(),
    amount=100.0,
    type='income',
    category='工资',
    account='银行卡'
)

# 添加交易记录
result = db.add_transaction(transaction)
print(f'添加交易结果: {result}')
print(f'交易ID: {result.id if result else None}')

# 根据ID获取交易记录
if result:
    retrieved = db.get_transaction_by_id(result.id)
    print(f'根据ID获取交易结果: {retrieved}')
    print(f'获取到的交易ID: {retrieved.id if retrieved else None}')

# 测试2：直接使用sqlite3连接
print("\n测试2：直接使用sqlite3连接")
conn = sqlite3.connect(':memory:')
cursor = conn.cursor()

# 创建表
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

# 插入数据
created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
cursor.execute('''
    INSERT INTO transactions (date, amount, type, category, description, account, created_at, updated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
''', (
    datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    100.0,
    'income',
    '工资',
    '',
    '银行卡',
    created_at,
    created_at
))
conn.commit()
transaction_id = cursor.lastrowid
print(f'插入交易ID: {transaction_id}')

# 查询数据
cursor.execute('SELECT * FROM transactions WHERE id = ?', (transaction_id,))
row = cursor.fetchone()
print(f'查询结果: {row}')

conn.close()