import unittest
import os
import tempfile
from datetime import datetime
from core.repositories.transaction_repository import TransactionRepository
from core.models.transaction import TransactionCreate, TransactionUpdate, TransactionFilter


class TestTransactionRepository(unittest.TestCase):
    """测试交易数据仓库"""
    
    def setUp(self):
        """测试前准备"""
        # 创建临时数据库文件
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()
        
        # 初始化仓库
        self.repository = TransactionRepository(self.db_path)
        
        # 创建测试交易数据
        self.test_transactions = [
            TransactionCreate(
                date=datetime(2023, 1, 15),
                description='午餐',
                amount=35.50,
                category='餐饮',
                type='expense',
                account='银行卡'
            ),
            TransactionCreate(
                date=datetime(2023, 1, 16),
                description='地铁费',
                amount=4.00,
                category='交通',
                type='expense',
                account='地铁卡'
            ),
            TransactionCreate(
                date=datetime(2023, 1, 17),
                description='工资',
                amount=8000.00,
                category='工资',
                type='income',
                account='工资卡'
            ),
            TransactionCreate(
                date=datetime(2023, 1, 18),
                description='超市购物',
                amount=128.75,
                category='购物',
                type='expense',
                account='支付宝'
            )
        ]
        
        # 插入测试数据
        self.inserted_transactions = []
        for tx in self.test_transactions:
            inserted = self.repository.create(tx)
            self.inserted_transactions.append(inserted)
    
    def tearDown(self):
        """测试后清理"""
        # 删除临时数据库文件
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)
    
    def test_create_transaction(self):
        """测试创建交易"""
        new_transaction = TransactionCreate(
            date=datetime(2023, 1, 19),
            description='晚餐',
            amount=65.80,
            category='餐饮',
            type='expense',
            account='微信'
        )
        
        created = self.repository.create(new_transaction)
        
        self.assertIsNotNone(created.id)
        self.assertEqual(created.description, '晚餐')
        self.assertEqual(created.amount, 65.80)
        self.assertEqual(created.category, '餐饮')
        self.assertEqual(created.type, 'expense')
        self.assertEqual(created.account, '微信')
    
    def test_get_transaction_by_id(self):
        """测试根据ID获取交易"""
        # 获取第一个交易
        tx_id = self.inserted_transactions[0].id
        retrieved = self.repository.get_by_id(tx_id)
        
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.id, tx_id)
        self.assertEqual(retrieved.description, '午餐')
        
        # 获取不存在的交易
        non_existent = self.repository.get_by_id(9999)
        self.assertIsNone(non_existent)
    
    def test_update_transaction(self):
        """测试更新交易"""
        tx_id = self.inserted_transactions[0].id
        update_data = TransactionUpdate(
            amount=40.00,
            notes='更新后的午餐费用'
        )
        
        updated = self.repository.update(tx_id, update_data)
        
        self.assertIsNotNone(updated)
        self.assertEqual(updated.id, tx_id)
        self.assertEqual(updated.amount, 40.00)
        self.assertEqual(updated.notes, '更新后的午餐费用')
        self.assertNotEqual(updated.created_at, updated.updated_at)  # 确保更新时间已更改
    
    def test_delete_transaction(self):
        """测试删除交易"""
        tx_id = self.inserted_transactions[0].id
        
        # 删除交易
        deleted = self.repository.delete(tx_id)
        self.assertTrue(deleted)
        
        # 验证交易已删除
        retrieved = self.repository.get_by_id(tx_id)
        self.assertIsNone(retrieved)
        
        # 删除不存在的交易
        deleted = self.repository.delete(9999)
        self.assertFalse(deleted)
    
    def test_filter_transactions(self):
        """测试筛选交易"""
        # 测试按类型筛选（支出）
        filter = TransactionFilter(type='expense')
        transactions, total = self.repository.filter(filter)
        
        self.assertEqual(total, 3)  # 有3笔支出交易
        for tx in transactions:
            self.assertEqual(tx.type, 'expense')
        
        # 测试按分类筛选（餐饮）
        filter = TransactionFilter(category='餐饮')
        transactions, total = self.repository.filter(filter)
        
        self.assertEqual(total, 1)
        self.assertEqual(transactions[0].description, '午餐')
        
        # 测试按金额范围筛选
        filter = TransactionFilter(min_amount=100, max_amount=1000)
        transactions, total = self.repository.filter(filter)
        
        self.assertEqual(total, 1)
        self.assertEqual(transactions[0].description, '超市购物')
        self.assertEqual(transactions[0].amount, 128.75)
        
        # 测试按日期范围筛选
        filter = TransactionFilter(
            start_date=datetime(2023, 1, 16),
            end_date=datetime(2023, 1, 17)
        )
        transactions, total = self.repository.filter(filter)
        
        self.assertEqual(total, 2)
        self.assertEqual(transactions[0].description, '工资')  # 按日期降序排列
        self.assertEqual(transactions[1].description, '地铁费')
    
    def test_get_summary(self):
        """测试获取汇总信息"""
        summary = self.repository.get_summary()
        
        self.assertEqual(summary['total_income'], 8000.00)
        self.assertEqual(summary['total_expense'], 35.50 + 4.00 + 128.75)  # 168.25
        self.assertEqual(summary['net_income'], 8000.00 - 168.25)  # 7831.75
        self.assertEqual(summary['total_transactions'], 4)
        
        # 验证分类统计
        category_stats = {stat['category']: stat['total_amount'] for stat in summary['category_breakdown']}
        self.assertEqual(category_stats['餐饮'], 35.50)
        self.assertEqual(category_stats['交通'], 4.00)
        self.assertEqual(category_stats['工资'], 8000.00)
        self.assertEqual(category_stats['购物'], 128.75)
    
    def test_bulk_create(self):
        """测试批量创建交易"""
        new_transactions = [
            TransactionCreate(
                date=datetime(2023, 1, 20),
                description='早餐',
                amount=12.50,
                category='餐饮',
                type='expense',
                account='微信'
            ),
            TransactionCreate(
                date=datetime(2023, 1, 21),
                description='电费',
                amount=85.30,
                category='住房',
                type='expense',
                account='银行卡'
            )
        ]
        
        bulk_inserted = self.repository.bulk_create(new_transactions)
        
        self.assertEqual(len(bulk_inserted), 2)
        self.assertEqual(bulk_inserted[0].description, '早餐')
        self.assertEqual(bulk_inserted[1].description, '电费')
        
        # 验证总数
        all_transactions, total = self.repository.get_all()
        self.assertEqual(total, 6)  # 原来4笔 + 新插入2笔


if __name__ == '__main__':
    unittest.main()
