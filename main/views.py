from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from . import main
from models import Room, CleaningTask, MaintenanceRequest, User, RoomCheck, ItemStock, LinenItem, ServiceRecord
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
    items = ItemStock.query.all()
    low_stock_items = ItemStock.query.filter(ItemStock.stock_quantity < ItemStock.min_stock).all()
    return render_template('inventory.html', items=items, low_stock_items=low_stock_items)


@main.route('/inventory/add', methods=['POST'])
@login_required
def add_inventory_item():
    name = request.form.get('name')
    category = request.form.get('category')
    unit = request.form.get('unit')
    stock_quantity = int(request.form.get('stock_quantity', 0))
    min_stock = int(request.form.get('min_stock', 20))
    price = float(request.form.get('price', 0))
    
    item = ItemStock(
        name=name,
        category=category,
        unit=unit,
        stock_quantity=stock_quantity,
        min_stock=min_stock,
        price=price
    )
    db.session.add(item)
    db.session.commit()
    flash('库存物品添加成功！', 'success')
    return redirect(url_for('main.inventory'))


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
