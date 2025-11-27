import unittest
import os
import tempfile
import pandas as pd
from datetime import datetime
from core.services.import_service import TransactionImportService


class TestImportService(unittest.TestCase):
    """测试交易数据导入服务"""
    
    def setUp(self):
        """测试前准备"""
        self.import_service = TransactionImportService()
        
        # 创建测试CSV文件
        self.test_data = {
            'date': ['2023-01-15', '2023-01-16', '2023-01-17'],
            'description': ['午餐', '地铁费', '工资'],
            'amount': ['35.50', '4.00', '8000'],
            'account': ['银行卡', '地铁卡', '工资卡'],
            'category': ['餐饮', '交通', '工资'],
            'type': ['expense', 'expense', 'income']
        }
        
        self.df = pd.DataFrame(self.test_data)
        
        # 创建临时CSV文件
        self.temp_csv = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8')
        self.df.to_csv(self.temp_csv.name, index=False)
        self.temp_csv.close()
    
    def tearDown(self):
        """测试后清理"""
        # 删除临时文件
        if os.path.exists(self.temp_csv.name):
            os.unlink(self.temp_csv.name)
    
    def test_import_valid_csv(self):
        """测试导入有效的CSV文件"""
        transactions, errors = self.import_service.import_csv(
            file_path=self.temp_csv.name,
            date_column='date',
            description_column='description',
            amount_column='amount',
            category_column='category',
            type_column='type',
            account_column='account'
        )
        
        # 验证结果
        self.assertEqual(len(transactions), 3)
        self.assertEqual(len(errors), 0)
        
        # 验证第一个交易
        self.assertEqual(transactions[0].date, datetime(2023, 1, 15))
        self.assertEqual(transactions[0].description, '午餐')
        self.assertEqual(transactions[0].amount, 35.50)
        self.assertEqual(transactions[0].category, '餐饮')
        self.assertEqual(transactions[0].type, 'expense')
        self.assertEqual(transactions[0].account, '银行卡')
        
        # 验证第三个交易（工资收入）
        self.assertEqual(transactions[2].date, datetime(2023, 1, 17))
        self.assertEqual(transactions[2].description, '工资')
        self.assertEqual(transactions[2].amount, 8000.00)
        self.assertEqual(transactions[2].category, '工资')
        self.assertEqual(transactions[2].type, 'income')
    
    def test_auto_categorization(self):
        """测试自动分类功能"""
        # 创建没有分类的测试数据
        test_data_no_category = {
            'date': ['2023-01-15', '2023-01-16', '2023-01-18'],
            'description': ['美团外卖', '滴滴打车', '星巴克咖啡'],
            'amount': ['45.00', '28.50', '32.00'],
            'account': ['微信', '支付宝', '银行卡']
        }
        
        df_no_category = pd.DataFrame(test_data_no_category)
        temp_csv_no_category = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8')
        df_no_category.to_csv(temp_csv_no_category.name, index=False)
        temp_csv_no_category.close()
        
        try:
            transactions, errors = self.import_service.import_csv(
                file_path=temp_csv_no_category.name,
                date_column='date',
                description_column='description',
                amount_column='amount',
                account_column='account'
            )
            
            self.assertEqual(len(transactions), 3)
            self.assertEqual(len(errors), 0)
            
            # 验证自动分类结果
            self.assertEqual(transactions[0].category, '餐饮')  # 美团外卖 -> 餐饮
            self.assertEqual(transactions[1].category, '交通')  # 滴滴打车 -> 交通
            self.assertEqual(transactions[2].category, '餐饮')  # 星巴克 -> 餐饮
            
        finally:
            if os.path.exists(temp_csv_no_category.name):
                os.unlink(temp_csv_no_category.name)
    
    def test_data_cleaning(self):
        """测试数据清洗功能"""
        # 创建包含脏数据的测试数据
        dirty_data = {
            'date': ['2023-01-15', '2023/01/16', '无效日期'],
            'description': [' 午餐 ', '地铁费\t', ''],
            'amount': ['35.50', '4元', 'abc'],
            'account': ['银行卡', ' ', '支付宝']
        }
        
        df_dirty = pd.DataFrame(dirty_data)
        temp_csv_dirty = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8')
        df_dirty.to_csv(temp_csv_dirty.name, index=False)
        temp_csv_dirty.close()
        
        try:
            transactions, errors = self.import_service.import_csv(
                file_path=temp_csv_dirty.name,
                date_column='date',
                description_column='description',
                amount_column='amount',
                account_column='account'
            )
            
            # 应该有2个有效交易，1个无效交易
            self.assertEqual(len(transactions), 2)
            self.assertEqual(len(errors), 2)  # 无效日期、无效金额各一个错误
            
            # 验证清洗后的数据
            self.assertEqual(transactions[0].description, '午餐')  # 去除了多余空格
            self.assertEqual(transactions[0].amount, 35.50)
            self.assertEqual(transactions[1].date, datetime(2023, 1, 16))  # 不同日期格式转换
            self.assertEqual(transactions[1].amount, 4.00)  # 去除了"元"字
            self.assertEqual(transactions[1].account, '支付宝')  # 第二个交易的账户是支付宝
            
        finally:
            if os.path.exists(temp_csv_dirty.name):
                os.unlink(temp_csv_dirty.name)
    
    def test_import_stats(self):
        """测试导入统计信息"""
        self.import_service.import_csv(
            file_path=self.temp_csv.name,
            date_column='date',
            description_column='description',
            amount_column='amount',
            category_column='category',
            type_column='type',
            account_column='account'
        )
        
        stats = self.import_service.get_stats()
        
        self.assertEqual(stats['total_records'], 3)
        self.assertEqual(stats['valid_records'], 3)
        self.assertEqual(stats['invalid_records'], 0)
        self.assertEqual(stats['auto_categorized'], 0)  # 因为提供了分类
        self.assertEqual(stats['manual_categorized'], 3)


if __name__ == '__main__':
    unittest.main()
