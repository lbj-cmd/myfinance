from core.data_service import DataService, TransactionDB
from datetime import datetime, timedelta
import random

# 测试数据
categories = {
    'income': ['工资', '奖金', '投资收益', '兼职', '其他收入'],
    'expense': ['餐饮', '交通', '购物', '娱乐', '医疗', '教育', '住房', '其他支出']
}

accounts = ['银行卡', '微信', '支付宝', '现金']

merchants = {
    '餐饮': ['肯德基', '麦当劳', '星巴克', '海底捞', '必胜客'],
    '交通': ['地铁', '公交', '滴滴出行', '共享单车', '加油站'],
    '购物': ['淘宝', '京东', '拼多多', '沃尔玛', '家乐福'],
    '娱乐': ['电影院', 'KTV', '健身房', '旅游景点', '游戏'],
    '医疗': ['医院', '药店', '诊所', '体检中心', '牙医'],
    '教育': ['学校', '培训机构', '书店', '图书馆', '在线课程'],
    '住房': ['房租', '水电费', '物业费', '维修', '装修']
}

def generate_test_data(num_days=30):
    """生成测试数据"""
    transactions = []
    today = datetime.now()
    
    # 生成收入数据
    for i in range(1, num_days + 1):
        # 每月1号发工资
        if i == 1:
            transactions.append({
                'date': today - timedelta(days=num_days - i),
                'amount': 8000.00,
                'description': '月工资',
                'category': '工资',
                'type': 'income',
                'account': '银行卡',
                'merchant': '公司',
                'notes': '月度工资' 
            })
        
        # 每周五可能有奖金或兼职收入
        if (today - timedelta(days=num_days - i)).weekday() == 4 and random.random() < 0.3:
            transactions.append({
                'date': today - timedelta(days=num_days - i),
                'amount': random.uniform(500, 3000),
                'description': random.choice(['奖金', '兼职收入', '绩效奖']),
                'category': random.choice(['奖金', '兼职']),
                'type': 'income',
                'account': random.choice(accounts),
                'merchant': random.choice(['公司', '兼职平台', '客户']),
                'notes': '额外收入' 
            })
    
    # 生成支出数据
    for i in range(1, num_days + 1):
        # 每天至少有1-3笔支出
        num_expenses = random.randint(1, 3)
        for _ in range(num_expenses):
            expense_type = random.choice(['餐饮', '交通', '购物', '娱乐', '医疗', '教育', '住房', '其他支出'])
            
            # 根据支出类型设置金额范围
            if expense_type == '餐饮':
                amount = random.uniform(10, 200)
            elif expense_type == '交通':
                amount = random.uniform(2, 50)
            elif expense_type == '购物':
                amount = random.uniform(20, 500)
            elif expense_type == '娱乐':
                amount = random.uniform(50, 300)
            elif expense_type == '医疗':
                amount = random.uniform(10, 1000)
            elif expense_type == '教育':
                amount = random.uniform(50, 2000)
            elif expense_type == '住房':
                amount = random.uniform(100, 3000)
            else:
                amount = random.uniform(5, 100)
            
            # 根据支出类型选择商家
            merchant = random.choice(merchants.get(expense_type, ['其他商家']))
            
            transactions.append({
                'date': today - timedelta(days=num_days - i),
                'amount': round(amount, 2),
                'description': f'{expense_type}消费',
                'category': expense_type,
                'type': 'expense',
                'account': random.choice(accounts),
                'merchant': merchant,
                'notes': f'{merchant}消费' 
            })
    
    return transactions

def init_test_data():
    """初始化测试数据"""
    with DataService() as data_service:
        # 检查是否已有数据
        existing_transactions, total = data_service.get_transactions(page=1, page_size=1)
        if total > 0:
            print(f"数据库中已有{total}条记录，无需初始化")
            return
        
        # 生成测试数据
        test_data = generate_test_data(num_days=60)
        
        # 批量插入数据
        try:
            data_service.create_transactions_bulk(test_data)
            print(f"成功插入{len(test_data)}条测试数据")
        except Exception as e:
            print(f"插入测试数据失败: {str(e)}")

if __name__ == "__main__":
    init_test_data()