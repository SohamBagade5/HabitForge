from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Habit, HabitSession, Badge
from datetime import datetime, timedelta

habits = Blueprint('habits', __name__)

ICONS   = ['📚','🏃','💧','🧘','🎸','🍎','💪','🎨','✍️','🧠','🌿','💤','🏋️','🚴','🎯','🔥','⭐','🌟','🏆','🎵']
COLORS  = ['#6c63ff','#ff6584','#43c6ac','#4facfe','#f093fb','#ffd200','#38ef7d','#ff9a44','#43e97b','#fa709a']

@habits.route('/habits')
@login_required
def my_habits():
    active   = Habit.query.filter_by(user_id=current_user.id, is_active=True).all()
    archived = Habit.query.filter_by(user_id=current_user.id, is_active=False).all()
    return render_template('my_habits.html', active=active, archived=archived, icons=ICONS, colors=COLORS)

@habits.route('/habits/add', methods=['POST'])
@login_required
def add_habit():
    name = request.form.get('name','').strip()
    if not name:
        flash('Habit name required.', 'danger')
        return redirect(url_for('habits.my_habits'))
    db.session.add(Habit(
        user_id=current_user.id, name=name,
        category=request.form.get('category','custom'),
        description=request.form.get('description',''),
        icon=request.form.get('icon','✨'),
        color=request.form.get('color','#6c63ff'),
        frequency=request.form.get('frequency','daily'),
        points_reward=max(1, min(50, request.form.get('points_reward', 10, type=int))),
        requires_photo=bool(request.form.get('requires_photo')),
        requires_location=bool(request.form.get('requires_location')),
    ))
    db.session.commit()
    flash(f'Habit "{name}" created! 🎯', 'success')
    return redirect(url_for('habits.my_habits'))

@habits.route('/habits/archive/<int:habit_id>', methods=['POST'])
@login_required
def archive_habit(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('habits.my_habits'))
    habit.is_active = not habit.is_active
    db.session.commit()
    flash(f'Habit {"restored" if habit.is_active else "archived"}.', 'info')
    return redirect(url_for('habits.my_habits'))

@habits.route('/habits/delete/<int:habit_id>', methods=['POST'])
@login_required
def delete_habit(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('habits.my_habits'))
    db.session.delete(habit)
    db.session.commit()
    flash('Habit deleted.', 'info')
    return redirect(url_for('habits.my_habits'))

@habits.route('/habits/progress')
@login_required
def progress():
    user_habits = Habit.query.filter_by(user_id=current_user.id, is_active=True).all()
    monthly_data = _get_monthly_data(current_user.id)
    habit_stats = []
    for h in user_habits:
        habit_stats.append({
            'habit': h,
            'week_count': h.completions_this_week(current_user.id),
            'total': HabitSession.query.filter_by(habit_id=h.id, user_id=current_user.id).count(),
        })
    return render_template('progress.html', monthly_data=monthly_data,
                           habit_stats=habit_stats, user=current_user)

@habits.route('/badges')
@login_required
def badges():
    all_badges  = Badge.query.all()
    earned_ids  = {ub.badge_id for ub in current_user.badges}
    user_badges = {ub.badge_id: ub for ub in current_user.badges}
    return render_template('badges.html', all_badges=all_badges,
                           earned_ids=earned_ids, user_badges=user_badges)

def _get_monthly_data(user_id):
    labels, points = [], []
    for i in range(29, -1, -1):
        day = (datetime.utcnow() - timedelta(days=i)).date()
        labels.append(day.strftime('%b %d'))
        day_s = HabitSession.query.filter(
            HabitSession.user_id == user_id,
            db.func.date(HabitSession.completed_at) == day).all()
        points.append(sum(s.points_earned for s in day_s))
    return {'labels': labels, 'points': points}