import unittest
import pandas as pd
from datetime import datetime
import tempfile
import os
from core.etl_service import ETLServices
from core.models import Transaction

class TestETLServices(unittest.TestCase):
    """测试ETL服务"""

    def setUp(self):
        """测试前的准备工作"""
        self.etl_service = ETLServices()
        # 创建测试CSV数据
        self.test_data = {
            'date': ['2025-01-01', '2025-01-02', '2025-01-03'],
            'amount': ['1000', '50.5', '200'],
            'type': ['income', 'expense', 'expense'],
            'description': ['工资', '午餐', '超市购物'],
            'account': ['银行卡', '支付宝', '微信']
        }
        self.df = pd.DataFrame(self.test_data)

    def test_clean_csv_data(self):
        """测试CSV数据清洗功能"""
        # 创建临时CSV文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            self.df.to_csv(f, index=False)
            temp_file = f.name

        try:
            # 清洗数据
            cleaned_df = self.etl_service.clean_csv_data(temp_file)

            # 验证清洗结果
            self.assertEqual(len(cleaned_df), 3)
            self.assertIn('date', cleaned_df.columns)
            self.assertIn('amount', cleaned_df.columns)
            self.assertIn('type', cleaned_df.columns)
            self.assertIn('description', cleaned_df.columns)
            self.assertIn('account', cleaned_df.columns)

            # 验证数据类型
            self.assertTrue(pd.api.types.is_datetime64_any_dtype(cleaned_df['date']))
            self.assertTrue(pd.api.types.is_float_dtype(cleaned_df['amount']))

        finally:
            # 删除临时文件
            os.unlink(temp_file)

    def test_auto_classify_transactions(self):
        """测试自动分类功能"""
        # 添加类型列
        self.df['type'] = ['income', 'expense', 'expense']

        # 分类交易
        classified_df = self.etl_service.auto_classify_transactions(self.df)

        # 验证分类结果
        self.assertIn('category', classified_df.columns)
        self.assertEqual(classified_df['category'][0], '工资')  # 工资
        self.assertEqual(classified_df['category'][1], '餐饮')  # 午餐
        self.assertEqual(classified_df['category'][2], '购物')  # 超市购物

    def test_import_csv(self):
        """测试CSV导入功能"""
        # 创建临时CSV文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            self.df.to_csv(f, index=False)
            temp_file = f.name

        try:
            # 导入CSV
            transactions, errors = self.etl_service.import_csv(temp_file)

            # 验证导入结果
            self.assertEqual(len(transactions), 3)
            self.assertEqual(len(errors), 0)
            self.assertIsInstance(transactions[0], Transaction)
            self.assertEqual(transactions[0].amount, 1000.0)
            self.assertEqual(transactions[1].category, '餐饮')

        finally:
            # 删除临时文件
            os.unlink(temp_file)

    def test_import_csv_with_dirty_data(self):
        """测试导入包含脏数据的CSV文件"""
        # 创建包含脏数据的测试数据
        dirty_data = {
            'date': ['2025-01-01', 'invalid_date', '2025-01-03'],
            'amount': ['1000', 'abc', '-50'],
            'type': ['income', 'expense', 'expense'],
            'description': ['工资', '午餐', '超市购物'],
            'account': ['银行卡', '', '微信']
        }
        dirty_df = pd.DataFrame(dirty_data)

        # 创建临时CSV文件
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            dirty_df.to_csv(f, index=False)
            temp_file = f.name

        try:
            # 导入CSV
            transactions, errors = self.etl_service.import_csv(temp_file)

            # 验证导入结果（应该只有1条有效数据）
            self.assertEqual(len(transactions), 1)
            self.assertGreater(len(errors), 0)
            self.assertEqual(transactions[0].amount, 1000.0)

        finally:
            # 删除临时文件
            os.unlink(temp_file)

if __name__ == '__main__':
    unittest.main()
