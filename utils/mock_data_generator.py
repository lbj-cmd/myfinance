import random
from datetime import datetime, timedelta

class MockDataGenerator:
    """生成模拟财务数据的工具类"""
    
    def __init__(self):
        self.categories = {
            '收入': ['工资', '奖金', '投资收益', '兼职', '红包'],
            '支出': ['餐饮', '交通', '购物', '娱乐', '医疗', '教育', '房租', '水电费']
        }
        self.payments = ['支付宝', '微信支付', '银行卡', '现金']
        self.descriptions = {
            '餐饮': ['午餐', '晚餐', '下午茶', '聚餐', '外卖'],
            '交通': ['地铁', '公交', '打车', '加油', '停车费'],
            '购物': ['超市', '网购', '服装', '电子产品', '日用品'],
            '娱乐': ['电影', '音乐', '旅游', '运动', '游戏'],
            '医疗': ['挂号', '药品', '检查', '治疗'],
            '教育': ['学费', '书本', '培训', '课程'],
            '工资': ['月工资', '季度奖金', '年终奖金'],
            '投资收益': ['股票', '基金', '理财', '利息']
        }
    
    def generate_transaction(self, index):
        """生成一条交易记录"""
        # 随机选择收入或支出
        type_ = random.choice(['收入', '支出'])
        category = random.choice(self.categories[type_])
        
        # 生成金额
        if type_ == '收入':
            amount = round(random.uniform(1000, 100000), 2)
        else:
            amount = round(random.uniform(10, 5000), 2)
        
        # 生成日期（最近3个月内）
        days_ago = random.randint(0, 90)
        date = datetime.now() - timedelta(days=days_ago)
        
        # 生成描述
        if category in self.descriptions:
            description = random.choice(self.descriptions[category])
        else:
            description = category
        
        # 生成支付方式
        payment = random.choice(self.payments)
        
        return {
            'id': index + 1,
            'date': date.strftime('%Y-%m-%d'),
            'type': type_,
            'category': category,
            'description': description,
            'amount': amount,
            'payment': payment
        }
    
    def generate_data(self, count=100):
        """生成指定数量的交易记录"""
        return [self.generate_transaction(i) for i in range(count)]

if __name__ == '__main__':
    # 测试生成数据
    generator = MockDataGenerator()
    data = generator.generate_data(10)
    for item in data:
        print(item)
