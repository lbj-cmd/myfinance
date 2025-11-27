import tempfile
import os
from core.database import DatabaseService
from core.models import TransactionCreate
from datetime import datetime

# 创建临时数据库文件
temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
db_path = temp_db.name
temp_db.close()

print(f'临时数据库路径: {db_path}')

# 初始化数据库服务
db = DatabaseService(db_path)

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

# 删除临时数据库文件
os.unlink(db_path)