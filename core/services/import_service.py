import pandas as pd
import numpy as np
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from pydantic import ValidationError
import re
from core.models.transaction import TransactionCreate


class TransactionImportService:
    """交易数据导入服务（ETL）"""
    
    # 关键词分类映射
    CATEGORY_KEYWORDS = {
        '餐饮': ['餐饮', '吃饭', '餐厅', '饭店', '美食', '外卖', '美团', '饿了么', '肯德基', '麦当劳', '星巴克'],
        '交通': ['交通', '地铁', '公交', '出租车', '滴滴', '打车', '油费', '加油', '过路费', '停车费'],
        '购物': ['购物', '超市', '商场', '淘宝', '京东', '拼多多', '网购', '服装', '鞋子', '化妆品'],
        '娱乐': ['娱乐', '电影', '演出', 'KTV', '游戏', '旅游', '景点', '门票', '度假'],
        '医疗': ['医疗', '医院', '诊所', '药品', '药店', '体检', '挂号费'],
        '教育': ['教育', '培训', '学校', '学费', '书本', '课程', '辅导'],
        '住房': ['住房', '房租', '房贷', '物业费', '水电费', '燃气费', '暖气费'],
        '通讯': ['通讯', '手机', '话费', '流量', '宽带', '电信', '移动', '联通'],
        '工资': ['工资', '薪水', '奖金', '提成', '绩效', '分红'],
        '投资': ['投资', '股票', '基金', '理财', '收益', '股息', '利息'],
        '转账': ['转账', '汇款', '红包', '收款', '付款'],
        '其他': ['其他', '杂项', '未知']
    }
    
    # 常见日期格式
    DATE_FORMATS = [
        '%Y-%m-%d',
        '%Y/%m/%d',
        '%m/%d/%Y',
        '%d/%m/%Y',
        '%Y-%m-%d %H:%M:%S',
        '%Y/%m/%d %H:%M:%S',
        '%m/%d/%Y %H:%M:%S',
        '%d/%m/%Y %H:%M:%S'
    ]
    
    def __init__(self):
        self.cleaned_data: Optional[pd.DataFrame] = None
        self.errors: List[Dict] = []
        self.stats: Dict = {
            'total_records': 0,
            'valid_records': 0,
            'invalid_records': 0,
            'auto_categorized': 0,
            'manual_categorized': 0
        }
    
    def import_csv(self, file_path: str, 
                  date_column: str = 'date',
                  description_column: str = 'description',
                  amount_column: str = 'amount',
                  category_column: Optional[str] = None,
                  type_column: Optional[str] = None,
                  account_column: str = 'account',
                  notes_column: Optional[str] = None,
                  encoding: str = 'utf-8') -> Tuple[List[TransactionCreate], List[Dict]]:
        """导入CSV文件并返回验证后的交易数据"""
        
        try:
            # 读取CSV文件
            df = pd.read_csv(file_path, encoding=encoding)
            self.stats['total_records'] = len(df)
            
            # 数据清洗
            cleaned_df = self._clean_data(df, date_column, description_column, 
                                        amount_column, category_column, type_column,
                                        account_column, notes_column)
            
            # 数据转换和验证
            transactions, errors = self._convert_and_validate(cleaned_df)
            
            self.stats['valid_records'] = len(transactions)
            self.stats['invalid_records'] = len(errors)
            
            return transactions, errors
            
        except Exception as e:
            error_msg = f"导入文件失败: {str(e)}"
            self.errors.append({'row': 0, 'error': error_msg})
            return [], self.errors
    
    def _clean_data(self, df: pd.DataFrame, 
                   date_column: str, 
                   description_column: str, 
                   amount_column: str, 
                   category_column: Optional[str],
                   type_column: Optional[str],
                   account_column: str, 
                   notes_column: Optional[str]) -> pd.DataFrame:
        """清洗原始数据"""
        
        # 选择需要的列
        columns = [date_column, description_column, amount_column, account_column]
        if category_column:
            columns.append(category_column)
        if type_column:
            columns.append(type_column)
        if notes_column:
            columns.append(notes_column)
        
        # 重命名列以便统一处理
        rename_map = {
            date_column: 'date',
            description_column: 'description',
            amount_column: 'amount',
            account_column: 'account'
        }
        if category_column:
            rename_map[category_column] = 'category'
        if type_column:
            rename_map[type_column] = 'type'
        if notes_column:
            rename_map[notes_column] = 'notes'
        
        df = df[list(rename_map.keys())].rename(columns=rename_map)
        
        # 清洗每一列
        df = self._clean_date_column(df)
        df = self._clean_description_column(df)
        df = self._clean_amount_column(df)
        df = self._clean_account_column(df)
        
        if 'category' in df.columns:
            df = self._clean_category_column(df)
        
        if 'type' in df.columns:
            df = self._clean_type_column(df)
        
        if 'notes' in df.columns:
            df = self._clean_notes_column(df)
        
        # 自动分类（如果没有提供分类）
        if 'category' not in df.columns or df['category'].isnull().all():
            df['category'] = df['description'].apply(self._auto_categorize)
            self.stats['auto_categorized'] = len(df)
        else:
            # 统计手动分类和自动分类的数量
            auto_categorized = df[df['category'].isnull()]['description'].apply(self._auto_categorize)
            df.loc[df['category'].isnull(), 'category'] = auto_categorized
            self.stats['auto_categorized'] = len(auto_categorized)
            self.stats['manual_categorized'] = len(df) - len(auto_categorized)
        
        # 自动确定交易类型（如果没有提供）
        if 'type' not in df.columns:
            df['type'] = df['amount'].apply(lambda x: 'income' if x > 0 else 'expense')
        
        return df.dropna(subset=['date', 'description', 'amount', 'category', 'type', 'account'])
    
    def _clean_date_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗日期列"""
        
        def parse_date(date_str: str) -> Optional[datetime]:
            if pd.isna(date_str):
                return None
            
            # 尝试多种日期格式
            for fmt in self.DATE_FORMATS:
                try:
                    return datetime.strptime(str(date_str).strip(), fmt)
                except (ValueError, TypeError):
                    continue
            
            # 如果都失败，尝试提取数字并解析
            try:
                digits = re.sub(r'\D', '', str(date_str))
                if len(digits) == 8:
                    return datetime.strptime(digits, '%Y%m%d')
                elif len(digits) == 10:
                    return datetime.strptime(digits, '%Y%m%d%H')
                elif len(digits) == 12:
                    return datetime.strptime(digits, '%Y%m%d%H%M')
            except (ValueError, TypeError):
                pass
            
            self.errors.append({'row': len(df[df['date'] == date_str]), 'error': f'无效的日期格式: {date_str}'})
            return None
        
        df['date'] = df['date'].apply(parse_date)
        return df
    
    def _clean_description_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗描述列"""
        
        def clean_desc(desc: str) -> str:
            if pd.isna(desc):
                self.errors.append({'row': len(df[df['description'] == desc]), 'error': '描述不能为空'})
                return ''
            
            # 去除多余空格和特殊字符
            cleaned = re.sub(r'\s+', ' ', str(desc).strip())
            cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', cleaned)  # 去除控制字符
            
            if not cleaned:
                self.errors.append({'row': len(df[df['description'] == desc]), 'error': '描述不能为空'})
                return ''
            
            return cleaned
        
        df['description'] = df['description'].apply(clean_desc)
        return df
    
    def _clean_amount_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗金额列"""
        
        def clean_amount(amount: str) -> Optional[float]:
            if pd.isna(amount):
                self.errors.append({'row': len(df[df['amount'] == amount]), 'error': '金额不能为空'})
                return None
            
            # 去除金额中的非数字字符（保留小数点和负号）
            cleaned = re.sub(r'[^-\d.]', '', str(amount).strip())
            
            try:
                amount_float = float(cleaned)
                # 确保金额不为零
                if amount_float == 0:
                    self.errors.append({'row': len(df[df['amount'] == amount]), 'error': '金额不能为零'})
                    return None
                return abs(amount_float)  # 取绝对值，由type字段决定收入或支出
            except (ValueError, TypeError):
                self.errors.append({'row': len(df[df['amount'] == amount]), 'error': f'无效的金额格式: {amount}'})
                return None
        
        df['amount'] = df['amount'].apply(clean_amount)
        return df
    
    def _clean_account_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗账户列"""
        
        def clean_account(account: str) -> Optional[str]:
            if pd.isna(account):
                self.errors.append({'row': len(df[df['account'] == account]), 'error': '账户不能为空'})
                return None
            
            cleaned = str(account).strip()
            if not cleaned:
                self.errors.append({'row': len(df[df['account'] == account]), 'error': '账户不能为空'})
                return None
            
            return cleaned
        
        df['account'] = df['account'].apply(clean_account)
        return df
    
    def _clean_category_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗分类列"""
        
        def clean_category(category: str) -> Optional[str]:
            if pd.isna(category):
                return None
            
            cleaned = str(category).strip()
            return cleaned if cleaned else None
        
        df['category'] = df['category'].apply(clean_category)
        return df
    
    def _clean_type_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗类型列"""
        
        def clean_type(type_str: str) -> Optional[str]:
            if pd.isna(type_str):
                return None
            
            cleaned = str(type_str).strip().lower()
            if cleaned in ['income', 'expense', '收入', '支出']:
                return 'income' if cleaned in ['income', '收入'] else 'expense'
            
            return None
        
        df['type'] = df['type'].apply(clean_type)
        return df
    
    def _clean_notes_column(self, df: pd.DataFrame) -> pd.DataFrame:
        """清洗备注列"""
        
        def clean_notes(notes: str) -> Optional[str]:
            if pd.isna(notes):
                return None
            
            cleaned = re.sub(r'\s+', ' ', str(notes).strip())
            cleaned = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', cleaned)
            return cleaned if cleaned else None
        
        df['notes'] = df['notes'].apply(clean_notes)
        return df
    
    def _auto_categorize(self, description: str) -> str:
        """基于关键词自动分类"""
        if not description:
            return '其他'
        
        description_lower = description.lower()
        
        # 匹配关键词
        for category, keywords in self.CATEGORY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in description_lower:
                    return category
        
        return '其他'
    
    def _convert_and_validate(self, df: pd.DataFrame) -> Tuple[List[TransactionCreate], List[Dict]]:
        """将DataFrame转换为TransactionCreate对象并验证"""
        
        transactions = []
        errors = []
        
        for index, row in df.iterrows():
            try:
                # 创建交易数据
                transaction_data = {
                    'date': row['date'],
                    'description': row['description'],
                    'amount': row['amount'],
                    'category': row['category'],
                    'type': row['type'],
                    'account': row['account'],
                    'payee': row.get('notes')  # 使用notes作为payee字段
                }
                
                # 验证数据
                transaction = TransactionCreate(**transaction_data)
                transactions.append(transaction)
                
            except ValidationError as e:
                # 收集验证错误
                error_details = []
                for error in e.errors():
                    error_details.append(f"{error['loc'][0]}: {error['msg']}")
                
                errors.append({
                    'row': index + 2,  # CSV行号从2开始（标题行+1）
                    'data': row.to_dict(),
                    'errors': error_details
                })
            except Exception as e:
                errors.append({
                    'row': index + 2,
                    'data': row.to_dict(),
                    'errors': [str(e)]
                })
        
        return transactions, errors
    
    def get_stats(self) -> Dict:
        """获取导入统计信息"""
        return self.stats
