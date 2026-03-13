import os, base64
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app import db
from app.models import Habit, HabitSession, PendingTask
from app.routes.dashboard import _check_and_award_badges
from datetime import datetime

sessions = Blueprint('sessions', __name__)

@sessions.route('/session/study')
@login_required
def study_session():
    habits = Habit.query.filter_by(user_id=current_user.id, category='study', is_active=True).all()
    return render_template('study_session.html', habits=habits)

@sessions.route('/session/exercise')
@login_required
def exercise_session():
    habits = Habit.query.filter_by(user_id=current_user.id, category='exercise', is_active=True).all()
    return render_template('exercise_session.html', habits=habits)

@sessions.route('/session/custom/<int:habit_id>')
@login_required
def custom_session(habit_id):
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard.home'))
    return render_template('custom_session.html', habit=habit)

@sessions.route('/session/complete', methods=['POST'])
@login_required
def complete_session():
    habit_id   = request.form.get('habit_id', type=int)
    duration   = request.form.get('duration',  type=int, default=0)
    notes      = request.form.get('notes', '')
    latitude   = request.form.get('latitude',  type=float)
    longitude  = request.form.get('longitude', type=float)
    image_data = request.form.get('proof_image_data', '')
    habit = Habit.query.get_or_404(habit_id)
    if habit.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard.home'))
    proof_filename = None
    if image_data and image_data.startswith('data:image'):
        try:
            _, data = image_data.split(',', 1)
            img_bytes = base64.b64decode(data)
            filename  = f"proof_{current_user.id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}.jpg"
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'wb') as f:
                f.write(img_bytes)
            proof_filename = filename
        except Exception as e:
            flash(f'Image save error: {e}', 'warning')
    base_pts   = habit.points_reward
    streak_pts = int(base_pts * 0.5) if current_user.streak >= 30 else \
                 int(base_pts * 0.25) if current_user.streak >= 7 else 0
    total_pts  = int((base_pts + streak_pts) * current_user.active_multiplier())
    db.session.add(HabitSession(
        user_id=current_user.id, habit_id=habit_id,
        proof_image=proof_filename, latitude=latitude, longitude=longitude,
        duration_minutes=duration, notes=notes, points_earned=total_pts))
    current_user.points += total_pts
    current_user.update_streak()
    db.session.commit()
    new_badges = _check_and_award_badges(current_user)
    badge_msg  = f" + Badge: {', '.join(new_badges)}! 🏅" if new_badges else ""
    msg = f"Session complete! +{total_pts} pts"
    if streak_pts: msg += f" (🔥 streak bonus +{streak_pts})"
    msg += badge_msg
    flash(msg, 'success')
    return redirect(url_for('dashboard.home'))

@sessions.route('/gallery')
@login_required
def proof_gallery():
    photo_sessions = HabitSession.query.filter(
        HabitSession.user_id == current_user.id,
        HabitSession.proof_image != None
    ).order_by(HabitSession.completed_at.desc()).all()
    return render_template('proof_gallery.html', photo_sessions=photo_sessions)

@sessions.route('/tasks')
@login_required
def pending_tasks():
    tasks = PendingTask.query.filter_by(user_id=current_user.id)\
        .order_by(PendingTask.is_completed.asc(), PendingTask.due_date.asc().nullsfirst()).all()
    return render_template('pending_tasks.html', tasks=tasks)

@sessions.route('/tasks/add', methods=['POST'])
@login_required
def add_task():
    title = request.form.get('title','').strip()
    if not title:
        flash('Task title required.', 'danger')
        return redirect(url_for('sessions.pending_tasks'))
    due_date = None
    due_str  = request.form.get('due_date','')
    if due_str:
        try: due_date = datetime.strptime(due_str, '%Y-%m-%dT%H:%M')
        except: pass
    db.session.add(PendingTask(
        user_id=current_user.id, title=title,
        description=request.form.get('description',''),
        priority=request.form.get('priority','medium'), due_date=due_date))
    db.session.commit()
    flash('Task added!', 'success')
    return redirect(url_for('sessions.pending_tasks'))

@sessions.route('/tasks/complete/<int:task_id>', methods=['POST'])
@login_required
def complete_task(task_id):
    task = PendingTask.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('sessions.pending_tasks'))
    task.is_completed = True
    task.completed_at = datetime.utcnow()
    current_user.points += 5
    db.session.commit()
    flash('Task done! +5 pts ✅', 'success')
    return redirect(url_for('sessions.pending_tasks'))

@sessions.route('/tasks/delete/<int:task_id>', methods=['POST'])
@login_required
def delete_task(task_id):
    task = PendingTask.query.get_or_404(task_id)
    if task.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('sessions.pending_tasks'))
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted.', 'info')
    return redirect(url_for('sessions.pending_tasks'))

@sessions.route('/pomodoro')
@login_required
def pomodoro():
    return render_template('pomodoro.html')