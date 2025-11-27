import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Tuple
from .models import Transaction, TransactionType, Category
import re

# 关键词分类映射
CATEGORY_KEYWORDS: Dict[Category, List[str]] = {
    # 收入类
    '工资': ['工资', 'salary', 'Salary', 'SALARY'],
    '奖金': ['奖金', 'bonus', 'Bonus', 'BONUS', '绩效', '提成'],
    '投资收益': ['股息', '分红', '利息', '投资', '收益', 'return', 'Return'],
    '兼职': ['兼职', 'part-time', 'Part-time', 'PART-TIME', '副业'],
    '其他收入': ['收入', '进账', 'received', 'Received'],
    # 支出类
    '餐饮': ['餐饮', '吃饭', '午餐', '晚餐', '早餐', '外卖', '餐厅', '饭店', 'food', 'Food'],
    '交通': ['交通', '地铁', '公交', '出租车', '打车', '加油', '油费', 'car', 'Car', 'traffic'],
    '购物': ['购物', '淘宝', '京东', '天猫', '超市', '商场', '买东西', 'shopping', 'Shopping'],
    '娱乐': ['娱乐', '电影', '音乐', '游戏', '旅游', '度假', '娱乐', 'entertainment', 'Entertainment'],
    '医疗': ['医疗', '医院', '诊所', '药品', '看病', 'medical', 'Medical'],
    '教育': ['教育', '学费', '培训', '课程', '学习', 'education', 'Education'],
    '住房': ['房租', '房贷', '住房', 'rent', 'Rent', 'mortgage', 'Mortgage'],
    '水电费': ['水费', '电费', '水电', 'utility', 'Utility'],
    '通讯费': ['话费', '手机费', '宽带', '通讯', 'communication', 'Communication'],
    '其他支出': ['支出', '消费', '花费', 'expense', 'Expense'],
    # 转账类
    '转入': ['转入', 'transfer in', 'Transfer In'],
    '转出': ['转出', 'transfer out', 'Transfer Out']
}

class ETLServices:
    """ETL服务类，处理数据导入、清洗和转换"""

    @staticmethod
    def clean_csv_data(file_path: str) -> pd.DataFrame:
        """
        清洗CSV文件中的脏数据
        :param file_path: CSV文件路径
        :return: 清洗后的DataFrame
        """
        # 读取CSV文件
        df = pd.read_csv(file_path)

        # 1. 处理缺失值
        # 删除关键列（日期、金额）缺失的行
        df = df.dropna(subset=['date', 'amount'])

        # 2. 标准化列名
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

        # 3. 清洗日期列
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        # 删除日期无效的行
        df = df.dropna(subset=['date'])

        # 4. 清洗金额列
        # 移除金额中的非数字字符（如¥, $, 逗号等）
        df['amount'] = df['amount'].astype(str).str.replace(r'[^\d.-]', '', regex=True)
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        # 删除金额无效或非正数的行
        df = df.dropna(subset=['amount'])
        df = df[df['amount'] > 0]

        # 5. 清洗描述列
        if 'description' in df.columns:
            df['description'] = df['description'].fillna('').astype(str).str.strip()
        else:
            df['description'] = ''

        # 6. 清洗账户列
        if 'account' in df.columns:
            df['account'] = df['account'].fillna('').astype(str).str.strip()
            # 删除账户为空的行
            df = df[df['account'] != '']
        else:
            # 如果没有账户列，默认设置为'默认账户'
            df['account'] = '默认账户'

        # 7. 处理交易类型
        if 'type' in df.columns:
            df['type'] = df['type'].astype(str).str.strip().str.lower()
            # 只保留有效的交易类型
            df = df[df['type'].isin(['income', 'expense', 'transfer'])]
        else:
            # 如果没有类型列，根据金额符号判断（正数为收入，负数为支出，但我们已经确保金额为正）
            # 这里默认设置为expense，用户可以后续修改
            df['type'] = 'expense'

        # 8. 重置索引
        df = df.reset_index(drop=True)

        return df

    @staticmethod
    def auto_classify_transactions(df: pd.DataFrame) -> pd.DataFrame:
        """
        基于关键词自动分类交易
        :param df: 清洗后的DataFrame
        :return: 带有分类的DataFrame
        """
        def classify_row(row: pd.Series) -> str:
            """对单行交易进行分类"""
            description = row.get('description', '').lower()
            transaction_type = row.get('type', 'expense')

            # 根据交易类型筛选可能的分类
            if transaction_type == 'income':
                possible_categories = ['工资', '奖金', '投资收益', '兼职', '其他收入']
            elif transaction_type == 'expense':
                possible_categories = ['餐饮', '交通', '购物', '娱乐', '医疗', '教育', '住房', '水电费', '通讯费', '其他支出']
            else:  # transfer
                possible_categories = ['转入', '转出']

            # 匹配关键词
            for category in possible_categories:
                if category in CATEGORY_KEYWORDS:
                    keywords = CATEGORY_KEYWORDS[category]
                    for keyword in keywords:
                        if keyword.lower() in description:
                            return category

            # 如果没有匹配到关键词，返回默认分类
            if transaction_type == 'income':
                return '其他收入'
            elif transaction_type == 'expense':
                return '其他支出'
            else:
                return '转出' if '转出' in description.lower() else '转入'

        # 应用分类
        df['category'] = df.apply(classify_row, axis=1)

        return df

    @staticmethod
    def import_csv(file_path: str) -> Tuple[List[Transaction], List[Dict]]:
        """
        完整的CSV导入流程
        :param file_path: CSV文件路径
        :return: 成功导入的交易列表和错误信息列表
        """
        try:
            # 1. 清洗数据
            cleaned_df = ETLServices.clean_csv_data(file_path)

            # 2. 自动分类
            classified_df = ETLServices.auto_classify_transactions(cleaned_df)

            # 3. 转换为Transaction对象
            transactions = []
            errors = []

            for _, row in classified_df.iterrows():
                try:
                    transaction = Transaction(
                        date=row['date'],
                        amount=row['amount'],
                        type=row['type'],
                        category=row['category'],
                        description=row.get('description', ''),
                        account=row['account']
                    )
                    transactions.append(transaction)
                except Exception as e:
                    errors.append({
                        'row': int(_) + 1,
                        'error': str(e),
                        'data': row.to_dict()
                    })

            return transactions, errors

        except Exception as e:
            return [], [{'error': f'导入失败: {str(e)}'}]

    @staticmethod
    def export_to_csv(transactions: List[Transaction], file_path: str) -> bool:
        """
        将交易数据导出为CSV文件
        :param transactions: 交易列表
        :param file_path: 导出文件路径
        :return: 是否导出成功
        """
        try:
            # 转换为DataFrame
            data = []
            for transaction in transactions:
                data.append({
                    'id': transaction.id,
                    'date': transaction.date.strftime('%Y-%m-%d %H:%M:%S'),
                    'amount': transaction.amount,
                    'type': transaction.type,
                    'category': transaction.category,
                    'description': transaction.description,
                    'account': transaction.account,
                    'created_at': transaction.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    'updated_at': transaction.updated_at.strftime('%Y-%m-%d %H:%M:%S')
                })

            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            return True
        except Exception as e:
            print(f'导出失败: {str(e)}')
            return False
