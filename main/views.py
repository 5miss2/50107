from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from . import main
from models import Room, CleaningTask, MaintenanceRequest, User, RoomCheck, ItemStock, ItemCategory, InventoryTransaction, LinenItem, ServiceRecord
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func


@main.route('/')
@login_required
def index():
    rooms_count = Room.query.count()
    occupied_rooms = Room.query.filter_by(status='occupied').count()
    vacant_rooms = Room.query.filter_by(status='vacant').count()
    cleaning_rooms = Room.query.filter_by(status='cleaning').count()
    maintenance_rooms = Room.query.filter_by(status='maintenance').count()
    
    pending_tasks = CleaningTask.query.filter_by(status='pending').count()
    in_progress_tasks = CleaningTask.query.filter_by(status='in_progress').count()
    completed_tasks = CleaningTask.query.filter_by(status='completed').count()
    
    pending_maintenance = MaintenanceRequest.query.filter_by(status='pending').count()
    in_progress_maintenance = MaintenanceRequest.query.filter_by(status='in_progress').count()
    
    recent_activities = ServiceRecord.query.order_by(ServiceRecord.created_at.desc()).limit(10).all()
    
    return render_template('index.html', 
                           rooms_count=rooms_count,
                           occupied_rooms=occupied_rooms,
                           vacant_rooms=vacant_rooms,
                           cleaning_rooms=cleaning_rooms,
                           maintenance_rooms=maintenance_rooms,
                           pending_tasks=pending_tasks,
                           in_progress_tasks=in_progress_tasks,
                           completed_tasks=completed_tasks,
                           pending_maintenance=pending_maintenance,
                           in_progress_maintenance=in_progress_maintenance,
                           recent_activities=recent_activities)


@main.route('/rooms')
@login_required
def rooms():
    rooms = Room.query.order_by(Room.room_number).all()
    return render_template('rooms.html', rooms=rooms)


@main.route('/rooms/<int:id>')
@login_required
def room_detail(id):
    room = Room.query.get_or_404(id)
    recent_tasks = CleaningTask.query.filter_by(room_id=id).order_by(CleaningTask.created_at.desc()).limit(5).all()
    recent_maintenance = MaintenanceRequest.query.filter_by(room_id=id).order_by(MaintenanceRequest.created_at.desc()).limit(5).all()
    recent_checks = RoomCheck.query.filter_by(room_id=id).order_by(RoomCheck.created_at.desc()).limit(5).all()
    
    return render_template('room_detail.html', 
                           room=room,
                           recent_tasks=recent_tasks,
                           recent_maintenance=recent_maintenance,
                           recent_checks=recent_checks)


@main.route('/rooms/add', methods=['GET', 'POST'])
@login_required
def add_room():
    if request.method == 'POST':
        room = Room(
            room_number=request.form.get('room_number'),
            floor=request.form.get('floor'),
            room_type=request.form.get('room_type'),
            notes=request.form.get('notes')
        )
        db.session.add(room)
        db.session.commit()
        flash('房间添加成功！', 'success')
        return redirect(url_for('main.rooms'))
    return render_template('add_room.html')


@main.route('/rooms/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_room(id):
    room = Room.query.get_or_404(id)
    if request.method == 'POST':
        room.room_number = request.form.get('room_number')
        room.floor = request.form.get('floor')
        room.room_type = request.form.get('room_type')
        room.status = request.form.get('status')
        room.notes = request.form.get('notes')
        db.session.commit()
        flash('房间信息更新成功！', 'success')
        return redirect(url_for('main.room_detail', id=room.id))
    return render_template('edit_room.html', room=room)


@main.route('/rooms/<int:id>/status', methods=['POST'])
@login_required
def update_room_status(id):
    room = Room.query.get_or_404(id)
    new_status = request.form.get('status')
    if new_status in ['vacant', 'occupied', 'cleaning', 'maintenance', 'checked']:
        room.status = new_status
        db.session.commit()
        flash('房间状态更新成功！', 'success')
    return redirect(url_for('main.room_detail', id=room.id))


@main.route('/cleaning-tasks')
@login_required
def cleaning_tasks():
    if current_user.role == 'cleaner':
        tasks = CleaningTask.query.filter_by(cleaner_id=current_user.id).order_by(CleaningTask.created_at.desc()).all()
    else:
        tasks = CleaningTask.query.order_by(CleaningTask.created_at.desc()).all()
    rooms = Room.query.all()
    cleaners = User.query.filter_by(role='cleaner').all()
    return render_template('cleaning_tasks.html', tasks=tasks, rooms=rooms, cleaners=cleaners)


@main.route('/cleaning-tasks/add', methods=['POST'])
@login_required
def add_cleaning_task():
    room_id = request.form.get('room_id')
    task_type = request.form.get('task_type')
    priority = request.form.get('priority', 'normal')
    
    task = CleaningTask(
        room_id=room_id,
        task_type=task_type,
        priority=priority,
        status='pending'
    )
    db.session.add(task)
    db.session.commit()
    flash('清扫任务创建成功！', 'success')
    return redirect(url_for('main.cleaning_tasks'))


@main.route('/cleaning-tasks/<int:id>/assign', methods=['POST'])
@login_required
def assign_cleaning_task(id):
    task = CleaningTask.query.get_or_404(id)
    cleaner_id = request.form.get('cleaner_id')
    if cleaner_id:
        task.cleaner_id = cleaner_id
        task.status = 'assigned'
        task.assigned_at = datetime.utcnow()
        db.session.commit()
        flash('清扫任务已分配！', 'success')
    return redirect(url_for('main.cleaning_tasks'))


@main.route('/cleaning-tasks/<int:id>/start', methods=['POST'])
@login_required
def start_cleaning_task(id):
    task = CleaningTask.query.get_or_404(id)
    if task.cleaner_id == current_user.id or current_user.role in ['admin', 'manager']:
        task.status = 'in_progress'
        task.started_at = datetime.utcnow()
        db.session.commit()
        flash('清扫任务已开始！', 'success')
    return redirect(url_for('main.cleaning_tasks'))


@main.route('/cleaning-tasks/<int:id>/complete', methods=['POST'])
@login_required
def complete_cleaning_task(id):
    task = CleaningTask.query.get_or_404(id)
    if task.cleaner_id == current_user.id or current_user.role in ['admin', 'manager']:
        task.status = 'completed'
        task.completed_at = datetime.utcnow()
        
        room = Room.query.get(task.room_id)
        room.status = 'checked'
        room.last_cleaned = datetime.utcnow()
        
        service_record = ServiceRecord(
            room_id=task.room_id,
            user_id=task.cleaner_id,
            service_type='cleaning',
            description=f'{task.task_type}清扫任务',
            duration_minutes=int((task.completed_at - task.started_at).total_seconds() / 60) if task.started_at else 0
        )
        db.session.add(service_record)
        db.session.commit()
        flash('清扫任务已完成！', 'success')
    return redirect(url_for('main.cleaning_tasks'))


@main.route('/maintenance-requests')
@login_required
def maintenance_requests():
    if current_user.role == 'maintainer':
        requests = MaintenanceRequest.query.filter_by(maintainer_id=current_user.id).order_by(MaintenanceRequest.created_at.desc()).all()
    else:
        requests = MaintenanceRequest.query.order_by(MaintenanceRequest.created_at.desc()).all()
    rooms = Room.query.all()
    maintainers = User.query.filter_by(role='maintainer').all()
    return render_template('maintenance_requests.html', requests=requests, rooms=rooms, maintainers=maintainers)


@main.route('/maintenance-requests/add', methods=['POST'])
@login_required
def add_maintenance_request():
    room_id = request.form.get('room_id')
    category = request.form.get('category')
    priority = request.form.get('priority', 'normal')
    title = request.form.get('title')
    description = request.form.get('description')
    
    request = MaintenanceRequest(
        room_id=room_id,
        reporter_id=current_user.id,
        category=category,
        priority=priority,
        title=title,
        description=description,
        status='pending'
    )
    db.session.add(request)
    db.session.commit()
    flash('维修报修已创建！', 'success')
    return redirect(url_for('main.maintenance_requests'))


@main.route('/maintenance-requests/<int:id>/assign', methods=['POST'])
@login_required
def assign_maintenance_request(id):
    request = MaintenanceRequest.query.get_or_404(id)
    maintainer_id = request.form.get('maintainer_id')
    if maintainer_id:
        request.maintainer_id = maintainer_id
        request.status = 'assigned'
        request.assigned_at = datetime.utcnow()
        db.session.commit()
        flash('维修任务已分配！', 'success')
    return redirect(url_for('main.maintenance_requests'))


@main.route('/maintenance-requests/<int:id>/start', methods=['POST'])
@login_required
def start_maintenance_request(id):
    request = MaintenanceRequest.query.get_or_404(id)
    if request.maintainer_id == current_user.id or current_user.role in ['admin', 'manager']:
        request.status = 'in_progress'
        request.started_at = datetime.utcnow()
        db.session.commit()
        flash('维修任务已开始！', 'success')
    return redirect(url_for('main.maintenance_requests'))


@main.route('/maintenance-requests/<int:id>/complete', methods=['POST'])
@login_required
def complete_maintenance_request(id):
    request = MaintenanceRequest.query.get_or_404(id)
    if request.maintainer_id == current_user.id or current_user.role in ['admin', 'manager']:
        request.status = 'completed'
        request.completed_at = datetime.utcnow()
        request.actual_cost = float(request.form.get('actual_cost', 0))
        
        room = Room.query.get(request.room_id)
        room.status = 'vacant'
        
        service_record = ServiceRecord(
            room_id=request.room_id,
            user_id=request.maintainer_id,
            service_type='maintenance',
            description=f'{request.category}维修 - {request.title}',
            duration_minutes=int((request.completed_at - request.started_at).total_seconds() / 60) if request.started_at else 0,
            cost=request.actual_cost
        )
        db.session.add(service_record)
        db.session.commit()
        flash('维修任务已完成！', 'success')
    return redirect(url_for('main.maintenance_requests'))


@main.route('/linen-management')
@login_required
def linen_management():
    linen_items = LinenItem.query.all()
    recent_usages = db.session.query(
        LinenItem.name,
        func.sum(LinenUsage.quantity).label('total_used')
    ).join(LinenUsage).group_by(LinenItem.id).all()
    return render_template('linen_management.html', linen_items=linen_items, recent_usages=recent_usages)


@main.route('/linen-management/add', methods=['POST'])
@login_required
def add_linen_item():
    name = request.form.get('name')
    category = request.form.get('category')
    unit = request.form.get('unit')
    stock_quantity = int(request.form.get('stock_quantity', 0))
    min_stock = int(request.form.get('min_stock', 10))
    
    item = LinenItem(
        name=name,
        category=category,
        unit=unit,
        stock_quantity=stock_quantity,
        min_stock=min_stock
    )
    db.session.add(item)
    db.session.commit()
    flash('布草物品添加成功！', 'success')
    return redirect(url_for('main.linen_management'))


@main.route('/inventory')
@login_required
def inventory():
    items = ItemStock.query.filter_by(is_active=True).order_by(ItemStock.created_at.desc()).all()
    categories = ItemCategory.query.filter_by(is_active=True).all()
    
    total_items = ItemStock.query.filter_by(is_active=True).count()
    out_of_stock_items = ItemStock.query.filter(
        ItemStock.is_active == True,
        ItemStock.stock_quantity == 0
    ).all()
    critical_stock_items = ItemStock.query.filter(
        ItemStock.is_active == True,
        ItemStock.stock_quantity > 0,
        ItemStock.stock_quantity < ItemStock.min_stock * 0.5
    ).all()
    low_stock_items = ItemStock.query.filter(
        ItemStock.is_active == True,
        ItemStock.stock_quantity >= ItemStock.min_stock * 0.5,
        ItemStock.stock_quantity < ItemStock.min_stock
    ).all()
    over_stock_items = ItemStock.query.filter(
        ItemStock.is_active == True,
        ItemStock.stock_quantity > ItemStock.max_stock
    ).all()
    
    total_value = db.session.query(
        func.sum(ItemStock.stock_quantity * ItemStock.cost_price)
    ).filter_by(is_active=True).scalar() or 0
    
    recent_transactions = InventoryTransaction.query.order_by(
        InventoryTransaction.created_at.desc()
    ).limit(20).all()
    
    return render_template('inventory.html', 
                           items=items,
                           categories=categories,
                           total_items=total_items,
                           critical_stock_items=critical_stock_items,
                           low_stock_items=low_stock_items,
                           out_of_stock_items=out_of_stock_items,
                           over_stock_items=over_stock_items,
                           total_value=total_value,
                           recent_transactions=recent_transactions)


@main.route('/inventory/add', methods=['POST'])
@login_required
def add_inventory_item():
    if current_user.role not in ['admin', 'manager']:
        flash('您没有权限添加物品！', 'danger')
        return redirect(url_for('main.inventory'))
    
    name = request.form.get('name')
    code = request.form.get('code')
    category = request.form.get('category')
    category_id = request.form.get('category_id')
    specification = request.form.get('specification')
    unit = request.form.get('unit', '个')
    stock_quantity = int(request.form.get('stock_quantity', 0))
    min_stock = int(request.form.get('min_stock', 20))
    max_stock = int(request.form.get('max_stock', 200))
    price = float(request.form.get('price', 0))
    cost_price = float(request.form.get('cost_price', 0))
    supplier = request.form.get('supplier')
    location = request.form.get('location')
    
    if ItemStock.query.filter_by(code=code).first():
        flash('物品编码已存在！', 'danger')
        return redirect(url_for('main.inventory'))
    
    item = ItemStock(
        name=name,
        code=code,
        category=category,
        category_id=category_id if category_id else None,
        specification=specification,
        unit=unit,
        stock_quantity=stock_quantity,
        min_stock=min_stock,
        max_stock=max_stock,
        price=price,
        cost_price=cost_price,
        supplier=supplier,
        location=location
    )
    db.session.add(item)
    db.session.commit()
    
    if stock_quantity > 0:
        transaction = InventoryTransaction(
            item_id=item.id,
            transaction_type='initial',
            transaction_direction='in',
            quantity=stock_quantity,
            before_quantity=0,
            after_quantity=stock_quantity,
            unit_price=cost_price,
            total_amount=stock_quantity * cost_price,
            operator_id=current_user.id,
            notes='初始库存'
        )
        db.session.add(transaction)
        db.session.commit()
    
    flash('库存物品添加成功！', 'success')
    return redirect(url_for('main.inventory'))


@main.route('/inventory/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_inventory_item(id):
    item = ItemStock.query.get_or_404(id)
    categories = ItemCategory.query.filter_by(is_active=True).all()
    
    if request.method == 'POST':
        if current_user.role not in ['admin', 'manager']:
            flash('您没有权限编辑物品！', 'danger')
            return redirect(url_for('main.inventory'))
        
        item.name = request.form.get('name')
        item.code = request.form.get('code')
        item.category = request.form.get('category')
        item.category_id = request.form.get('category_id')
        item.specification = request.form.get('specification')
        item.unit = request.form.get('unit', '个')
        item.min_stock = int(request.form.get('min_stock', 20))
        item.max_stock = int(request.form.get('max_stock', 200))
        item.price = float(request.form.get('price', 0))
        item.cost_price = float(request.form.get('cost_price', 0))
        item.supplier = request.form.get('supplier')
        item.location = request.form.get('location')
        
        db.session.commit()
        flash('物品信息更新成功！', 'success')
        return redirect(url_for('main.inventory'))
    
    return render_template('edit_inventory_item.html', item=item, categories=categories)


@main.route('/inventory/<int:id>/delete', methods=['POST'])
@login_required
def delete_inventory_item(id):
    if current_user.role not in ['admin', 'manager']:
        flash('您没有权限删除物品！', 'danger')
        return redirect(url_for('main.inventory'))
    
    item = ItemStock.query.get_or_404(id)
    item.is_active = False
    db.session.commit()
    flash('物品已停用！', 'success')
    return redirect(url_for('main.inventory'))


@main.route('/inventory/stock-in', methods=['POST'])
@login_required
def stock_in():
    if current_user.role not in ['admin', 'manager']:
        flash('您没有权限执行入库操作！', 'danger')
        return redirect(url_for('main.inventory'))
    
    item_id = request.form.get('item_id')
    quantity = int(request.form.get('quantity', 0))
    unit_price = float(request.form.get('unit_price', 0))
    reference_no = request.form.get('reference_no')
    notes = request.form.get('notes')
    
    if quantity <= 0:
        flash('入库数量必须大于0！', 'danger')
        return redirect(url_for('main.inventory'))
    
    item = ItemStock.query.get_or_404(item_id)
    before_quantity = item.stock_quantity
    after_quantity = before_quantity + quantity
    
    item.stock_quantity = after_quantity
    item.last_restocked_at = datetime.utcnow()
    
    transaction = InventoryTransaction(
        item_id=item.id,
        transaction_type='purchase',
        transaction_direction='in',
        quantity=quantity,
        before_quantity=before_quantity,
        after_quantity=after_quantity,
        unit_price=unit_price,
        total_amount=quantity * unit_price,
        reference_no=reference_no,
        operator_id=current_user.id,
        notes=notes
    )
    db.session.add(transaction)
    
    service_record = ServiceRecord(
        room_id=None,
        user_id=current_user.id,
        service_type='supplies',
        description=f'{item.name} 入库 {quantity} {item.unit}',
        duration_minutes=0,
        cost=quantity * unit_price
    )
    db.session.add(service_record)
    
    db.session.commit()
    
    flash(f'{item.name} 入库成功！数量: {quantity} {item.unit}', 'success')
    return redirect(url_for('main.inventory'))


@main.route('/inventory/stock-out', methods=['POST'])
@login_required
def stock_out():
    if current_user.role not in ['admin', 'manager', 'cleaner']:
        flash('您没有权限执行出库操作！', 'danger')
        return redirect(url_for('main.inventory'))
    
    item_id = request.form.get('item_id')
    quantity = int(request.form.get('quantity', 0))
    room_id = request.form.get('room_id')
    notes = request.form.get('notes')
    
    if quantity <= 0:
        flash('出库数量必须大于0！', 'danger')
        return redirect(url_for('main.inventory'))
    
    item = ItemStock.query.get_or_404(item_id)
    
    if item.stock_quantity < quantity:
        flash(f'库存不足！当前库存: {item.stock_quantity} {item.unit}', 'danger')
        return redirect(url_for('main.inventory'))
    
    before_quantity = item.stock_quantity
    after_quantity = before_quantity - quantity
    
    item.stock_quantity = after_quantity
    
    transaction = InventoryTransaction(
        item_id=item.id,
        transaction_type='usage',
        transaction_direction='out',
        quantity=quantity,
        before_quantity=before_quantity,
        after_quantity=after_quantity,
        unit_price=item.cost_price,
        total_amount=quantity * item.cost_price,
        operator_id=current_user.id,
        room_id=room_id if room_id else None,
        notes=notes
    )
    db.session.add(transaction)
    
    room = Room.query.get(room_id) if room_id else None
    service_record = ServiceRecord(
        room_id=room_id if room_id else None,
        user_id=current_user.id,
        service_type='supplies',
        description=f'{item.name} 出库 {quantity} {item.unit}' + (f' - 房间 {room.room_number}' if room else ''),
        duration_minutes=0,
        cost=quantity * item.cost_price
    )
    db.session.add(service_record)
    
    db.session.commit()
    
    flash(f'{item.name} 出库成功！数量: {quantity} {item.unit}', 'success')
    return redirect(url_for('main.inventory'))


@main.route('/inventory/adjust', methods=['POST'])
@login_required
def adjust_stock():
    if current_user.role not in ['admin', 'manager']:
        flash('您没有权限执行库存调整！', 'danger')
        return redirect(url_for('main.inventory'))
    
    item_id = request.form.get('item_id')
    new_quantity = int(request.form.get('new_quantity', 0))
    notes = request.form.get('notes')
    
    if new_quantity < 0:
        flash('库存数量不能为负数！', 'danger')
        return redirect(url_for('main.inventory'))
    
    item = ItemStock.query.get_or_404(item_id)
    before_quantity = item.stock_quantity
    
    if before_quantity == new_quantity:
        flash('库存数量未变化！', 'info')
        return redirect(url_for('main.inventory'))
    
    quantity_diff = abs(new_quantity - before_quantity)
    direction = 'in' if new_quantity > before_quantity else 'out'
    
    item.stock_quantity = new_quantity
    
    transaction = InventoryTransaction(
        item_id=item.id,
        transaction_type='adjustment',
        transaction_direction=direction,
        quantity=quantity_diff,
        before_quantity=before_quantity,
        after_quantity=new_quantity,
        unit_price=item.cost_price,
        total_amount=quantity_diff * item.cost_price,
        operator_id=current_user.id,
        notes=notes or '库存调整'
    )
    db.session.add(transaction)
    
    db.session.commit()
    
    flash(f'{item.name} 库存调整成功！从 {before_quantity} 调整为 {new_quantity} {item.unit}', 'success')
    return redirect(url_for('main.inventory'))


@main.route('/inventory/transactions')
@login_required
def inventory_transactions():
    page = request.args.get('page', 1, type=int)
    item_id = request.args.get('item_id', type=int)
    transaction_type = request.args.get('type')
    
    query = InventoryTransaction.query
    
    if item_id:
        query = query.filter_by(item_id=item_id)
    if transaction_type:
        query = query.filter_by(transaction_type=transaction_type)
    
    pagination = query.order_by(
        InventoryTransaction.created_at.desc()
    ).paginate(page=page, per_page=20, error_out=False)
    
    transactions = pagination.items
    items = ItemStock.query.filter_by(is_active=True).all()
    
    return render_template('inventory_transactions.html',
                           transactions=transactions,
                           pagination=pagination,
                           items=items,
                           item_id=item_id,
                           transaction_type=transaction_type)


@main.route('/inventory/categories')
@login_required
def inventory_categories():
    if current_user.role not in ['admin', 'manager']:
        flash('您没有权限查看分类管理！', 'danger')
        return redirect(url_for('main.inventory'))
    
    categories = ItemCategory.query.filter_by(is_active=True).all()
    return render_template('inventory_categories.html', categories=categories)


@main.route('/inventory/categories/add', methods=['POST'])
@login_required
def add_inventory_category():
    if current_user.role not in ['admin', 'manager']:
        flash('您没有权限添加分类！', 'danger')
        return redirect(url_for('main.inventory_categories'))
    
    name = request.form.get('name')
    code = request.form.get('code')
    description = request.form.get('description')
    parent_id = request.form.get('parent_id')
    
    if ItemCategory.query.filter_by(code=code).first():
        flash('分类编码已存在！', 'danger')
        return redirect(url_for('main.inventory_categories'))
    
    category = ItemCategory(
        name=name,
        code=code,
        description=description,
        parent_id=parent_id if parent_id else None
    )
    db.session.add(category)
    db.session.commit()
    
    flash('分类添加成功！', 'success')
    return redirect(url_for('main.inventory_categories'))


@main.route('/inventory/categories/<int:id>/delete', methods=['POST'])
@login_required
def delete_inventory_category(id):
    if current_user.role not in ['admin', 'manager']:
        flash('您没有权限删除分类！', 'danger')
        return redirect(url_for('main.inventory_categories'))
    
    category = ItemCategory.query.get_or_404(id)
    
    if category.items.count() > 0:
        flash('该分类下还有物品，无法删除！', 'danger')
        return redirect(url_for('main.inventory_categories'))
    
    if category.children.count() > 0:
        flash('该分类下还有子分类，无法删除！', 'danger')
        return redirect(url_for('main.inventory_categories'))
    
    category.is_active = False
    db.session.commit()
    
    flash('分类已停用！', 'success')
    return redirect(url_for('main.inventory_categories'))


@main.route('/room-checks')
@login_required
def room_checks():
    checks = RoomCheck.query.order_by(RoomCheck.created_at.desc()).all()
    rooms = Room.query.all()
    return render_template('room_checks.html', checks=checks, rooms=rooms)


@main.route('/room-checks/add', methods=['POST'])
@login_required
def add_room_check():
    room_id = request.form.get('room_id')
    check_type = request.form.get('check_type')
    cleanliness_score = int(request.form.get('cleanliness_score', 0))
    maintenance_score = int(request.form.get('maintenance_score', 0))
    supplies_score = int(request.form.get('supplies_score', 0))
    issues = request.form.get('issues')
    recommendations = request.form.get('recommendations')
    
    overall_score = (cleanliness_score + maintenance_score + supplies_score) // 3
    status = 'passed' if overall_score >= 7 else 'failed'
    
    check = RoomCheck(
        room_id=room_id,
        checker_id=current_user.id,
        check_type=check_type,
        status=status,
        cleanliness_score=cleanliness_score,
        maintenance_score=maintenance_score,
        supplies_score=supplies_score,
        overall_score=overall_score,
        issues=issues,
        recommendations=recommendations,
        checked_at=datetime.utcnow()
    )
    
    room = Room.query.get(room_id)
    room.last_checked = datetime.utcnow()
    
    db.session.add(check)
    db.session.commit()
    flash('查房记录已创建！', 'success')
    return redirect(url_for('main.room_checks'))


@main.route('/statistics')
@login_required
def statistics():
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    total_cleaning_tasks = CleaningTask.query.count()
    completed_cleaning_tasks = CleaningTask.query.filter_by(status='completed').count()
    
    total_maintenance_requests = MaintenanceRequest.query.count()
    completed_maintenance_requests = MaintenanceRequest.query.filter_by(status='completed').count()
    
    today_cleaning = CleaningTask.query.filter(
        func.date(CleaningTask.created_at) == today
    ).count()
    
    week_cleaning = CleaningTask.query.filter(
        func.date(CleaningTask.created_at) >= week_ago
    ).count()
    
    month_cleaning = CleaningTask.query.filter(
        func.date(CleaningTask.created_at) >= month_ago
    ).count()
    
    today_maintenance = MaintenanceRequest.query.filter(
        func.date(MaintenanceRequest.created_at) == today
    ).count()
    
    week_maintenance = MaintenanceRequest.query.filter(
        func.date(MaintenanceRequest.created_at) >= week_ago
    ).count()
    
    month_maintenance = MaintenanceRequest.query.filter(
        func.date(MaintenanceRequest.created_at) >= month_ago
    ).count()
    
    room_type_stats = db.session.query(
        Room.room_type,
        func.count(Room.id).label('count')
    ).group_by(Room.room_type).all()
    
    room_status_stats = db.session.query(
        Room.status,
        func.count(Room.id).label('count')
    ).group_by(Room.status).all()
    
    recent_activities = ServiceRecord.query.order_by(ServiceRecord.created_at.desc()).limit(20).all()
    
    return render_template('statistics.html',
                           total_cleaning_tasks=total_cleaning_tasks,
                           completed_cleaning_tasks=completed_cleaning_tasks,
                           total_maintenance_requests=total_maintenance_requests,
                           completed_maintenance_requests=completed_maintenance_requests,
                           today_cleaning=today_cleaning,
                           week_cleaning=week_cleaning,
                           month_cleaning=month_cleaning,
                           today_maintenance=today_maintenance,
                           week_maintenance=week_maintenance,
                           month_maintenance=month_maintenance,
                           room_type_stats=room_type_stats,
                           room_status_stats=room_status_stats,
                           recent_activities=recent_activities)
