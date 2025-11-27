import unittest
import os
import tempfile
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.data_service import DataService, TransactionDB, Base
from core.models import TransactionCreate


class TestDataService(unittest.TestCase):
    """测试数据服务"""

    def setUp(self):
        """初始化测试环境，创建临时数据库"""
        # 创建临时文件作为数据库
        self.db_fd, self.db_path = tempfile.mkstemp()
        # 创建数据库引擎
        self.engine = create_engine(f'sqlite:///{self.db_path}', connect_args={'check_same_thread': False})
        # 创建会话工厂
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        # 创建数据库表
        Base.metadata.create_all(bind=self.engine)
        # 创建数据服务实例
        self.db = self.SessionLocal()
        self.data_service = DataService(self.db)

        # 创建测试数据
        self.test_transactions = [
            {
                "date": datetime(2024, 1, 1),
                "amount": 100.50,
                "description": "午餐消费",
                "category": "餐饮",
                "type": "expense",
                "account": "微信支付",
                "merchant": "麦当劳"
            },
            {
                "date": datetime(2024, 1, 2),
                "amount": 200.00,
                "description": "地铁充值",
                "category": "交通",
                "type": "expense",
                "account": "支付宝",
                "merchant": "地铁"
            },
            {
                "date": datetime(2024, 1, 3),
                "amount": 3000.00,
                "description": "工资到账",
                "category": "工资",
                "type": "income",
                "account": "银行卡",
                "merchant": "公司"
            },
            {
                "date": datetime(2024, 1, 4),
                "amount": 500.00,
                "description": "超市购物",
                "category": "购物",
                "type": "expense",
                "account": "微信支付",
                "merchant": "沃尔玛"
            },
            {
                "date": datetime(2024, 1, 5),
                "amount": 150.00,
                "description": "电影票",
                "category": "娱乐",
                "type": "expense",
                "account": "支付宝",
                "merchant": "电影院"
            }
        ]

        # 插入测试数据
        for transaction_data in self.test_transactions:
            transaction = TransactionDB(**transaction_data)
            self.db.add(transaction)
        self.db.commit()

    def tearDown(self):
        """清理测试环境"""
        self.db.close()
        os.close(self.db_fd)
        # Windows文件锁定问题处理
        try:
            os.unlink(self.db_path)
        except PermissionError:
            # 如果文件被锁定，跳过删除操作
            pass

    def test_create_transaction(self):
        """测试创建交易记录"""
        transaction_data = {
            "date": datetime(2024, 1, 6),
            "amount": 80.00,
            "description": "晚餐消费",
            "category": "餐饮",
            "type": "expense",
            "account": "微信支付",
            "merchant": "肯德基"
        }

        transaction = self.data_service.create_transaction(transaction_data)

        self.assertIsNotNone(transaction.id)
        self.assertEqual(transaction.amount, 80.00)
        self.assertEqual(transaction.category, "餐饮")

    def test_create_transactions_bulk(self):
        """测试批量创建交易记录"""
        transactions_data = [
            {
                "date": datetime(2024, 1, 6),
                "amount": 80.00,
                "description": "晚餐消费",
                "category": "餐饮",
                "type": "expense",
                "account": "微信支付",
                "merchant": "肯德基"
            },
            {
                "date": datetime(2024, 1, 7),
                "amount": 120.00,
                "description": "打车回家",
                "category": "交通",
                "type": "expense",
                "account": "支付宝",
                "merchant": "滴滴"
            }
        ]

        transactions = self.data_service.create_transactions_bulk(transactions_data)

        self.assertEqual(len(transactions), 2)
        self.assertEqual(transactions[0].amount, 80.00)
        self.assertEqual(transactions[1].amount, 120.00)

    def test_get_transaction_by_id(self):
        """测试根据ID获取交易记录"""
        # 获取第一个测试交易记录
        transaction = self.data_service.get_transaction_by_id(1)

        self.assertIsNotNone(transaction)
        self.assertEqual(transaction.id, 1)
        self.assertEqual(transaction.description, "午餐消费")

        # 获取不存在的交易记录
        transaction = self.data_service.get_transaction_by_id(999)
        self.assertIsNone(transaction)

    def test_get_transactions_with_filters(self):
        """测试带筛选条件的交易记录查询"""
        # 测试按日期范围查询
        start_date = datetime(2024, 1, 2)
        end_date = datetime(2024, 1, 4)
        transactions, total = self.data_service.get_transactions(start_date=start_date, end_date=end_date)

        self.assertEqual(total, 3)
        self.assertEqual(len(transactions), 3)
        self.assertEqual(transactions[0].description, "超市购物")  # 按日期降序排列

        # 测试按金额范围查询
        transactions, total = self.data_service.get_transactions(min_amount=200.00, max_amount=3000.00)
        self.assertEqual(total, 3)
        self.assertEqual(transactions[0].description, "超市购物")

        # 测试按分类查询
        transactions, total = self.data_service.get_transactions(category="餐饮")
        self.assertEqual(total, 1)
        self.assertEqual(transactions[0].description, "午餐消费")

        # 测试按类型查询
        transactions, total = self.data_service.get_transactions(type="income")
        self.assertEqual(total, 1)
        self.assertEqual(transactions[0].description, "工资到账")

        # 测试按描述包含关键词查询
        transactions, total = self.data_service.get_transactions(description_contains="消费")
        self.assertEqual(total, 1)
        self.assertEqual(transactions[0].description, "午餐消费")

        # 测试分页查询
        transactions, total = self.data_service.get_transactions(page=1, page_size=2)
        self.assertEqual(total, 5)
        self.assertEqual(len(transactions), 2)
        self.assertEqual(transactions[0].description, "电影票")

    def test_update_transaction(self):
        """测试更新交易记录"""
        update_data = {
            "amount": 150.00,
            "description": "更新后的午餐消费",
            "notes": "这是一个备注"
        }

        transaction = self.data_service.update_transaction(1, update_data)

        self.assertIsNotNone(transaction)
        self.assertEqual(transaction.amount, 150.00)
        self.assertEqual(transaction.description, "更新后的午餐消费")
        self.assertEqual(transaction.notes, "这是一个备注")

        # 更新不存在的交易记录
        transaction = self.data_service.update_transaction(999, update_data)
        self.assertIsNone(transaction)

    def test_delete_transaction(self):
        """测试删除交易记录"""
        # 删除存在的交易记录
        result = self.data_service.delete_transaction(1)
        self.assertTrue(result)

        # 验证交易记录已删除
        transaction = self.data_service.get_transaction_by_id(1)
        self.assertIsNone(transaction)

        # 删除不存在的交易记录
        result = self.data_service.delete_transaction(999)
        self.assertFalse(result)

    def test_get_categories(self):
        """测试获取所有分类"""
        categories = self.data_service.get_categories()
        self.assertEqual(len(categories), 5)
        self.assertIn("餐饮", categories)
        self.assertIn("交通", categories)
        self.assertIn("工资", categories)
        self.assertIn("购物", categories)
        self.assertIn("娱乐", categories)

    def test_get_accounts(self):
        """测试获取所有账户"""
        accounts = self.data_service.get_accounts()
        self.assertEqual(len(accounts), 3)
        self.assertIn("微信支付", accounts)
        self.assertIn("支付宝", accounts)
        self.assertIn("银行卡", accounts)

    def test_get_merchants(self):
        """测试获取所有商家"""
        merchants = self.data_service.get_merchants()
        self.assertEqual(len(merchants), 5)
        self.assertIn("麦当劳", merchants)
        self.assertIn("地铁", merchants)
        self.assertIn("公司", merchants)
        self.assertIn("沃尔玛", merchants)
        self.assertIn("电影院", merchants)

    def test_get_statistics(self):
        """测试获取统计信息"""
        stats = self.data_service.get_statistics()

        self.assertEqual(stats['total_transactions'], 5)
        self.assertEqual(stats['total_income'], 3000.00)
        self.assertEqual(stats['total_expense'], 950.50)
        self.assertEqual(stats['balance'], 2049.50)
        self.assertEqual(len(stats['category_stats']), 5)
        self.assertEqual(len(stats['account_stats']), 3)
        self.assertEqual(len(stats['daily_stats']), 5)
        self.assertEqual(len(stats['monthly_stats']), 1)

        # 测试按日期范围统计
        start_date = datetime(2024, 1, 2)
        end_date = datetime(2024, 1, 4)
        stats = self.data_service.get_statistics(start_date=start_date, end_date=end_date)

        self.assertEqual(stats['total_transactions'], 3)
        self.assertEqual(stats['total_income'], 3000.00)
        self.assertEqual(stats['total_expense'], 700.00)

    def test_get_monthly_trend(self):
        """测试获取月度趋势数据"""
        trend = self.data_service.get_monthly_trend(2024)

        self.assertEqual(trend['year'], 2024)
        self.assertEqual(len(trend['monthly_data']), 12)
        self.assertEqual(trend['monthly_data'][0]['month'], 1)
        self.assertEqual(trend['monthly_data'][0]['income'], 3000.00)
        self.assertEqual(trend['monthly_data'][0]['expense'], 950.50)
        self.assertEqual(trend['monthly_data'][0]['balance'], 2049.50)

    def test_get_top_categories(self):
        """测试获取 top N 分类"""
        # 获取所有类型的 top 3 分类
        top_categories = self.data_service.get_top_categories(limit=3)
        self.assertEqual(len(top_categories), 3)
        self.assertEqual(top_categories[0]['category'], '工资')  # 工资金额最高
        self.assertEqual(top_categories[1]['category'], '购物')
        self.assertEqual(top_categories[2]['category'], '交通')

        # 获取支出类型的 top 3 分类
        top_expense_categories = self.data_service.get_top_categories(limit=3, type='expense')
        self.assertEqual(len(top_expense_categories), 3)  # 应该返回3个分类
        self.assertEqual(top_expense_categories[0]['category'], '购物')
        self.assertEqual(top_expense_categories[1]['category'], '交通')
        self.assertEqual(top_expense_categories[2]['category'], '娱乐')

    def test_export_to_csv(self):
        """测试导出交易数据到CSV文件"""
        # 创建临时文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            csv_path = f.name

        try:
            # 导出数据
            result = self.data_service.export_to_csv(csv_path, type='expense')
            self.assertTrue(result)

            # 验证文件存在并包含数据
            import pandas as pd
            df = pd.read_csv(csv_path)
            self.assertEqual(len(df), 4)  # 应该有4条支出记录
            self.assertIn('date', df.columns)
            self.assertIn('amount', df.columns)
            self.assertIn('description', df.columns)
            self.assertIn('category', df.columns)
            self.assertIn('type', df.columns)
            self.assertEqual(df['type'].unique()[0], 'expense')
        finally:
            # 清理临时文件
            os.unlink(csv_path)


if __name__ == '__main__':
    unittest.main()