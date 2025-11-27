import unittest
import tempfile
import os
from datetime import datetime
import pandas as pd
from core.finance_service import FinanceService
from core.models import TransactionCreate, TransactionFilter

class TestFinanceService(unittest.TestCase):
    """测试财务核心服务"""

    def setUp(self):
        """测试前的准备工作"""
        # 创建临时数据库文件
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()

        # 初始化财务服务
        self.finance_service = FinanceService(self.db_path)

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
        # 删除临时数据库文件
        os.unlink(self.db_path)

    def test_add_transaction(self):
        """测试添加交易记录"""
        transaction = self.finance_service.add_transaction(self.test_transaction)
        self.assertIsNotNone(transaction)
        self.assertIsNotNone(transaction.id)
        self.assertEqual(transaction.amount, 1000.0)

    def test_get_transaction(self):
        """测试获取交易记录"""
        # 先添加交易
        added_transaction = self.finance_service.add_transaction(self.test_transaction)
        self.assertIsNotNone(added_transaction)

        # 根据ID获取交易
        retrieved_transaction = self.finance_service.get_transaction(added_transaction.id)
        self.assertIsNotNone(retrieved_transaction)
        self.assertEqual(retrieved_transaction.id, added_transaction.id)

    def test_update_transaction(self):
        """测试更新交易记录"""
        # 先添加交易
        added_transaction = self.finance_service.add_transaction(self.test_transaction)
        self.assertIsNotNone(added_transaction)

        # 更新交易
        update_data = TransactionCreate(
            date=datetime(2025, 1, 1, 10, 0, 0),
            amount=1200.0,
            type='income',
            category='工资',
            description='月工资（调整）',
            account='银行卡'
        )
        updated_transaction = self.finance_service.update_transaction(added_transaction.id, update_data)
        self.assertIsNotNone(updated_transaction)
        self.assertEqual(updated_transaction.amount, 1200.0)

    def test_delete_transaction(self):
        """测试删除交易记录"""
        # 先添加交易
        added_transaction = self.finance_service.add_transaction(self.test_transaction)
        self.assertIsNotNone(added_transaction)

        # 删除交易
        delete_result = self.finance_service.delete_transaction(added_transaction.id)
        self.assertTrue(delete_result)

        # 验证交易已删除
        retrieved_transaction = self.finance_service.get_transaction(added_transaction.id)
        self.assertIsNone(retrieved_transaction)

    def test_get_transactions(self):
        """测试获取交易记录列表"""
        # 添加多条交易
        for i in range(3):
            transaction = TransactionCreate(
                date=datetime(2025, 1, i + 1, 10, 0, 0),
                amount=100.0 * (i + 1),
                type='expense',
                category='餐饮',
                description=f'测试交易{i + 1}',
                account='银行卡'
            )
            self.finance_service.add_transaction(transaction)

        # 获取交易列表
        transactions = self.finance_service.get_transactions(limit=10)
        self.assertEqual(len(transactions), 3)

    def test_get_monthly_summary(self):
        """测试获取月度财务摘要"""
        # 添加月度交易数据
        # 收入
        self.finance_service.add_transaction(TransactionCreate(
            date=datetime(2025, 1, 1, 10, 0, 0),
            amount=5000.0,
            type='income',
            category='工资',
            account='银行卡'
        ))
        # 支出
        self.finance_service.add_transaction(TransactionCreate(
            date=datetime(2025, 1, 5, 12, 0, 0),
            amount=150.0,
            type='expense',
            category='餐饮',
            account='支付宝'
        ))
        self.finance_service.add_transaction(TransactionCreate(
            date=datetime(2025, 1, 10, 9, 0, 0),
            amount=80.0,
            type='expense',
            category='交通',
            account='微信'
        ))
        self.finance_service.add_transaction(TransactionCreate(
            date=datetime(2025, 1, 15, 18, 0, 0),
            amount=200.0,
            type='expense',
            category='购物',
            account='支付宝'
        ))

        # 获取月度摘要
        summary = self.finance_service.get_monthly_summary(2025, 1)

        # 验证摘要数据
        self.assertEqual(summary['year'], 2025)
        self.assertEqual(summary['month'], 1)
        self.assertEqual(summary['total_income'], 5000.0)
        self.assertEqual(summary['total_expense'], 430.0)
        self.assertEqual(summary['balance'], 5000.0 - 430.0)
        self.assertEqual(summary['transaction_count'], 4)
        self.assertIn('餐饮', summary['category_stats'])
        self.assertEqual(summary['category_stats']['餐饮'], 150.0)

    def test_import_csv(self):
        """测试CSV导入功能"""
        # 创建测试CSV数据
        test_data = {
            'date': ['2025-01-01', '2025-01-02', '2025-01-03'],
            'amount': ['1000', '50.5', '200'],
            'type': ['income', 'expense', 'expense'],
            'description': ['工资', '午餐', '超市购物'],
            'account': ['银行卡', '支付宝', '微信']
        }
        df = pd.DataFrame(test_data)

        # 创建临时CSV文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            df.to_csv(f, index=False)
            temp_file = f.name

        try:
            # 导入CSV
            transactions, errors = self.finance_service.import_csv(temp_file)

            # 验证导入结果
            self.assertEqual(len(transactions), 3)
            self.assertEqual(len(errors), 0)
            self.assertEqual(self.finance_service.get_transaction_count(), 3)

        finally:
            # 删除临时文件
            os.unlink(temp_file)

if __name__ == '__main__':
    unittest.main()
