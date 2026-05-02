import os
from app import create_app, db
from models import User, Room, LinenItem, ItemStock, ItemCategory

app = create_app(os.getenv('FLASK_CONFIG') or 'default')


@app.shell_context_processor
def make_shell_context():
    return dict(db=db, User=User, Room=Room, LinenItem=LinenItem, ItemStock=ItemStock, ItemCategory=ItemCategory)


def init_database():
    """Initialize the database."""
    with app.app_context():
        db.drop_all()
        db.create_all()
        
        admin = User(
            username='admin',
            password='admin123',
            name='系统管理员',
            role='admin',
            phone='13800138000'
        )
        db.session.add(admin)
        
        manager = User(
            username='manager',
            password='manager123',
            name='客房经理',
            role='manager',
            phone='13800138001'
        )
        db.session.add(manager)
        
        cleaner1 = User(
            username='cleaner1',
            password='cleaner123',
            name='张三',
            role='cleaner',
            phone='13800138002'
        )
        db.session.add(cleaner1)
        
        cleaner2 = User(
            username='cleaner2',
            password='cleaner123',
            name='李四',
            role='cleaner',
            phone='13800138003'
        )
        db.session.add(cleaner2)
        
        maintainer1 = User(
            username='maintainer1',
            password='maintainer123',
            name='王五',
            role='maintainer',
            phone='13800138004'
        )
        db.session.add(maintainer1)
        
        rooms = [
            Room(room_number='101', floor=1, room_type='single', status='vacant'),
            Room(room_number='102', floor=1, room_type='single', status='vacant'),
            Room(room_number='103', floor=1, room_type='double', status='occupied'),
            Room(room_number='104', floor=1, room_type='double', status='vacant'),
            Room(room_number='105', floor=1, room_type='suite', status='vacant'),
            Room(room_number='201', floor=2, room_type='single', status='cleaning'),
            Room(room_number='202', floor=2, room_type='single', status='vacant'),
            Room(room_number='203', floor=2, room_type='double', status='occupied'),
            Room(room_number='204', floor=2, room_type='double', status='maintenance'),
            Room(room_number='205', floor=2, room_type='suite', status='vacant'),
            Room(room_number='301', floor=3, room_type='suite', status='vacant'),
            Room(room_number='302', floor=3, room_type='suite', status='occupied'),
        ]
        
        for room in rooms:
            db.session.add(room)
        
        linen_items = [
            LinenItem(name='床单', category='bed', unit='条', stock_quantity=50, min_stock=10),
            LinenItem(name='被套', category='bed', unit='条', stock_quantity=50, min_stock=10),
            LinenItem(name='枕套', category='bed', unit='个', stock_quantity=100, min_stock=20),
            LinenItem(name='浴巾', category='bath', unit='条', stock_quantity=80, min_stock=15),
            LinenItem(name='面巾', category='bath', unit='条', stock_quantity=80, min_stock=15),
            LinenItem(name='地巾', category='bath', unit='条', stock_quantity=40, min_stock=10),
            LinenItem(name='桌布', category='table', unit='条', stock_quantity=20, min_stock=5),
        ]
        
        for item in linen_items:
            db.session.add(item)
        
        categories = [
            ItemCategory(name='洗浴用品', code='toiletries', description='客房洗浴类用品'),
            ItemCategory(name='文具用品', code='stationery', description='客房文具类用品'),
            ItemCategory(name='迷你吧', code='minibar', description='迷你吧饮料零食'),
            ItemCategory(name='清洁用品', code='cleaning_supplies', description='清洁维护用品'),
            ItemCategory(name='维修耗材', code='maintenance', description='维修工具和耗材'),
            ItemCategory(name='办公用品', code='office', description='办公类用品'),
        ]
        
        for cat in categories:
            db.session.add(cat)
        
        db.session.flush()
        
        sub_categories = [
            ItemCategory(name='洗发水', code='shampoo', parent_id=categories[0].id, description='洗发水类'),
            ItemCategory(name='沐浴露', code='shower_gel', parent_id=categories[0].id, description='沐浴露类'),
            ItemCategory(name='口腔护理', code='oral_care', parent_id=categories[0].id, description='牙刷牙膏类'),
            ItemCategory(name='饮料', code='drinks', parent_id=categories[2].id, description='饮料类'),
            ItemCategory(name='零食', code='snacks', parent_id=categories[2].id, description='零食类'),
            ItemCategory(name='清洁剂', code='cleaners', parent_id=categories[3].id, description='清洁液类'),
            ItemCategory(name='清洁工具', code='tools', parent_id=categories[3].id, description='清洁工具类'),
        ]
        
        for sub_cat in sub_categories:
            db.session.add(sub_cat)
        
        db.session.flush()
        
        inventory_items = [
            ItemStock(name='清扬男士洗发水', code='ITEM001', category='toiletries', category_id=sub_categories[0].id, specification='50ml', unit='瓶', stock_quantity=100, min_stock=20, max_stock=200, price=5.0, cost_price=2.5, supplier='联合利华', location='A-01-01'),
            ItemStock(name='清扬女士洗发水', code='ITEM002', category='toiletries', category_id=sub_categories[0].id, specification='50ml', unit='瓶', stock_quantity=100, min_stock=20, max_stock=200, price=5.0, cost_price=2.5, supplier='联合利华', location='A-01-02'),
            ItemStock(name='多芬沐浴露', code='ITEM003', category='toiletries', category_id=sub_categories[1].id, specification='50ml', unit='瓶', stock_quantity=100, min_stock=20, max_stock=200, price=5.0, cost_price=2.5, supplier='联合利华', location='A-02-01'),
            ItemStock(name='力士沐浴露', code='ITEM004', category='toiletries', category_id=sub_categories[1].id, specification='50ml', unit='瓶', stock_quantity=100, min_stock=20, max_stock=200, price=5.0, cost_price=2.5, supplier='联合利华', location='A-02-02'),
            ItemStock(name='一次性牙刷套装', code='ITEM005', category='toiletries', category_id=sub_categories[2].id, specification='软毛', unit='套', stock_quantity=150, min_stock=30, max_stock=300, price=3.0, cost_price=1.0, supplier='本地供应商A', location='A-03-01'),
            ItemStock(name='高露洁牙膏', code='ITEM006', category='toiletries', category_id=sub_categories[2].id, specification='20g', unit='支', stock_quantity=150, min_stock=30, max_stock=300, price=2.0, cost_price=0.8, supplier='高露洁', location='A-03-02'),
            ItemStock(name='佳洁士牙膏', code='ITEM007', category='toiletries', category_id=sub_categories[2].id, specification='20g', unit='支', stock_quantity=150, min_stock=30, max_stock=300, price=2.0, cost_price=0.8, supplier='宝洁', location='A-03-03'),
            ItemStock(name='一次性梳子', code='ITEM008', category='toiletries', category_id=categories[0].id, specification='塑料', unit='个', stock_quantity=100, min_stock=20, max_stock=200, price=2.0, cost_price=0.5, supplier='本地供应商A', location='A-04-01'),
            ItemStock(name='香皂', code='ITEM009', category='toiletries', category_id=categories[0].id, specification='25g', unit='块', stock_quantity=100, min_stock=20, max_stock=200, price=3.0, cost_price=1.0, supplier='联合利华', location='A-04-02'),
            ItemStock(name='浴帽', code='ITEM010', category='toiletries', category_id=categories[0].id, specification='一次性', unit='个', stock_quantity=80, min_stock=15, max_stock=150, price=1.0, cost_price=0.3, supplier='本地供应商A', location='A-04-03'),
            ItemStock(name='剃须刀', code='ITEM011', category='toiletries', category_id=categories[0].id, specification='一次性', unit='个', stock_quantity=50, min_stock=10, max_stock=100, price=5.0, cost_price=1.5, supplier='本地供应商A', location='A-05-01'),
            ItemStock(name='矿泉水', code='ITEM012', category='minibar', category_id=sub_categories[3].id, specification='550ml', unit='瓶', stock_quantity=50, min_stock=10, max_stock=100, price=5.0, cost_price=1.5, supplier='农夫山泉', location='B-01-01'),
            ItemStock(name='可乐', code='ITEM013', category='minibar', category_id=sub_categories[3].id, specification='330ml', unit='听', stock_quantity=30, min_stock=10, max_stock=80, price=8.0, cost_price=3.0, supplier='可口可乐', location='B-01-02'),
            ItemStock(name='雪碧', code='ITEM014', category='minibar', category_id=sub_categories[3].id, specification='330ml', unit='听', stock_quantity=30, min_stock=10, max_stock=80, price=8.0, cost_price=3.0, supplier='可口可乐', location='B-01-03'),
            ItemStock(name='啤酒', code='ITEM015', category='minibar', category_id=sub_categories[3].id, specification='330ml', unit='听', stock_quantity=30, min_stock=10, max_stock=80, price=10.0, cost_price=4.0, supplier='青岛啤酒', location='B-01-04'),
            ItemStock(name='红茶', code='ITEM016', category='minibar', category_id=sub_categories[3].id, specification='330ml', unit='听', stock_quantity=20, min_stock=5, max_stock=50, price=6.0, cost_price=2.5, supplier='康师傅', location='B-01-05'),
            ItemStock(name='绿茶', code='ITEM017', category='minibar', category_id=sub_categories[3].id, specification='330ml', unit='听', stock_quantity=20, min_stock=5, max_stock=50, price=6.0, cost_price=2.5, supplier='康师傅', location='B-01-06'),
            ItemStock(name='饼干', code='ITEM018', category='minibar', category_id=sub_categories[4].id, specification='100g', unit='盒', stock_quantity=25, min_stock=8, max_stock=50, price=12.0, cost_price=5.0, supplier='奥利奥', location='B-02-01'),
            ItemStock(name='巧克力', code='ITEM019', category='minibar', category_id=sub_categories[4].id, specification='50g', unit='盒', stock_quantity=20, min_stock=5, max_stock=40, price=15.0, cost_price=6.0, supplier='德芙', location='B-02-02'),
            ItemStock(name='笔记本', code='ITEM020', category='stationery', category_id=categories[1].id, specification='32开', unit='本', stock_quantity=50, min_stock=10, max_stock=100, price=2.0, cost_price=0.8, supplier='晨光', location='C-01-01'),
            ItemStock(name='圆珠笔', code='ITEM021', category='stationery', category_id=categories[1].id, specification='黑色', unit='支', stock_quantity=50, min_stock=10, max_stock=100, price=1.0, cost_price=0.3, supplier='晨光', location='C-01-02'),
            ItemStock(name='铅笔', code='ITEM022', category='stationery', category_id=categories[1].id, specification='HB', unit='支', stock_quantity=30, min_stock=8, max_stock=60, price=1.0, cost_price=0.2, supplier='晨光', location='C-01-03'),
            ItemStock(name='信封', code='ITEM023', category='stationery', category_id=categories[1].id, specification='B6', unit='个', stock_quantity=50, min_stock=10, max_stock=100, price=0.5, cost_price=0.15, supplier='本地供应商B', location='C-01-04'),
            ItemStock(name='信纸', code='ITEM024', category='stationery', category_id=categories[1].id, specification='16开', unit='本', stock_quantity=30, min_stock=8, max_stock=60, price=2.0, cost_price=0.6, supplier='本地供应商B', location='C-01-05'),
            ItemStock(name='洗洁精', code='ITEM025', category='cleaning_supplies', category_id=sub_categories[5].id, specification='500ml', unit='瓶', stock_quantity=20, min_stock=5, max_stock=50, price=15.0, cost_price=8.0, supplier='立白', location='D-01-01'),
            ItemStock(name='消毒液', code='ITEM026', category='cleaning_supplies', category_id=sub_categories[5].id, specification='500ml', unit='瓶', stock_quantity=20, min_stock=5, max_stock=50, price=20.0, cost_price=10.0, supplier='威露士', location='D-01-02'),
            ItemStock(name='玻璃水', code='ITEM027', category='cleaning_supplies', category_id=sub_categories[5].id, specification='500ml', unit='瓶', stock_quantity=15, min_stock=5, max_stock=30, price=12.0, cost_price=5.0, supplier='蓝月亮', location='D-01-03'),
            ItemStock(name='洁厕灵', code='ITEM028', category='cleaning_supplies', category_id=sub_categories[5].id, specification='500ml', unit='瓶', stock_quantity=15, min_stock=5, max_stock=30, price=10.0, cost_price=4.0, supplier='威猛先生', location='D-01-04'),
            ItemStock(name='空气清新剂', code='ITEM029', category='cleaning_supplies', category_id=sub_categories[5].id, specification='300ml', unit='瓶', stock_quantity=15, min_stock=5, max_stock=30, price=25.0, cost_price=10.0, supplier='庄臣', location='D-01-05'),
            ItemStock(name='垃圾袋', code='ITEM030', category='cleaning_supplies', category_id=sub_categories[6].id, specification='中号', unit='卷', stock_quantity=30, min_stock=10, max_stock=60, price=5.0, cost_price=2.0, supplier='妙洁', location='D-02-01'),
            ItemStock(name='百洁布', code='ITEM031', category='cleaning_supplies', category_id=sub_categories[6].id, specification='普通', unit='块', stock_quantity=25, min_stock=8, max_stock=50, price=3.0, cost_price=1.0, supplier='3M', location='D-02-02'),
            ItemStock(name='钢丝球', code='ITEM032', category='cleaning_supplies', category_id=sub_categories[6].id, specification='不锈钢', unit='个', stock_quantity=20, min_stock=5, max_stock=40, price=2.0, cost_price=0.5, supplier='本地供应商C', location='D-02-03'),
            ItemStock(name='手套', code='ITEM033', category='cleaning_supplies', category_id=sub_categories[6].id, specification='橡胶', unit='副', stock_quantity=15, min_stock=5, max_stock=30, price=8.0, cost_price=3.0, supplier='本地供应商C', location='D-02-04'),
            ItemStock(name='拖把', code='ITEM034', category='cleaning_supplies', category_id=sub_categories[6].id, specification='平板', unit='把', stock_quantity=10, min_stock=3, max_stock=20, price=35.0, cost_price=15.0, supplier='妙洁', location='D-03-01'),
            ItemStock(name='扫帚', code='ITEM035', category='cleaning_supplies', category_id=sub_categories[6].id, specification='塑料', unit='把', stock_quantity=10, min_stock=3, max_stock=20, price=20.0, cost_price=8.0, supplier='本地供应商C', location='D-03-02'),
            ItemStock(name='簸箕', code='ITEM036', category='cleaning_supplies', category_id=sub_categories[6].id, specification='塑料', unit='个', stock_quantity=10, min_stock=3, max_stock=20, price=15.0, cost_price=6.0, supplier='本地供应商C', location='D-03-03'),
            ItemStock(name='电灯泡', code='ITEM037', category='maintenance', category_id=categories[4].id, specification='LED 5W', unit='个', stock_quantity=30, min_stock=10, max_stock=60, price=15.0, cost_price=6.0, supplier='飞利浦', location='E-01-01'),
            ItemStock(name='电池', code='ITEM038', category='maintenance', category_id=categories[4].id, specification='5号', unit='节', stock_quantity=50, min_stock=15, max_stock=100, price=3.0, cost_price=1.0, supplier='南孚', location='E-01-02'),
            ItemStock(name='保险丝', code='ITEM039', category='maintenance', category_id=categories[4].id, specification='5A', unit='个', stock_quantity=20, min_stock=8, max_stock=40, price=5.0, cost_price=2.0, supplier='本地供应商D', location='E-01-03'),
            ItemStock(name='胶带', code='ITEM040', category='maintenance', category_id=categories[4].id, specification='透明', unit='卷', stock_quantity=25, min_stock=8, max_stock=50, price=8.0, cost_price=3.0, supplier='3M', location='E-01-04'),
        ]
        
        for item in inventory_items:
            db.session.add(item)
        
        db.session.commit()
        print('Database initialized!')
        print('Default users created:')
        print('  - admin / admin123 (管理员)')
        print('  - manager / manager123 (经理)')
        print('  - cleaner1 / cleaner123 (清扫员)')
        print('  - cleaner2 / cleaner123 (清扫员)')
        print('  - maintainer1 / maintainer123 (维修员)')


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'initdb':
        init_database()
    else:
        app.run(debug=True, host='0.0.0.0', port=5000)
