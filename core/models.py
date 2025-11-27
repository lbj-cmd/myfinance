from pydantic import BaseModel, Field, field_validator, ValidationInfo
from datetime import datetime
from typing import Optional
import re

class Transaction(BaseModel):
    """交易数据模型"""
    id: Optional[int] = Field(None, description="交易ID")
    date: datetime = Field(..., description="交易日期")
    amount: float = Field(..., description="交易金额")
    description: str = Field(..., min_length=1, max_length=255, description="交易描述")
    category: str = Field(..., min_length=1, max_length=50, description="交易分类")
    type: str = Field(..., pattern=r'^(income|expense)$', description="交易类型: income(收入)或expense(支出)")
    account: str = Field(..., min_length=1, max_length=50, description="账户名称")
    merchant: Optional[str] = Field(None, max_length=100, description="商家名称")
    notes: Optional[str] = Field(None, max_length=500, description="备注信息")
    created_at: datetime = Field(default_factory=datetime.now, description="创建时间")
    updated_at: datetime = Field(default_factory=datetime.now, description="更新时间")

    @field_validator('amount')
    def amount_must_be_positive(cls, v: float, info: ValidationInfo) -> float:
        """验证金额必须为正数"""
        if v <= 0:
            raise ValueError(f"{info.field_name} must be positive")
        return v

    @field_validator('description')
    def description_must_not_be_empty(cls, v: str) -> str:
        """验证描述不能为空"""
        if not v.strip():
            raise ValueError("description must not be empty")
        return v.strip()

    @field_validator('category')
    def category_must_not_be_empty(cls, v: str) -> str:
        """验证分类不能为空"""
        if not v.strip():
            raise ValueError("category must not be empty")
        return v.strip()

    @field_validator('account')
    def account_must_not_be_empty(cls, v: str) -> str:
        """验证账户不能为空"""
        if not v.strip():
            raise ValueError("account must not be empty")
        return v.strip()

    @field_validator('type')
    def type_must_be_valid(cls, v: str) -> str:
        """验证交易类型必须是income或expense"""
        v = v.lower().strip()
        if v not in ['income', 'expense']:
            raise ValueError("type must be either 'income' or 'expense'")
        return v

    @field_validator('merchant', mode='before')
    def merchant_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """验证商家名称如果提供则不能为空"""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        return v

    @field_validator('notes', mode='before')
    def notes_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """验证备注如果提供则不能为空"""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        return v

    def model_post_update(self, __context: Optional[dict]) -> None:
        """更新时自动更新updated_at字段"""
        self.updated_at = datetime.now()


class TransactionCreate(BaseModel):
    """创建交易的请求模型"""
    date: datetime = Field(..., description="交易日期")
    amount: float = Field(..., description="交易金额")
    description: str = Field(..., min_length=1, max_length=255, description="交易描述")
    category: str = Field(..., min_length=1, max_length=50, description="交易分类")
    type: str = Field(..., pattern=r'^(income|expense)$', description="交易类型: income(收入)或expense(支出)")
    account: str = Field(..., min_length=1, max_length=50, description="账户名称")
    merchant: Optional[str] = Field(None, max_length=100, description="商家名称")
    notes: Optional[str] = Field(None, max_length=500, description="备注信息")

    @field_validator('amount')
    def amount_must_be_positive(cls, v: float, info: ValidationInfo) -> float:
        if v <= 0:
            raise ValueError(f"{info.field_name} must be positive")
        return v

    @field_validator('description', 'category', 'account')
    def must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError(f"{v} must not be empty")
        return v.strip()

    @field_validator('type')
    def type_must_be_valid(cls, v: str) -> str:
        v = v.lower().strip()
        if v not in ['income', 'expense']:
            raise ValueError("type must be either 'income' or 'expense'")
        return v

    @field_validator('merchant', mode='before')
    def merchant_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """验证商家名称如果提供则不能为空"""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        return v

    @field_validator('notes', mode='before')
    def notes_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        """验证备注如果提供则不能为空"""
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        return v


class TransactionUpdate(BaseModel):
    """更新交易的请求模型"""
    date: Optional[datetime] = Field(None, description="交易日期")
    amount: Optional[float] = Field(None, description="交易金额")
    description: Optional[str] = Field(None, min_length=1, max_length=255, description="交易描述")
    category: Optional[str] = Field(None, min_length=1, max_length=50, description="交易分类")
    type: Optional[str] = Field(None, pattern=r'^(income|expense)$', description="交易类型: income(收入)或expense(支出)")
    account: Optional[str] = Field(None, min_length=1, max_length=50, description="账户名称")
    merchant: Optional[str] = Field(None, max_length=100, description="商家名称")
    notes: Optional[str] = Field(None, max_length=500, description="备注信息")

    @field_validator('amount')
    def amount_must_be_positive(cls, v: Optional[float], info: ValidationInfo) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError(f"{info.field_name} must be positive")
        return v

    @field_validator('description', 'category', 'account')
    def must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError(f"{v} must not be empty")
        return v.strip() if v is not None else None

    @field_validator('type')
    def type_must_be_valid(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.lower().strip()
            if v not in ['income', 'expense']:
                raise ValueError("type must be either 'income' or 'expense'")
        return v


class TransactionFilter(BaseModel):
    """交易筛选条件模型"""
    start_date: Optional[datetime] = Field(None, description="开始日期")
    end_date: Optional[datetime] = Field(None, description="结束日期")
    min_amount: Optional[float] = Field(None, description="最小金额")
    max_amount: Optional[float] = Field(None, description="最大金额")
    category: Optional[str] = Field(None, description="交易分类")
    type: Optional[str] = Field(None, pattern=r'^(income|expense)$', description="交易类型")
    account: Optional[str] = Field(None, description="账户名称")
    merchant: Optional[str] = Field(None, description="商家名称")
    description_contains: Optional[str] = Field(None, description="描述包含的关键词")
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=20, ge=1, le=100, description="每页数量")

    @field_validator('min_amount')
    def min_amount_must_be_non_negative(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v < 0:
            raise ValueError("min_amount must be non-negative")
        return v

    @field_validator('max_amount')
    def max_amount_must_be_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and v <= 0:
            raise ValueError("max_amount must be positive")
        return v

    @field_validator('type')
    def type_must_be_valid(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.lower().strip()
            if v not in ['income', 'expense']:
                raise ValueError("type must be either 'income' or 'expense'")
        return v

    @field_validator('description_contains')
    def description_contains_must_not_be_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            return None
        return v.strip() if v is not None else None