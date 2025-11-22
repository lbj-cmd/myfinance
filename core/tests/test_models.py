import unittest
from datetime import datetime
from pydantic import ValidationError
from core.models import Transaction, TransactionCreate, TransactionUpdate, TransactionFilter


class TestTransactionModels(unittest.TestCase):
    """测试交易数据模型"""

    def test_transaction_create_valid(self):
        """测试创建有效的交易记录"""
        data = {
            "date": datetime.now(),
            "amount": 100.50,
            "description": "午餐消费",
            "category": "餐饮",
            "type": "expense",
            "account": "微信支付"
        }
        transaction = TransactionCreate(**data)
        self.assertEqual(transaction.amount, 100.50)
        self.assertEqual(transaction.category, "餐饮")
        self.assertEqual(transaction.type, "expense")

    def test_transaction_create_invalid_amount(self):
        """测试创建交易记录时金额无效的情况"""
        data = {
            "date": datetime.now(),
            "amount": -100.50,  # 金额不能为负数
            "description": "午餐消费",
            "category": "餐饮",
            "type": "expense",
            "account": "微信支付"
        }
        with self.assertRaises(ValidationError):
            TransactionCreate(**data)

    def test_transaction_create_empty_description(self):
        """测试创建交易记录时描述为空的情况"""
        data = {
            "date": datetime.now(),
            "amount": 100.50,
            "description": "",  # 描述不能为空
            "category": "餐饮",
            "type": "expense",
            "account": "微信支付"
        }
        with self.assertRaises(ValidationError):
            TransactionCreate(**data)

    def test_transaction_create_invalid_type(self):
        """测试创建交易记录时类型无效的情况"""
        data = {
            "date": datetime.now(),
            "amount": 100.50,
            "description": "午餐消费",
            "category": "餐饮",
            "type": "invalid_type",  # 类型必须是income或expense
            "account": "微信支付"
        }
        with self.assertRaises(ValidationError):
            TransactionCreate(**data)

    def test_transaction_update_valid(self):
        """测试更新有效的交易记录"""
        data = {
            "amount": 200.00,
            "description": "晚餐消费"
        }
        transaction_update = TransactionUpdate(**data)
        self.assertEqual(transaction_update.amount, 200.00)
        self.assertEqual(transaction_update.description, "晚餐消费")

    def test_transaction_filter_valid(self):
        """测试有效的交易筛选条件"""
        data = {
            "start_date": datetime(2024, 1, 1),
            "end_date": datetime(2024, 12, 31),
            "min_amount": 50.00,
            "max_amount": 500.00,
            "category": "餐饮",
            "type": "expense",
            "page": 1,
            "page_size": 20
        }
        filter = TransactionFilter(**data)
        self.assertEqual(filter.start_date, datetime(2024, 1, 1))
        self.assertEqual(filter.min_amount, 50.00)
        self.assertEqual(filter.page, 1)

    def test_transaction_filter_invalid_page(self):
        """测试交易筛选条件中页码无效的情况"""
        data = {
            "page": 0,  # 页码必须大于等于1
            "page_size": 20
        }
        with self.assertRaises(ValidationError):
            TransactionFilter(**data)

    def test_transaction_filter_invalid_page_size(self):
        """测试交易筛选条件中每页数量无效的情况"""
        data = {
            "page": 1,
            "page_size": 150  # 每页数量不能超过100
        }
        with self.assertRaises(ValidationError):
            TransactionFilter(**data)

    def test_transaction_auto_update_updated_at(self):
        """测试交易记录更新时自动更新updated_at字段"""
        data = {
            "id": 1,
            "date": datetime.now(),
            "amount": 100.50,
            "description": "午餐消费",
            "category": "餐饮",
            "type": "expense",
            "account": "微信支付"
        }
        transaction = Transaction(**data)
        initial_updated_at = transaction.updated_at

        # 模拟更新
        transaction.description = "更新后的描述"
        transaction.model_post_update({})

        self.assertNotEqual(transaction.updated_at, initial_updated_at)
        self.assertTrue(transaction.updated_at > initial_updated_at)

    def test_transaction_merchant_empty(self):
        """测试交易记录中商家名称为空的情况"""
        data = {
            "date": datetime.now(),
            "amount": 100.50,
            "description": "午餐消费",
            "category": "餐饮",
            "type": "expense",
            "account": "微信支付",
            "merchant": ""  # 空的商家名称应该被转换为None
        }
        transaction = TransactionCreate(**data)
        self.assertIsNone(transaction.merchant)

    def test_transaction_notes_empty(self):
        """测试交易记录中备注为空的情况"""
        data = {
            "date": datetime.now(),
            "amount": 100.50,
            "description": "午餐消费",
            "category": "餐饮",
            "type": "expense",
            "account": "微信支付",
            "notes": ""  # 空的备注应该被转换为None
        }
        transaction = TransactionCreate(**data)
        self.assertIsNone(transaction.notes)


if __name__ == '__main__':
    unittest.main()