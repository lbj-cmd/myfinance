import unittest
import pandas as pd
import numpy as np
from datetime import datetime
from core.etl_service import ETLServiceng


class TestETLService(unittest.TestCase):
    """测试ETL服务"""

    def setUp(self):
        """初始化测试环境"""
        self.etl_service = ETLServiceng()

    def test_clean_amount_valid(self):
        """测试清洗有效的金额字符串"""
        test_cases = [
            ("100", 100.0),
            ("100.50", 100.50),
            ("-100.50", 100.50),  # 负数应该被转换为正数
            ("¥1,000.50", 1000.50),  # 包含货币符号和千分位
            ("$2,500.75", 2500.75),  # 包含美元符号
            ("金额: 300", 300.0),  # 包含中文
        ]

        for input_val, expected in test_cases:
            with self.subTest(input_val=input_val):
                result = self.etl_service.clean_amount(input_val)
                self.assertEqual(result, expected)

    def test_clean_amount_invalid(self):
        """测试清洗无效的金额字符串"""
        test_cases = [
            "",
            "abc",
            "金额",
            None,
            np.nan
        ]

        for input_val in test_cases:
            with self.subTest(input_val=input_val):
                result = self.etl_service.clean_amount(input_val)
                self.assertIsNone(result)

    def test_clean_date_valid(self):
        """测试清洗有效的日期字符串"""
        test_cases = [
            ("2024-01-01", datetime(2024, 1, 1)),
            ("2024/01/01", datetime(2024, 1, 1)),
            ("2024.01.01", datetime(2024, 1, 1)),
            ("01-01-2024", datetime(2024, 1, 1)),
            ("01/01/2024", datetime(2024, 1, 1)),
            ("01.01.2024", datetime(2024, 1, 1)),
            ("2024-01-01 12:00:00", datetime(2024, 1, 1, 12, 0, 0)),
            ("2024-01-01 12:00", datetime(2024, 1, 1, 12, 0)),
        ]

        for input_val, expected in test_cases:
            with self.subTest(input_val=input_val):
                result = self.etl_service.clean_date(input_val)
                self.assertEqual(result, expected)

    def test_clean_date_relative(self):
        """测试清洗相对日期"""
        # 测试"今天"
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        result = self.etl_service.clean_date("今天")
        self.assertEqual(result, today)

        # 测试"昨天"
        yesterday = (datetime.now() - pd.Timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        result = self.etl_service.clean_date("昨天")
        self.assertEqual(result, yesterday)

    def test_clean_date_invalid(self):
        """测试清洗无效的日期字符串"""
        test_cases = [
            "",
            "abc",
            "2024-13-01",  # 无效的月份
            "2024-01-32",  # 无效的日期
            None,
            np.nan
        ]

        for input_val in test_cases:
            with self.subTest(input_val=input_val):
                result = self.etl_service.clean_date(input_val)
                self.assertIsNone(result)

    def test_clean_description(self):
        """测试清洗描述字段"""
        test_cases = [
            ("   午餐消费   ", "午餐消费"),  # 去除前后空格
            ("午餐\n消费", "午餐 消费"),  # 去除换行符
            ("午餐\t消费", "午餐 消费"),  # 去除制表符
            ("午餐消费！@#$%^&*()", "午餐消费！@#$%^&*()"),  # 保留常见标点
            ("午餐消费\x00", "午餐消费"),  # 去除控制字符
            ("", None),  # 空字符串返回None
            (None, None),  # None返回None
        ]

        for input_val, expected in test_cases:
            with self.subTest(input_val=input_val):
                result = self.etl_service.clean_description(input_val)
                self.assertEqual(result, expected)

    def test_auto_classify(self):
        """测试自动分类功能"""
        test_cases = [
            ("午餐消费", "餐饮"),
            ("地铁卡充值", "交通"),
            ("超市购物", "购物"),
            ("电影票", "娱乐"),
            ("医院挂号", "医疗"),
            ("学费缴纳", "教育"),
            ("房租支付", "住房"),
            ("手机话费", "通讯"),
            ("工资到账", "工资"),
            ("股票收益", "投资"),
            ("未知消费", "其他"),  # 没有匹配到关键词
        ]

        for description, expected_category in test_cases:
            with self.subTest(description=description):
                category = self.etl_service.auto_classify(description)
                self.assertEqual(category, expected_category)

    def test_auto_detect_account(self):
        """测试自动检测账户类型"""
        test_cases = [
            ("微信支付", "微信"),
            ("支付宝转账", "支付宝"),
            ("银行卡消费", "银行卡"),
            ("现金支付", "现金"),
            ("未知账户", "其他"),  # 没有匹配到关键词
        ]

        for description, expected_account in test_cases:
            with self.subTest(description=description):
                account = self.etl_service.auto_detect_account(description)
                self.assertEqual(account, expected_account)

    def test_auto_detect_transaction_type(self):
        """测试自动检测交易类型"""
        test_cases = [
            (1000.0, "工资到账", "income"),  # 工资收入
            (500.0, "股票收益", "income"),  # 投资收益
            (200.0, "退款到账", "income"),  # 退款
            (100.0, "午餐消费", "expense"),  # 餐饮支出
            (50.0, "地铁充值", "expense"),  # 交通支出
            (2000.0, "房租支付", "expense"),  # 住房支出
            (300.0, "未知消费", "expense"),  # 默认支出
        ]

        for amount, description, expected_type in test_cases:
            with self.subTest(amount=amount, description=description):
                type = self.etl_service.auto_detect_transaction_type(amount, description)
                self.assertEqual(type, expected_type)

    def test_extract_merchant(self):
        """测试从描述中提取商家名称"""
        test_cases = [
            ("麦当劳消费", "麦当劳"),
            ("星巴克咖啡付款", "星巴克咖啡"),
            ("沃尔玛超市交易", "沃尔玛超市"),
            ("*麦当劳*消费", "麦当劳"),
            ("微信支付-美团外卖", "微信支付-美团外卖"),
            ("未知消费", "未知消费"),  # 无法提取时返回描述
        ]

        for description, expected_merchant in test_cases:
            with self.subTest(description=description):
                merchant = self.etl_service.extract_merchant(description)
                self.assertEqual(merchant, expected_merchant)

    def test_clean_dataframe(self):
        """测试清洗整个DataFrame"""
        # 创建测试数据
        data = {
            '交易日期': ['2024-01-01', '2024-01-02', '2024-01-03', '无效日期'],
            '交易金额': ['¥100.50', '-200.00', '300', '无效金额'],
            '交易描述': ['午餐消费', ' 地铁充值 ', '超市购物', ''],
            '分类': ['餐饮', '交通', '购物', '其他'],
            '账户': ['微信', '支付宝', '银行卡', '现金']
        }

        df = pd.DataFrame(data)

        # 列映射
        column_mapping = {
            '交易日期': 'date',
            '交易金额': 'amount',
            '交易描述': 'description'
        }

        # 清洗数据
        cleaned_df = self.etl_service.clean_dataframe(df, column_mapping)

        # 验证结果
        self.assertEqual(len(cleaned_df), 3)  # 应该去除1行无效数据
        self.assertEqual(list(cleaned_df.columns), ['date', 'amount', 'description', 'category', 'account', 'type', 'merchant'])
        self.assertEqual(cleaned_df['amount'].tolist(), [100.50, 200.00, 300.00])  # 金额应该被正确清洗
        self.assertEqual(cleaned_df['category'].tolist(), ['餐饮', '交通', '购物'])  # 分类应该被正确自动分类
        self.assertEqual(cleaned_df['type'].tolist(), ['expense', 'expense', 'expense'])  # 类型应该被正确检测

    def test_add_custom_category_keywords(self):
        """测试添加自定义分类关键词"""
        # 添加自定义分类
        self.etl_service.add_custom_category_keywords('健身', ['健身', '健身房', '运动'])

        # 测试新分类
        self.assertEqual(self.etl_service.auto_classify('健身房消费'), '健身')
        self.assertEqual(self.etl_service.auto_classify('运动器材购买'), '健身')

    def test_add_custom_account_keywords(self):
        """测试添加自定义账户关键词"""
        # 添加自定义账户
        self.etl_service.add_custom_account_keywords('PayPal', ['PayPal', 'paypal'])

        # 测试新账户
        self.assertEqual(self.etl_service.auto_detect_account('PayPal支付'), 'PayPal')
        self.assertEqual(self.etl_service.auto_detect_account('paypal转账'), 'PayPal')

    def test_get_statistics(self):
        """测试获取数据统计信息"""
        # 创建测试数据
        data = {
            'date': [datetime(2024, 1, 1), datetime(2024, 1, 2), datetime(2024, 1, 3)],
            'amount': [100.50, 200.00, 300.00],
            'description': ['午餐消费', '地铁充值', '超市购物'],
            'category': ['餐饮', '交通', '购物'],
            'type': ['expense', 'expense', 'expense'],
            'account': ['微信', '支付宝', '银行卡'],
            'merchant': ['麦当劳', '地铁', '沃尔玛']
        }

        df = pd.DataFrame(data)

        # 获取统计信息
        stats = self.etl_service.get_statistics(df)

        # 验证结果
        self.assertEqual(stats['total_transactions'], 3)
        self.assertEqual(stats['total_income'], 0.0)
        self.assertEqual(stats['total_expense'], 600.50)
        self.assertEqual(stats['balance'], -600.50)
        self.assertEqual(len(stats['category_stats']), 3)
        self.assertEqual(len(stats['account_stats']), 3)
        self.assertEqual(len(stats['daily_stats']), 3)


if __name__ == '__main__':
    unittest.main()