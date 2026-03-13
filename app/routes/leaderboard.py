from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import User, HallOfFame

leaderboard = Blueprint('leaderboard', __name__)

@leaderboard.route('/leaderboard')
@login_required
def show():
    top_users  = User.query.order_by(User.points.desc()).limit(50).all()
    top_streak = User.query.order_by(User.streak.desc()).limit(10).all()
    all_users  = User.query.order_by(User.points.desc()).all()
    user_rank  = next((i+1 for i,u in enumerate(all_users) if u.id == current_user.id), None)
    return render_template('leaderboard.html',
        top_users=top_users, top_streak=top_streak, user_rank=user_rank)

@leaderboard.route('/hall-of-fame')
@login_required
def hall_of_fame():
    records = HallOfFame.query.order_by(HallOfFame.created_at.desc()).all()
    months  = {}
    for r in records:
        months.setdefault(r.month, []).append(r)
    return render_template('hall_of_fame.html', months=months)