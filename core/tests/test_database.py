import unittest
import tempfile
import os
from datetime import datetime
from core.database import DatabaseService
from core.models import TransactionCreate, TransactionUpdate, TransactionFilter

class TestDatabaseService(unittest.TestCase):
    """测试数据库服务"""

    def setUp(self):
        """测试前的准备工作"""
        # 创建临时数据库文件
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()

        # 初始化数据库服务
        self.db_service = DatabaseService(self.db_path)

        # 创建测试交易数据
        self.test_transaction = TransactionCreate(
            date=datetime(2025, 1, 1, 10, 0, 0),
            amount=1000.0,
            type='income',
            category='工资',
            description='月工资',
            account='银行卡'
        )

    def tearDown(self):
        """测试后的清理工作"""
        # 关闭数据库连接
        self.db_service.close()
        # 删除临时数据库文件
        os.unlink(self.db_path)

    def test_add_transaction(self):
        """测试添加交易记录"""
        transaction = self.db_service.add_transaction(self.test_transaction)
        self.assertIsNotNone(transaction)
        self.assertIsNotNone(transaction.id)
        self.assertEqual(transaction.amount, 1000.0)
        self.assertEqual(transaction.category, '工资')

    def test_get_transaction_by_id(self):
        """测试根据ID获取交易记录"""
        # 先添加交易
        added_transaction = self.db_service.add_transaction(self.test_transaction)
        self.assertIsNotNone(added_transaction)

        # 根据ID获取交易
        retrieved_transaction = self.db_service.get_transaction_by_id(added_transaction.id)
        self.assertIsNotNone(retrieved_transaction)
        self.assertEqual(retrieved_transaction.id, added_transaction.id)
        self.assertEqual(retrieved_transaction.amount, 1000.0)

    def test_update_transaction(self):
        """测试更新交易记录"""
        # 先添加交易
        added_transaction = self.db_service.add_transaction(self.test_transaction)
        self.assertIsNotNone(added_transaction)

        # 更新交易
        update_data = TransactionUpdate(
            amount=1200.0,
            description='月工资（调整）'
        )
        updated_transaction = self.db_service.update_transaction(added_transaction.id, update_data)
        self.assertIsNotNone(updated_transaction)
        self.assertEqual(updated_transaction.amount, 1200.0)
        self.assertEqual(updated_transaction.description, '月工资（调整）')

    def test_delete_transaction(self):
        """测试删除交易记录"""
        # 先添加交易
        added_transaction = self.db_service.add_transaction(self.test_transaction)
        self.assertIsNotNone(added_transaction)

        # 删除交易
        delete_result = self.db_service.delete_transaction(added_transaction.id)
        self.assertTrue(delete_result)

        # 验证交易已删除
        retrieved_transaction = self.db_service.get_transaction_by_id(added_transaction.id)
        self.assertIsNone(retrieved_transaction)

    def test_get_transactions(self):
        """测试获取交易记录列表"""
        # 添加多条交易
        for i in range(5):
            transaction = TransactionCreate(
                date=datetime(2025, 1, i + 1, 10, 0, 0),
                amount=100.0 * (i + 1),
                type='expense' if i % 2 == 0 else 'income',
                category='餐饮' if i % 2 == 0 else '工资',
                description=f'测试交易{i + 1}',
                account='银行卡'
            )
            self.db_service.add_transaction(transaction)

        # 获取交易列表
        transactions = self.db_service.get_transactions(limit=10)
        self.assertEqual(len(transactions), 5)

        # 按日期降序排列
        self.assertEqual(transactions[0].date, datetime(2025, 1, 5, 10, 0, 0))
        self.assertEqual(transactions[-1].date, datetime(2025, 1, 1, 10, 0, 0))

    def test_get_transactions_with_filters(self):
        """测试带筛选条件的交易查询"""
        # 添加多条交易
        for i in range(5):
            transaction = TransactionCreate(
                date=datetime(2025, 1, i + 1, 10, 0, 0),
                amount=100.0 * (i + 1),
                type='expense' if i % 2 == 0 else 'income',
                category='餐饮' if i % 2 == 0 else '工资',
                description=f'测试交易{i + 1}',
                account='银行卡'
            )
            self.db_service.add_transaction(transaction)

        # 构建筛选条件
        filters = TransactionFilter(
            start_date=datetime(2025, 1, 2),
            end_date=datetime(2025, 1, 4),
            type='expense',
            min_amount=200.0
        )

        # 获取符合条件的交易
        transactions = self.db_service.get_transactions(filters)
        self.assertEqual(len(transactions), 1)
        self.assertEqual(transactions[0].date, datetime(2025, 1, 3, 10, 0, 0))
        self.assertEqual(transactions[0].amount, 300.0)

    def test_add_transactions_batch(self):
        """测试批量添加交易记录"""
        # 创建批量交易数据
        transactions_data = []
        for i in range(3):
            transaction = TransactionCreate(
                date=datetime(2025, 1, i + 1, 10, 0, 0),
                amount=100.0 * (i + 1),
                type='expense',
                category='餐饮',
                description=f'批量交易{i + 1}',
                account='银行卡'
            )
            transactions_data.append(transaction)

        # 批量添加
        success_count, errors = self.db_service.add_transactions_batch(transactions_data)
        self.assertEqual(success_count, 3)
        self.assertEqual(len(errors), 0)

        # 验证交易已添加
        transactions = self.db_service.get_transactions()
        self.assertEqual(len(transactions), 3)

if __name__ == '__main__':
    unittest.main()
