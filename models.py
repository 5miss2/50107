from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, index=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20))  # admin, manager, cleaner, maintainer
    name = db.Column(db.String(64))
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    cleaning_tasks = db.relationship('CleaningTask', backref='cleaner', lazy='dynamic')
    maintenance_tasks = db.relationship('MaintenanceRequest', foreign_keys='MaintenanceRequest.maintainer_id', backref='maintainer', lazy='dynamic')
    reported_maintenance = db.relationship('MaintenanceRequest', foreign_keys='MaintenanceRequest.reporter_id', backref='reporter', lazy='dynamic')

    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')

    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password)

    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)


class Room(db.Model):
    __tablename__ = 'rooms'
    id = db.Column(db.Integer, primary_key=True)
    room_number = db.Column(db.String(10), unique=True, index=True)
    floor = db.Column(db.Integer)
    room_type = db.Column(db.String(20))  # single, double, suite
    status = db.Column(db.String(20), default='vacant')  # vacant, occupied, cleaning, maintenance, checked
    last_cleaned = db.Column(db.DateTime)
    last_checked = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    cleaning_tasks = db.relationship('CleaningTask', backref='room', lazy='dynamic')
    maintenance_requests = db.relationship('MaintenanceRequest', backref='room', lazy='dynamic')
    room_checks = db.relationship('RoomCheck', backref='room', lazy='dynamic')


class CleaningTask(db.Model):
    __tablename__ = 'cleaning_tasks'
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'))
    cleaner_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    task_type = db.Column(db.String(20))  # daily, checkout, deep
    priority = db.Column(db.String(10), default='normal')  # normal, urgent
    status = db.Column(db.String(20), default='pending')  # pending, assigned, in_progress, completed, checked
    assigned_at = db.Column(db.DateTime)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    checked_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    linen_usages = db.relationship('LinenUsage', backref='task', lazy='dynamic')


class LinenItem(db.Model):
    __tablename__ = 'linen_items'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    category = db.Column(db.String(20))  # bed, bath, table
    unit = db.Column(db.String(10))
    stock_quantity = db.Column(db.Integer, default=0)
    min_stock = db.Column(db.Integer, default=10)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    linen_usages = db.relationship('LinenUsage', backref='item', lazy='dynamic')


class LinenUsage(db.Model):
    __tablename__ = 'linen_usages'
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('cleaning_tasks.id'))
    item_id = db.Column(db.Integer, db.ForeignKey('linen_items.id'))
    quantity = db.Column(db.Integer)
    usage_type = db.Column(db.String(20))  # replace, add
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class MaintenanceRequest(db.Model):
    __tablename__ = 'maintenance_requests'
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'))
    reporter_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    maintainer_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    category = db.Column(db.String(20))  # electrical, plumbing, hvac, furniture, other
    priority = db.Column(db.String(10), default='normal')  # normal, urgent, emergency
    status = db.Column(db.String(20), default='pending')  # pending, assigned, in_progress, completed, verified
    title = db.Column(db.String(100))
    description = db.Column(db.Text)
    assigned_at = db.Column(db.DateTime)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    verified_at = db.Column(db.DateTime)
    estimated_cost = db.Column(db.Float, default=0)
    actual_cost = db.Column(db.Float, default=0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ItemStock(db.Model):
    __tablename__ = 'item_stocks'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    category = db.Column(db.String(20))  # toiletries, stationery, minibar, cleaning_supplies
    unit = db.Column(db.String(10))
    stock_quantity = db.Column(db.Integer, default=0)
    min_stock = db.Column(db.Integer, default=20)
    price = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    item_usages = db.relationship('ItemUsage', backref='item', lazy='dynamic')


class ItemUsage(db.Model):
    __tablename__ = 'item_usages'
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('item_stocks.id'))
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    quantity = db.Column(db.Integer)
    usage_type = db.Column(db.String(20))  # use, restock, transfer
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class RoomCheck(db.Model):
    __tablename__ = 'room_checks'
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'))
    checker_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    check_type = db.Column(db.String(20))  # cleaning_check, maintenance_check, daily_check
    status = db.Column(db.String(20))  # passed, failed, pending
    cleanliness_score = db.Column(db.Integer)
    maintenance_score = db.Column(db.Integer)
    supplies_score = db.Column(db.Integer)
    overall_score = db.Column(db.Integer)
    issues = db.Column(db.Text)
    recommendations = db.Column(db.Text)
    checked_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class ServiceRecord(db.Model):
    __tablename__ = 'service_records'
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    service_type = db.Column(db.String(30))  # cleaning, maintenance, linen, supplies
    description = db.Column(db.Text)
    duration_minutes = db.Column(db.Integer)
    cost = db.Column(db.Float, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
