import pandas as pd
import numpy as np
from datetime import datetime, date
from typing import List, Tuple, Optional, Dict
from .models import Transaction, TransactionCreate
import re
import logging

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 分类关键词映射表
CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    '餐饮': ['餐饮', '吃饭', '午餐', '晚餐', '早餐', '快餐', '餐厅', '饭店', '酒楼', '面馆', '火锅', '烧烤', '奶茶', '咖啡', '饮品'],
    '交通': ['交通', '地铁', '公交', '出租车', '打车', '滴滴', '共享单车', '地铁卡', '公交卡', '加油', '汽油', '柴油', '停车费', '过路费'],
    '购物': ['购物', '超市', '商场', '便利店', '淘宝', '京东', '拼多多', '网购', '电商', '服装店', '化妆品', '电子产品', '家电'],
    '娱乐': ['娱乐', '电影', '演唱会', '音乐会', 'KTV', '酒吧', '游戏', '网吧', '旅游', '景点', '门票', '度假'],
    '医疗': ['医疗', '医院', '诊所', '药店', '药品', '挂号费', '检查费', '治疗费', '手术费'],
    '教育': ['教育', '学费', '培训费', '书本费', '教材', '辅导班', '兴趣班', '学校', '幼儿园', '大学'],
    '住房': ['住房', '房租', '房贷', '水电费', '物业费', '暖气费', '燃气费', '维修费', '装修费'],
    '通讯': ['通讯', '手机费', '电话费', '宽带费', '上网费', '流量费', '手机话费'],
    '工资': ['工资', '薪水', '奖金', '提成', '绩效', '年终奖'],
    '投资': ['投资', '股票', '基金', '债券', '理财', '收益', '股息', '分红'],
    '其他': ['其他', '杂项', '未知', '未分类']
}

# 账户关键词映射表
ACCOUNT_KEYWORDS: Dict[str, List[str]] = {
    '银行卡': ['银行卡', '储蓄卡', '借记卡', '信用卡'],
    '微信': ['微信', '微信支付', 'WeChat', 'wechat'],
    '支付宝': ['支付宝', 'Alipay', 'alipay'],
    '现金': ['现金', 'Cash', 'cash'],
    '其他': ['其他', '未知']
}

class ETLServiceng:
    """数据导入服务"""

    def __init__(self):
        self.category_keywords = CATEGORY_KEYWORDS
        self.account_keywords = ACCOUNT_KEYWORDS

    def clean_amount(self, amount_str: str) -> Optional[float]:
        """清洗金额字段，去除非数字字符并转换为float"""
        if pd.isna(amount_str):
            return None

        # 去除金额中的非数字字符（保留小数点和负号）
        cleaned = re.sub(r'[^-\d.]', '', str(amount_str))

        # 处理多个小数点的情况
        if cleaned.count('.') > 1:
            cleaned = cleaned.split('.')[0] + '.' + ''.join(cleaned.split('.')[1:])

        try:
            amount = float(cleaned)
            # 确保金额为正数（支出会在类型中体现）
            return abs(amount)
        except (ValueError, TypeError):
            return None

    def clean_date(self, date_str: str) -> Optional[datetime]:
        """清洗日期字段，尝试多种日期格式转换"""
        if pd.isna(date_str):
            return None

        date_str = str(date_str).strip()

        # 尝试常见的日期格式
        date_formats = [
            '%Y-%m-%d', '%Y/%m/%d', '%Y.%m.%d',
            '%m-%d-%Y', '%m/%d/%Y', '%m.%d.%Y',
            '%d-%m-%Y', '%d/%m/%Y', '%d.%m.%Y',
            '%Y-%m-%d %H:%M:%S', '%Y/%m/%d %H:%M:%S',
            '%Y-%m-%d %H:%M', '%Y/%m/%d %H:%M',
            '%m/%d/%Y %H:%M:%S', '%m/%d/%Y %H:%M',
            '%d/%m/%Y %H:%M:%S', '%d/%m/%Y %H:%M',
        ]

        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except (ValueError, TypeError):
                continue

        # 尝试处理相对日期（如"今天"、"昨天"等）
        try:
            if '今天' in date_str or '今日' in date_str:
                return datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            elif '昨天' in date_str or '昨日' in date_str:
                return (datetime.now() - pd.Timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
            elif '前天' in date_str:
                return (datetime.now() - pd.Timedelta(days=2)).replace(hour=0, minute=0, second=0, microsecond=0)
        except Exception:
            pass

        return None

    def clean_description(self, description: str) -> Optional[str]:
        """清洗描述字段，去除多余空格和特殊字符"""
        if pd.isna(description):
            return None

        description = str(description).strip()
        # 去除多余的空格和特殊字符
        description = re.sub(r'\s+', ' ', description)
        description = re.sub(r'[\r\n\t]', ' ', description)
        # 去除特殊字符（保留中文、英文、数字和常见标点）
        description = re.sub(r'[^一-龥a-zA-Z0-9.,;:!?\-\s！@#$%^&*()]', '', description)

        return description if description else None

    def auto_classify(self, description: str) -> str:
        """基于关键词自动分类"""
        if not description:
            return '其他'

        description = description.lower()

        # 优先匹配精确关键词
        for category, keywords in self.category_keywords.items():
            for keyword in keywords:
                if keyword in description:
                    return category

        # 如果没有匹配到，返回'其他'
        return '其他'

    def auto_detect_account(self, description: str) -> str:
        """基于关键词自动检测账户类型"""
        if not description:
            return '其他'

        description = description.lower()

        # 优先匹配精确关键词
        for account, keywords in self.account_keywords.items():
            for keyword in keywords:
                if keyword in description:
                    return account

        # 如果没有匹配到，返回'其他'
        return '其他'

    def auto_detect_transaction_type(self, amount: float, description: str) -> str:
        """自动检测交易类型（收入或支出）"""
        # 通常情况下，金额为正，但需要根据描述判断
        if pd.isna(amount) or amount <= 0:
            return 'expense'

        description = description.lower() if description else ''

        # 收入关键词
        income_keywords = ['工资', '薪水', '奖金', '提成', '绩效', '年终奖', '投资收益', '股票收益', '股息', '分红', '退款', '还款', '转入']
        for keyword in income_keywords:
            if keyword in description:
                return 'income'

        # 支出关键词
        expense_keywords = ['消费', '支出', '付款', '转账', '缴费', '扣除', '手续费', '服务费', '税费']
        for keyword in expense_keywords:
            if keyword in description:
                return 'expense'

        # 默认判断：金额较大可能是收入，较小可能是支出
        # 这里只是简单的判断，实际应用中可能需要更复杂的逻辑
        return 'income' if amount > 2000 else 'expense'

    def extract_merchant(self, description: str) -> Optional[str]:
        """从描述中提取商家名称"""
        if not description:
            return None

        # 移除所有星号
        description = description.replace('*', '')

        # 常见的交易动词，用于分割商家名称和交易类型
        transaction_verbs = ['消费', '付款', '交易', '支出', '转账', '缴费', '支付']

        # 尝试分割描述，提取商家名称
        for verb in transaction_verbs:
            if verb in description:
                # 分割描述，取动词前面的部分作为商家名称
                merchant = description.split(verb)[0].strip()
                if merchant and len(merchant) >= 1 and merchant not in ['微信', '支付宝', '银行卡', '财付通', '余额宝']:
                    # 如果提取出的商家名称是"未知"，则返回原描述
                    if merchant == "未知":
                        return description.strip()
                    return merchant

        # 尝试分割斜杠、竖线等特殊字符
        special_chars = ['/', '|', '\\']
        for char in special_chars:
            if char in description:
                merchant = description.split(char)[0].strip()
                if merchant and len(merchant) >= 1 and merchant not in ['微信', '支付宝', '银行卡', '财付通', '余额宝']:
                    return merchant

        # 尝试提取连续的非空格字符作为商家名称
        import re
        match = re.search(r'^([^\s]+)', description)
        if match:
            merchant = match.group(1).strip()
            if merchant and len(merchant) >= 1 and merchant not in ['微信', '支付宝', '银行卡', '财付通', '余额宝']:
                return merchant

        # 检查是否包含交易动词但前面无有效商家名
        for verb in transaction_verbs:
            if verb in description and len(description) > len(verb):
                # 如果动词不是在开头，尝试取整个描述
                return description.strip()

        # 如果没有匹配到，返回描述的前20个字符作为商家名称
        return description[:20] if len(description) > 20 else description

    def clean_dataframe(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> pd.DataFrame:
        """清洗整个DataFrame"""
        # 重命名列
        df = df.rename(columns=column_mapping)

        # 删除原始的'分类'和'账户'列（如果存在）
        if '分类' in df.columns:
            df = df.drop('分类', axis=1)
        if '账户' in df.columns:
            df = df.drop('账户', axis=1)

        # 确保必要的列存在
        required_columns = ['date', 'amount', 'description']
        for col in required_columns:
            if col not in df.columns:
                raise ValueError(f"缺少必要的列: {col}")

        # 清洗日期
        df['date'] = df['date'].apply(self.clean_date)

        # 清洗金额
        df['amount'] = df['amount'].apply(self.clean_amount)

        # 清洗描述
        df['description'] = df['description'].apply(self.clean_description)

        # 自动分类
        df['category'] = df['description'].apply(self.auto_classify)

        # 自动检测账户
        df['account'] = df['description'].apply(self.auto_detect_account)

        # 自动检测交易类型
        df['type'] = df.apply(lambda row: self.auto_detect_transaction_type(row['amount'], row['description']), axis=1)

        # 提取商家
        df['merchant'] = df['description'].apply(self.extract_merchant)

        # 去除无效数据
        df = df.dropna(subset=['date', 'amount', 'description'])

        # 去除重复数据
        df = df.drop_duplicates(subset=['date', 'amount', 'description'])

        # 重置索引
        df = df.reset_index(drop=True)

        return df

    def import_csv(self, file_path: str, column_mapping: Dict[str, str]) -> Tuple[List[TransactionCreate], List[Dict]]:
        """导入CSV文件并返回清洗后的数据和错误信息"""
        try:
            # 读取CSV文件
            df = pd.read_csv(file_path, encoding='utf-8', dtype=str)
            logger.info(f"成功读取CSV文件，共{len(df)}行数据")

            # 清洗数据
            cleaned_df = self.clean_dataframe(df, column_mapping)
            logger.info(f"数据清洗完成，有效数据{len(cleaned_df)}行")

            # 转换为TransactionCreate对象
            transactions = []
            errors = []

            for index, row in cleaned_df.iterrows():
                try:
                    transaction_data = {
                        'date': row['date'],
                        'amount': row['amount'],
                        'description': row['description'],
                        'category': row['category'],
                        'type': row['type'],
                        'account': row['account'],
                        'merchant': row['merchant']
                    }

                    # 验证数据
                    transaction = TransactionCreate(**transaction_data)
                    transactions.append(transaction)
                except Exception as e:
                    errors.append({
                        'row_index': index,
                        'data': row.to_dict(),
                        'error': str(e)
                    })
                    logger.error(f"第{index}行数据验证失败: {str(e)}")

            logger.info(f"数据转换完成，成功转换{len(transactions)}条交易记录，失败{len(errors)}条")
            return transactions, errors

        except Exception as e:
            logger.error(f"导入CSV文件失败: {str(e)}")
            raise

    def add_custom_category_keywords(self, category: str, keywords: List[str]):
        """添加自定义分类关键词"""
        if category not in self.category_keywords:
            self.category_keywords[category] = []
        self.category_keywords[category].extend(keywords)
        # 去重
        self.category_keywords[category] = list(set(self.category_keywords[category]))

    def add_custom_account_keywords(self, account: str, keywords: List[str]):
        """添加自定义账户关键词"""
        if account not in self.account_keywords:
            self.account_keywords[account] = []
        self.account_keywords[account].extend(keywords)
        # 去重
        self.account_keywords[account] = list(set(self.account_keywords[account]))

    def get_statistics(self, df: pd.DataFrame) -> Dict:
        """获取数据统计信息"""
        if df.empty:
            return {}

        total_transactions = len(df)
        total_income = df[df['type'] == 'income']['amount'].sum()
        total_expense = df[df['type'] == 'expense']['amount'].sum()
        balance = total_income - total_expense

        # 按分类统计
        category_stats = df.groupby('category')['amount'].agg(['sum', 'count']).reset_index()
        category_stats.columns = ['category', 'total_amount', 'transaction_count']

        # 按账户统计
        account_stats = df.groupby('account')['amount'].agg(['sum', 'count']).reset_index()
        account_stats.columns = ['account', 'total_amount', 'transaction_count']

        # 按日期统计（天）
        df['date_only'] = df['date'].dt.date
        daily_stats = df.groupby('date_only')['amount'].agg(['sum', 'count']).reset_index()
        daily_stats.columns = ['date', 'total_amount', 'transaction_count']

        return {
            'total_transactions': total_transactions,
            'total_income': total_income,
            'total_expense': total_expense,
            'balance': balance,
            'category_stats': category_stats.to_dict('records'),
            'account_stats': account_stats.to_dict('records'),
            'daily_stats': daily_stats.to_dict('records')
        }