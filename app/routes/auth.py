from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User

auth = Blueprint('auth', __name__)

@auth.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    return render_template('landing.html')

@auth.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    if request.method == 'POST':
        username = request.form.get('username','').strip()
        email    = request.form.get('email','').strip()
        password = request.form.get('password','')
        confirm  = request.form.get('confirm_password','')
        if not all([username, email, password]):
            flash('All fields are required.', 'danger')
            return render_template('signup.html')
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('signup.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('signup.html')
        if User.query.filter_by(username=username).first():
            flash('Username already taken.', 'danger')
            return render_template('signup.html')
        user = User(username=username, email=email,
                    password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        _seed_default_habits(user)
        flash('Account created! Welcome to HabitForge 🎉', 'success')
        return redirect(url_for('auth.signin'))
    return render_template('signup.html')

@auth.route('/signin', methods=['GET', 'POST'])
def signin():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.home'))
    if request.method == 'POST':
        email    = request.form.get('email','').strip()
        password = request.form.get('password','')
        remember = bool(request.form.get('remember'))
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=remember)
            return redirect(request.args.get('next') or url_for('dashboard.home'))
        flash('Invalid email or password.', 'danger')
    return render_template('signin.html')

@auth.route('/signout')
@login_required
def signout():
    logout_user()
    flash('Signed out successfully.', 'info')
    return redirect(url_for('auth.signin'))

@auth.route('/set-lang/<lang>')
def set_lang(lang):
    if lang in ['en', 'hi']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('auth.index'))

def _seed_default_habits(user):
    from app.models import Habit
    defaults = [
        dict(name='Morning Study', category='study', icon='📚', color='#6c63ff',
             points_reward=20, requires_photo=True, description='Study session with photo proof'),
        dict(name='Evening Run', category='exercise', icon='🏃', color='#ff6584',
             points_reward=25, requires_location=True, description='Exercise with GPS tracking'),
        dict(name='Read a Book', category='custom', icon='📖', color='#43c6ac',
             points_reward=10, description='Read for at least 20 minutes'),
        dict(name='Drink Water', category='custom', icon='💧', color='#4facfe',
             points_reward=5, description='Drink 8 glasses of water'),
    ]
    for d in defaults:
        db.session.add(Habit(user_id=user.id, **d))
    db.session.commit()