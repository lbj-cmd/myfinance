import unittest
from datetime import datetime
from core.models import Transaction, TransactionCreate, TransactionType, Category
from pydantic import ValidationError

class TestTransactionModels(unittest.TestCase):
    """测试交易数据模型"""

    def test_transaction_creation(self):
        """测试创建有效的交易对象"""
        transaction = Transaction(
            date=datetime.now(),
            amount=100.50,
            type='income',
            category='工资',
            description='月工资',
            account='银行卡'
        )
        self.assertIsInstance(transaction, Transaction)
        self.assertEqual(transaction.amount, 100.50)
        self.assertEqual(transaction.type, 'income')
        self.assertEqual(transaction.category, '工资')

    def test_transaction_amount_validation(self):
        """测试金额必须为正数的校验"""
        with self.assertRaises(ValidationError):
            Transaction(
                date=datetime.now(),
                amount=0.0,
                type='income',
                category='工资',
                account='银行卡'
            )

        with self.assertRaises(ValidationError):
            Transaction(
                date=datetime.now(),
                amount=-50.0,
                type='expense',
                category='餐饮',
                account='银行卡'
            )

    def test_transaction_date_validation(self):
        """测试日期必须是过去或现在的校验"""
        future_date = datetime.now().replace(year=datetime.now().year + 1)
        with self.assertRaises(ValidationError):
            Transaction(
                date=future_date,
                amount=100.0,
                type='income',
                category='工资',
                account='银行卡'
            )

    def test_transaction_description_length(self):
        """测试描述长度不超过200字符的校验"""
        long_description = 'a' * 201
        with self.assertRaises(ValidationError):
            Transaction(
                date=datetime.now(),
                amount=100.0,
                type='income',
                category='工资',
                description=long_description,
                account='银行卡'
            )

    def test_transaction_account_not_empty(self):
        """测试账户名称不能为空的校验"""
        with self.assertRaises(ValidationError):
            Transaction(
                date=datetime.now(),
                amount=100.0,
                type='income',
                category='工资',
                account='',
                description='测试'
            )

        with self.assertRaises(ValidationError):
            Transaction(
                date=datetime.now(),
                amount=100.0,
                type='income',
                category='工资',
                account='   ',
                description='测试'
            )

    def test_transaction_create_model(self):
        """测试TransactionCreate模型"""
        create_data = TransactionCreate(
            date=datetime.now(),
            amount=200.0,
            type='expense',
            category='餐饮',
            description='午餐',
            account='支付宝'
        )
        self.assertIsInstance(create_data, TransactionCreate)
        self.assertEqual(create_data.type, 'expense')

if __name__ == '__main__':
    unittest.main()
