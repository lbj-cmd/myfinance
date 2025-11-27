import unittest
import os
import tempfile
import pandas as pd
from datetime import datetime, timedelta
from core.services.transaction_service import TransactionService
from core.models.transaction import TransactionCreate, TransactionUpdate, TransactionFilter


class TestTransactionService(unittest.TestCase):
    """测试交易业务服务"""
    
    def setUp(self):
        """测试前准备"""
        # 创建临时数据库文件
        self.temp_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        self.db_path = self.temp_db.name
        self.temp_db.close()
        
        # 初始化服务
        self.service = TransactionService(self.db_path)
        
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
            inserted = self.service.create_transaction(tx)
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
        
        created = self.service.create_transaction(new_transaction)
        
        self.assertIsNotNone(created.id)
        self.assertEqual(created.description, '晚餐')
        self.assertEqual(created.amount, 65.80)
    
    def test_get_transaction(self):
        """测试获取交易"""
        tx_id = self.inserted_transactions[0].id
        retrieved = self.service.get_transaction(tx_id)
        
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.id, tx_id)
        self.assertEqual(retrieved.description, '午餐')
        
        # 获取不存在的交易
        non_existent = self.service.get_transaction(9999)
        self.assertIsNone(non_existent)
    
    def test_update_transaction(self):
        """测试更新交易"""
        tx_id = self.inserted_transactions[0].id
        update_data = TransactionUpdate(
            amount=40.00,
            notes='更新后的午餐费用'
        )
        
        updated = self.service.update_transaction(tx_id, update_data)
        
        self.assertIsNotNone(updated)
        self.assertEqual(updated.amount, 40.00)
        self.assertEqual(updated.notes, '更新后的午餐费用')
    
    def test_delete_transaction(self):
        """测试删除交易"""
        tx_id = self.inserted_transactions[0].id
        
        # 删除交易
        deleted = self.service.delete_transaction(tx_id)
        self.assertTrue(deleted)
        
        # 验证交易已删除
        retrieved = self.service.get_transaction(tx_id)
        self.assertIsNone(retrieved)
    
    def test_get_transactions_with_filters(self):
        """测试带筛选条件获取交易"""
        # 测试按类型和金额范围筛选
        filter = TransactionFilter(
            type='expense',
            min_amount=10,
            max_amount=200
        )
        
        transactions, total = self.service.get_transactions(filter)
        
        self.assertEqual(total, 2)  # 午餐和超市购物
        for tx in transactions:
            self.assertEqual(tx.type, 'expense')
            self.assertGreaterEqual(tx.amount, 10)
            self.assertLessEqual(tx.amount, 200)
    
    def test_get_transaction_summary(self):
        """测试获取交易汇总"""
        summary = self.service.get_transaction_summary()
        
        self.assertEqual(summary['total_income'], 8000.00)
        self.assertEqual(summary['total_expense'], 35.50 + 4.00 + 128.75)  # 168.25
        self.assertEqual(summary['net_income'], 8000.00 - 168.25)  # 7831.75
        self.assertEqual(summary['total_transactions'], 4)
    
    def test_get_daily_summary(self):
        """测试获取每日汇总"""
        start_date = datetime(2023, 1, 15)
        end_date = datetime(2023, 1, 18)
        
        daily_summary = self.service.get_daily_summary(start_date, end_date)
        
        self.assertEqual(len(daily_summary), 4)  # 4天数据
        
        # 验证特定日期的汇总
        date_15th = next(item for item in daily_summary if item['date'] == '2023-01-15')
        self.assertEqual(date_15th['total_expense'], 35.50)
        self.assertEqual(date_15th['total_income'], 0.00)
        self.assertEqual(date_15th['transaction_count'], 1)
        
        date_17th = next(item for item in daily_summary if item['date'] == '2023-01-17')
        self.assertEqual(date_17th['total_income'], 8000.00)
        self.assertEqual(date_17th['total_expense'], 0.00)
    
    def test_get_monthly_summary(self):
        """测试获取月度汇总"""
        monthly_summary = self.service.get_monthly_summary(2023)
        
        self.assertEqual(len(monthly_summary), 1)  # 只有1月份的数据
        
        january = monthly_summary[0]
        self.assertEqual(january['month'], '2023-01')
        self.assertEqual(january['total_income'], 8000.00)
        self.assertEqual(january['total_expense'], 168.25)
        self.assertEqual(january['transaction_count'], 4)
    
    def test_get_top_categories(self):
        """测试获取支出最多的分类"""
        top_categories = self.service.get_top_categories(period='month', limit=3)
        
        self.assertEqual(len(top_categories), 3)
        
        # 验证排序（购物 > 餐饮 > 交通）
        self.assertEqual(top_categories[0]['category'], '购物')
        self.assertEqual(top_categories[0]['total_amount'], 128.75)
        
        self.assertEqual(top_categories[1]['category'], '餐饮')
        self.assertEqual(top_categories[1]['total_amount'], 35.50)
        
        self.assertEqual(top_categories[2]['category'], '交通')
        self.assertEqual(top_categories[2]['total_amount'], 4.00)
    
    def test_import_transactions_from_csv(self):
        """测试从CSV导入交易"""
        # 创建测试CSV文件
        test_data = {
            'date': ['2023-01-20', '2023-01-21'],
            'description': ['早餐', '电费'],
            'amount': ['12.50', '85.30'],
            'account': ['微信', '银行卡']
        }
        
        df = pd.DataFrame(test_data)
        temp_csv = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8')
        df.to_csv(temp_csv.name, index=False)
        temp_csv.close()
        
        try:
            # 导入CSV
            result = self.service.import_transactions_from_csv(
                file_path=temp_csv.name,
                date_column='date',
                description_column='description',
                amount_column='amount',
                account_column='account'
            )
            
            self.assertTrue(result['success'])
            self.assertEqual(result['total_records'], 2)
            self.assertEqual(result['imported_records'], 2)
            self.assertEqual(result['failed_records'], 0)
            self.assertEqual(result['auto_categorized'], 2)
            
            # 验证分类结果
            self.assertEqual(result['imported_transactions'][0].category, '餐饮')  # 早餐 -> 餐饮
            self.assertEqual(result['imported_transactions'][1].category, '住房')  # 电费 -> 住房
            
            # 验证总数
            all_transactions, total = self.service.get_all_transactions()
            self.assertEqual(total, 6)  # 原来4笔 + 导入2笔
            
        finally:
            if os.path.exists(temp_csv.name):
                os.unlink(temp_csv.name)


if __name__ == '__main__':
    unittest.main()
