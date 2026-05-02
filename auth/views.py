from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from . import auth
from models import User
from app import db


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        user = User.query.filter_by(username=username).first()
        if user is None or not user.verify_password(password):
            flash('用户名或密码错误！', 'danger')
            return redirect(url_for('auth.login'))
        
        login_user(user, remember=remember)
        flash('登录成功！', 'success')
        next_page = request.args.get('next')
        return redirect(next_page or url_for('main.index'))
    
    return render_template('login.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('您已成功登出！', 'info')
    return redirect(url_for('auth.login'))


@auth.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    if current_user.role not in ['admin', 'manager']:
        flash('您没有权限注册新用户！', 'danger')
        return redirect(url_for('main.index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        name = request.form.get('name')
        phone = request.form.get('phone')
        role = request.form.get('role')
        
        if password != confirm_password:
            flash('两次输入的密码不一致！', 'danger')
            return redirect(url_for('auth.register'))
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在！', 'danger')
            return redirect(url_for('auth.register'))
        
        user = User(
            username=username,
            name=name,
            phone=phone,
            role=role
        )
        user.password = password
        db.session.add(user)
        db.session.commit()
        
        flash('用户注册成功！', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('register.html')
