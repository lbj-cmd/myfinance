import unittest
from datetime import datetime
from pydantic import ValidationError
from core.models.transaction import Transaction, TransactionCreate, TransactionUpdate, TransactionFilter


class TestTransactionModels(unittest.TestCase):
    """测试交易数据模型"""
    
    def test_transaction_creation(self):
        """测试创建Transaction对象"""
        transaction_data = {
            "id": 1,
            "date": datetime(2023, 1, 15),
            "description": "午餐",
            "amount": 35.50,
            "category": "餐饮",
            "type": "expense",
            "account": "银行卡",
            "payee": "公司附近餐厅"
        }
        
        transaction = Transaction(**transaction_data)
        
        self.assertEqual(transaction.id, 1)
        self.assertEqual(transaction.date, datetime(2023, 1, 15))
        self.assertEqual(transaction.description, "午餐")
        self.assertEqual(transaction.amount, 35.50)
        self.assertEqual(transaction.category, "餐饮")
        self.assertEqual(transaction.type, "expense")
        self.assertEqual(transaction.account, "银行卡")
        self.assertEqual(transaction.payee, "公司附近餐厅")
    
    def test_transaction_amount_validation(self):
        """测试金额验证"""
        # 测试无效金额（负数）
        with self.assertRaises(ValidationError):
            TransactionCreate(
                date=datetime(2023, 1, 15),
                description="午餐",
                amount=-35.50,
                category="餐饮",
                type="expense",
                account="银行卡"
            )
        
        # 测试无效金额（零）
        with self.assertRaises(ValidationError):
            TransactionCreate(
                date=datetime(2023, 1, 15),
                description="午餐",
                amount=0,
                category="餐饮",
                type="expense",
                account="银行卡"
            )
        
        # 测试金额自动保留两位小数
        transaction = TransactionCreate(
            date=datetime(2023, 1, 15),
            description="午餐",
            amount=35.505,
            category="餐饮",
            type="expense",
            account="银行卡"
        )
        self.assertEqual(transaction.amount, 35.51)  # 保留两位小数（四舍五入）
    
    def test_transaction_type_validation(self):
        """测试交易类型验证"""
        # 测试无效类型
        with self.assertRaises(ValidationError):
            TransactionCreate(
                date=datetime(2023, 1, 15),
                description="午餐",
                amount=35.50,
                category="餐饮",
                type="invalid_type",  # 无效类型
                account="银行卡"
            )
        
        # 测试有效类型
        for valid_type in ["income", "expense", "transfer"]:
            transaction = TransactionCreate(
                date=datetime(2023, 1, 15),
                description="测试",
                amount=100.00,
                category="其他收入",
                type=valid_type,
                account="银行卡"
            )
            self.assertEqual(transaction.type, valid_type)
    
    def test_transaction_filter_validation(self):
        """测试交易筛选器验证"""
        # 测试日期范围验证（结束日期早于开始日期）
        with self.assertRaises(ValidationError):
            TransactionFilter(
                start_date=datetime(2023, 1, 20),
                end_date=datetime(2023, 1, 10)  # 结束日期早于开始日期
            )
        
        # 测试金额范围验证（最大金额小于最小金额）
        with self.assertRaises(ValidationError):
            TransactionFilter(
                min_amount=100,
                max_amount=50  # 最大金额小于最小金额
            )
        
        # 测试有效筛选器
        filter = TransactionFilter(
            start_date=datetime(2023, 1, 1),
            end_date=datetime(2023, 1, 31),
            category="餐饮",
            type="expense",
            min_amount=10,
            max_amount=100
        )
        
        self.assertEqual(filter.start_date, datetime(2023, 1, 1))
        self.assertEqual(filter.end_date, datetime(2023, 1, 31))
        self.assertEqual(filter.category, "餐饮")
        self.assertEqual(filter.type, "expense")
        self.assertEqual(filter.min_amount, 10)
        self.assertEqual(filter.max_amount, 100)
    
    def test_transaction_update_validation(self):
        """测试交易更新模型验证"""
        # 测试部分更新
        update_data = TransactionUpdate(
            amount=40.00,
            payee="更新后的备注"
        )
        
        self.assertEqual(update_data.amount, 40.00)
        self.assertEqual(update_data.payee, "更新后的备注")
        self.assertIsNone(update_data.date)
        self.assertIsNone(update_data.description)
        
        # 测试无效更新数据
        with self.assertRaises(ValidationError):
            TransactionUpdate(
                amount=-10.00  # 无效金额
            )


if __name__ == '__main__':
    unittest.main()
