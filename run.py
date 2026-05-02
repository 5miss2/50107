import os
from app import create_app, db
from models import User, Room, LinenItem, ItemStock

app = create_app(os.getenv('FLASK_CONFIG') or 'default')


@app.shell_context_processor
def make_shell_context():
    return dict(db=db, User=User, Room=Room, LinenItem=LinenItem, ItemStock=ItemStock)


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
        
        inventory_items = [
            ItemStock(name='洗发水', category='toiletries', unit='瓶', stock_quantity=100, min_stock=20, price=5.0),
            ItemStock(name='沐浴露', category='toiletries', unit='瓶', stock_quantity=100, min_stock=20, price=5.0),
            ItemStock(name='牙刷', category='toiletries', unit='套', stock_quantity=150, min_stock=30, price=3.0),
            ItemStock(name='牙膏', category='toiletries', unit='支', stock_quantity=150, min_stock=30, price=2.0),
            ItemStock(name='梳子', category='toiletries', unit='个', stock_quantity=100, min_stock=20, price=2.0),
            ItemStock(name='香皂', category='toiletries', unit='块', stock_quantity=100, min_stock=20, price=3.0),
            ItemStock(name='矿泉水', category='minibar', unit='瓶', stock_quantity=50, min_stock=10, price=5.0),
            ItemStock(name='可乐', category='minibar', unit='听', stock_quantity=30, min_stock=10, price=8.0),
            ItemStock(name='啤酒', category='minibar', unit='听', stock_quantity=30, min_stock=10, price=10.0),
            ItemStock(name='笔记本', category='stationery', unit='本', stock_quantity=50, min_stock=10, price=2.0),
            ItemStock(name='圆珠笔', category='stationery', unit='支', stock_quantity=50, min_stock=10, price=1.0),
            ItemStock(name='信封', category='stationery', unit='个', stock_quantity=50, min_stock=10, price=0.5),
            ItemStock(name='洗洁精', category='cleaning_supplies', unit='瓶', stock_quantity=20, min_stock=5, price=15.0),
            ItemStock(name='消毒液', category='cleaning_supplies', unit='瓶', stock_quantity=20, min_stock=5, price=20.0),
            ItemStock(name='垃圾袋', category='cleaning_supplies', unit='卷', stock_quantity=30, min_stock=10, price=5.0),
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
