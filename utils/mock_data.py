import random
from datetime import datetime, timedelta

class MockDataGenerator:
    @staticmethod
    def generate_ledger_data(count=100):
        data = []
        
        # 分类
        categories = {
            "收入": ["工资", "奖金", "投资收益", "兼职收入", "其他收入"],
            "支出": ["餐饮", "交通", "购物", "娱乐", "医疗", "教育", "住房", "通讯", "其他支出"]
        }
        
        # 账户
        accounts = ["现金", "银行卡", "支付宝", "微信支付", "信用卡"]
        
        # 生成日期范围（最近90天）
        end_date = datetime.now()
        start_date = end_date - timedelta(days=90)
        
        for i in range(count):
            # 随机选择收入或支出
            is_income = random.choice([True, False])
            
            if is_income:
                category_type = "收入"
                category = random.choice(categories["收入"])
                amount = round(random.uniform(100, 10000), 2)
            else:
                category_type = "支出"
                category = random.choice(categories["支出"])
                amount = round(random.uniform(10, 2000), 2)
            
            # 随机日期
            date = start_date + timedelta(days=random.randint(0, 90))
            
            # 随机账户
            account = random.choice(accounts)
            
            # 随机备注
            remarks = MockDataGenerator._generate_remark(category_type, category)
            
            data.append({
                "id": i + 1,
                "date": date.strftime("%Y-%m-%d"),
                "category_type": category_type,
                "category": category,
                "amount": amount,
                "account": account,
                "remarks": remarks
            })
        
        # 按日期降序排序
        data.sort(key=lambda x: x["date"], reverse=True)
        
        return data
    
    @staticmethod
    def _generate_remark(category_type, category):
        remarks = {
            "工资": ["月工资", "季度绩效", "年终奖金"],
            "奖金": ["项目奖金", "销售提成", "年终奖金"],
            "投资收益": ["股票收益", "基金分红", "利息收入"],
            "兼职收入": ["兼职报酬", "自由职业收入", "咨询费"],
            "其他收入": ["红包收入", "退款", "其他"],
            "餐饮": ["午餐", "晚餐", "聚餐", "外卖"],
            "交通": ["地铁", "公交", "打车", "加油"],
            "购物": ["超市购物", "网购", "服装", "家电"],
            "娱乐": ["电影", "聚餐", "旅游", "游戏"],
            "医疗": ["挂号费", "药费", "体检"],
            "教育": ["学费", "教材费", "培训费"],
            "住房": ["房租", "水电费", "物业费"],
            "通讯": ["手机费", "宽带费"],
            "其他支出": ["礼品", "捐赠", "其他"]
        }
        
        if category in remarks:
            return random.choice(remarks[category])
        return ""
    
    @staticmethod
    def generate_summary_data():
        # 生成概览数据
        data = {
            "total_income": round(random.uniform(10000, 50000), 2),
            "total_expense": round(random.uniform(5000, 30000), 2),
            "net_income": round(random.uniform(2000, 25000), 2),
            "income_categories": [
                {"name": "工资", "amount": round(random.uniform(5000, 30000), 2)},
                {"name": "奖金", "amount": round(random.uniform(1000, 10000), 2)},
                {"name": "投资收益", "amount": round(random.uniform(500, 5000), 2)},
                {"name": "其他", "amount": round(random.uniform(500, 3000), 2)}
            ],
            "expense_categories": [
                {"name": "餐饮", "amount": round(random.uniform(1000, 5000), 2)},
                {"name": "交通", "amount": round(random.uniform(500, 2000), 2)},
                {"name": "购物", "amount": round(random.uniform(1000, 8000), 2)},
                {"name": "娱乐", "amount": round(random.uniform(500, 3000), 2)},
                {"name": "住房", "amount": round(random.uniform(2000, 10000), 2)},
                {"name": "其他", "amount": round(random.uniform(500, 2000), 2)}
            ]
        }
        
        return data