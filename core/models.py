from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, Literal
import re

# 交易类型枚举
TransactionType = Literal['income', 'expense', 'transfer']

# 分类枚举
Category = Literal[
    # 收入类
    '工资', '奖金', '投资收益', '兼职', '其他收入',
    # 支出类
    '餐饮', '交通', '购物', '娱乐', '医疗', '教育', '住房', '水电费', '通讯费', '其他支出',
    # 转账类
    '转入', '转出'
]

class Transaction(BaseModel):
    """交易数据模型"""
    id: Optional[int] = None
    date: datetime = Field(..., description="交易日期")
    amount: float = Field(..., description="交易金额")
    type: TransactionType = Field(..., description="交易类型")
    category: Category = Field(..., description="交易分类")
    description: Optional[str] = Field(None, description="交易描述")
    account: str = Field(..., description="账户名称")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")

    @validator('amount')
    def amount_must_be_positive(cls, v):
        """校验金额必须为正数"""
        if v <= 0:
            raise ValueError('金额必须大于0')
        return v

    @validator('date')
    def date_must_be_valid(cls, v):
        """校验日期必须是过去或现在的日期"""
        if v > datetime.now():
            raise ValueError('交易日期不能是未来日期')
        return v

    @validator('description')
    def description_max_length(cls, v):
        """校验描述长度不超过200字符"""
        if v and len(v) > 200:
            raise ValueError('描述长度不能超过200字符')
        return v

    @validator('account')
    def account_not_empty(cls, v):
        """校验账户名称不能为空"""
        if not v.strip():
            raise ValueError('账户名称不能为空')
        return v.strip()

    class Config:
        """模型配置"""
        orm_mode = True
        json_encoders = {
            datetime: lambda v: v.strftime('%Y-%m-%d %H:%M:%S')
        }

class TransactionCreate(BaseModel):
    """创建交易的请求模型"""
    date: datetime
    amount: float
    type: TransactionType
    category: Category
    description: Optional[str] = None
    account: str

class TransactionUpdate(BaseModel):
    """更新交易的请求模型"""
    date: Optional[datetime] = None
    amount: Optional[float] = None
    type: Optional[TransactionType] = None
    category: Optional[Category] = None
    description: Optional[str] = None
    account: Optional[str] = None

class TransactionFilter(BaseModel):
    """交易筛选条件模型"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    type: Optional[TransactionType] = None
    category: Optional[Category] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
    account: Optional[str] = None
    description: Optional[str] = None
