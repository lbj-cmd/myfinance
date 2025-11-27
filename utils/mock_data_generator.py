import random
from datetime import datetime, timedelta

class MockDataGenerator:
    """Generates mock financial data for testing"""
    
    # Categories for transactions
    INCOME_CATEGORIES = ["工资", "奖金", "投资收益", "兼职收入", "其他收入"]
    EXPENSE_CATEGORIES = ["餐饮", "交通", "购物", "娱乐", "医疗", "教育", "房租", "水电费", "通讯费", "其他支出"]
    
    # Descriptions for transactions
    INCOME_DESCRIPTIONS = [
        "月度工资", "季度奖金", "年终奖金", "股票分红", "基金收益",
        "兼职报酬", "项目提成", "红包收入", "退款", "其他收入"
    ]
    
    EXPENSE_DESCRIPTIONS = [
        "午餐", "晚餐", "早餐", "咖啡", "奶茶",
        "地铁票", "公交车费", "出租车", "加油", "停车费",
        "超市购物", "网购", "衣服", "鞋子", "电子产品",
        "电影票", "音乐会", "旅游", "健身", "美容",
        "医院就诊", "药品", "体检", "学费", "书本费",
        "房租", "电费", "水费", "燃气费", "物业费",
        "电话费", "上网费", "有线电视", "其他支出"
    ]
    
    @classmethod
    def generate_transactions(cls, count: int = 100) -> list:
        """Generate a list of mock transactions"""
        transactions = []
        
        # Generate transactions for the last 3 months
        end_date = datetime.now()
        start_date = end_date - timedelta(days=90)
        
        for i in range(count):
            # Random date within the last 3 months
            random_days = random.randint(0, 90)
            date = start_date + timedelta(days=random_days)
            date_str = date.strftime("%Y-%m-%d")
            
            # Random type (income or expense)
            transaction_type = random.choices(["收入", "支出"], weights=[30, 70])[0]
            
            if transaction_type == "收入":
                category = random.choice(cls.INCOME_CATEGORIES)
                description = random.choice(cls.INCOME_DESCRIPTIONS)
                # Random amount between 100 and 10000 for income
                amount = round(random.uniform(100, 10000), 2)
            else:
                category = random.choice(cls.EXPENSE_CATEGORIES)
                description = random.choice(cls.EXPENSE_DESCRIPTIONS)
                # Random amount between 10 and 5000 for expenses
                amount = round(random.uniform(10, 5000), 2)
                amount = -abs(amount)  # Make expense amounts negative
                
            # Create transaction dictionary
            transaction = {
                "id": i + 1,
                "date": date_str,
                "category": category,
                "description": description,
                "amount": amount,
                "type": transaction_type
            }
            
            transactions.append(transaction)
            
        # Sort transactions by date (newest first)
        transactions.sort(key=lambda x: x["date"], reverse=True)
        
        return transactions
        
    @classmethod
    def generate_monthly_summary(cls, year: int = None, month: int = None) -> dict:
        """Generate monthly financial summary"""
        if year is None:
            year = datetime.now().year
        if month is None:
            month = datetime.now().month
            
        # Generate random summary data
        income = round(random.uniform(5000, 20000), 2)
        expense = round(random.uniform(3000, 15000), 2)
        savings = income - expense
        
        # Category breakdown
        categories = ["餐饮", "交通", "购物", "娱乐", "医疗", "其他"]
        category_breakdown = {}
        remaining_percentage = 100
        
        for i, category in enumerate(categories[:-1]):
            percentage = random.randint(10, remaining_percentage - (len(categories) - i - 1) * 5)
            category_breakdown[category] = percentage
            remaining_percentage -= percentage
            
        category_breakdown[categories[-1]] = remaining_percentage
        
        return {
            "year": year,
            "month": month,
            "income": income,
            "expense": expense,
            "savings": savings,
            "savings_rate": round((savings / income) * 100, 1) if income > 0 else 0,
            "category_breakdown": category_breakdown,
            "income_by_source": {
                "工资": round(income * random.uniform(0.6, 0.9), 2),
                "奖金": round(income * random.uniform(0.05, 0.2), 2),
                "投资收益": round(income * random.uniform(0.02, 0.1), 2),
                "其他": round(income * random.uniform(0.01, 0.05), 2)
            }
        }
        
    @classmethod
    def generate_budget_data(cls) -> list:
        """Generate budget vs actual data"""
        months = ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"]
        budget_data = []
        
        for month in months:
            budget = round(random.uniform(8000, 15000), 2)
            actual = round(budget * random.uniform(0.8, 1.2), 2)
            
            budget_data.append({
                "month": month,
                "budget": budget,
                "actual": actual,
                "difference": actual - budget,
                "difference_percentage": round(((actual - budget) / budget) * 100, 1) if budget > 0 else 0
            })
            
        return budget_data