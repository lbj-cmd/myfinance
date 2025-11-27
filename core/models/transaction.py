from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List
import re

# 交易类型枚举
TransactionType = str
TRANSACTION_TYPES = ['income', 'expense', 'transfer']

# 交易分类枚举
TransactionCategory = str
TRANSACTION_CATEGORIES = [
    '餐饮', '交通', '购物', '娱乐', '医疗', '教育', '住房', '投资',
    '工资', '奖金', '其他收入', '其他支出', '转账'
]

class Transaction(BaseModel):
    """交易数据模型"""
    id: Optional[int] = Field(None, description="交易ID")
    date: datetime = Field(..., description="交易日期")
    amount: float = Field(..., description="交易金额")
    type: TransactionType = Field(..., description="交易类型")
    category: TransactionCategory = Field(..., description="交易分类")
    description: Optional[str] = Field(None, description="交易描述")
    account: str = Field(..., description="账户名称")
    payee: Optional[str] = Field(None, description="收款人/付款人")
    created_at: Optional[datetime] = Field(None, description="创建时间")
    updated_at: Optional[datetime] = Field(None, description="更新时间")
    
    class Config:
        orm_mode = True
        validate_assignment = True
        extra = 'forbid'
        json_encoders={
            datetime: lambda v: v.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('金额必须大于0')
        # 保留两位小数
        return float(f"{v:.2f}")
    
    @validator('type')
    def validate_type(cls, v):
        if v not in TRANSACTION_TYPES:
            raise ValueError(f'交易类型必须是{TRANSACTION_TYPES}中的一种')
        return v
    
    @validator('category')
    def validate_category(cls, v):
        if v not in TRANSACTION_CATEGORIES:
            raise ValueError(f'交易分类必须是{TRANSACTION_CATEGORIES}中的一种')
        return v
    
    @validator('date')
    def validate_date(cls, v):
        if v > datetime.now():
            raise ValueError('交易日期不能晚于当前时间')
        return v


class TransactionCreate(BaseModel):
    """创建交易请求模型"""
    date: datetime = Field(..., description="交易日期")
    amount: float = Field(..., description="交易金额")
    type: TransactionType = Field(..., description="交易类型")
    category: TransactionCategory = Field(..., description="交易分类")
    description: Optional[str] = Field(None, description="交易描述")
    account: str = Field(..., description="账户名称")
    payee: Optional[str] = Field(None, description="收款人/付款人")
    
    class Config:
        orm_mode = True
        validate_assignment = True
        extra = 'forbid'
    
    @validator('amount')
    def validate_amount(cls, v):
        if v <= 0:
            raise ValueError('金额必须大于0')
        # 保留两位小数
        return float(f"{v:.2f}")
    
    @validator('type')
    def validate_type(cls, v):
        if v not in TRANSACTION_TYPES:
            raise ValueError(f'交易类型必须是{TRANSACTION_TYPES}中的一种')
        return v
    
    @validator('category')
    def validate_category(cls, v):
        if v not in TRANSACTION_CATEGORIES:
            raise ValueError(f'交易分类必须是{TRANSACTION_CATEGORIES}中的一种')
        return v
    
    @validator('date')
    def validate_date(cls, v):
        if v > datetime.now():
            raise ValueError('交易日期不能晚于当前时间')
        return v


class TransactionUpdate(BaseModel):
    """更新交易请求模型"""
    date: Optional[datetime] = Field(None, description="交易日期")
    amount: Optional[float] = Field(None, description="交易金额")
    type: Optional[TransactionType] = Field(None, description="交易类型")
    category: Optional[TransactionCategory] = Field(None, description="交易分类")
    description: Optional[str] = Field(None, description="交易描述")
    account: Optional[str] = Field(None, description="账户名称")
    payee: Optional[str] = Field(None, description="收款人/付款人")
    
    class Config:
        orm_mode = True
        validate_assignment = True
        extra = 'forbid'
    
    @validator('amount')
    def validate_amount(cls, v):
        if v is not None and v <= 0:
            raise ValueError('金额必须大于0')
        return v
    
    @validator('type')
    def validate_type(cls, v):
        if v is not None and v not in TRANSACTION_TYPES:
            raise ValueError(f'交易类型必须是{TRANSACTION_TYPES}中的一种')
        return v
    
    @validator('category')
    def validate_category(cls, v):
        if v is not None and v not in TRANSACTION_CATEGORIES:
            raise ValueError(f'交易分类必须是{TRANSACTION_CATEGORIES}中的一种')
        return v
    
    @validator('date')
    def validate_date(cls, v):
        if v is not None and v > datetime.now():
            raise ValueError('交易日期不能晚于当前时间')
        return v


class TransactionFilter(BaseModel):
    """交易筛选条件模型"""
    start_date: Optional[datetime] = Field(None, description="开始日期")
    end_date: Optional[datetime] = Field(None, description="结束日期")
    type: Optional[TransactionType] = Field(None, description="交易类型")
    category: Optional[TransactionCategory] = Field(None, description="交易分类")
    min_amount: Optional[float] = Field(None, description="最小金额")
    max_amount: Optional[float] = Field(None, description="最大金额")
    account: Optional[str] = Field(None, description="账户名称")
    payee: Optional[str] = Field(None, description="收款人/付款人")
    description: Optional[str] = Field(None, description="交易描述包含的关键词")
    
    class Config:
        orm_mode = True
        validate_assignment = True
        extra = 'forbid'
    
    @validator('min_amount')
    def validate_min_amount(cls, v):
        if v is not None and v < 0:
            raise ValueError('最小金额不能小于0')
        return v
    
    @validator('max_amount')
    def validate_max_amount(cls, v):
        if v is not None and v < 0:
            raise ValueError('最大金额不能小于0')
        return v
    
    @validator('end_date')
    def validate_end_date(cls, v, values):
        if v is not None and values.get('start_date') and v < values['start_date']:
            raise ValueError('结束日期不能早于开始日期')
        return v
    
    @validator('max_amount')
    def validate_amount_range(cls, v, values):
        if v is not None and values.get('min_amount') and v < values['min_amount']:
            raise ValueError('最大金额不能小于最小金额')
        return v
