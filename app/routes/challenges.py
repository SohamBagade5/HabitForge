from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Challenge, User
from datetime import datetime, timedelta

challenges = Blueprint('challenges', __name__)

@challenges.route('/challenges')
@login_required
def show():
    my_friends = current_user.friends.all()
    sent       = Challenge.query.filter_by(challenger_id=current_user.id).order_by(Challenge.start_date.desc()).all()
    received   = Challenge.query.filter_by(challenged_id=current_user.id).order_by(Challenge.start_date.desc()).all()
    return render_template('challenges.html', my_friends=my_friends,
                           sent=sent, received=received)

@challenges.route('/challenges/send', methods=['POST'])
@login_required
def send_challenge():
    friend_id  = request.form.get('friend_id', type=int)
    habit_name = request.form.get('habit_name','').strip()
    description = request.form.get('description','')
    days       = request.form.get('days', 7, type=int)
    if not friend_id or not habit_name:
        flash('Please select a friend and enter a habit name.', 'danger')
        return redirect(url_for('challenges.show'))
    end_date = datetime.utcnow() + timedelta(days=days)
    db.session.add(Challenge(
        challenger_id=current_user.id, challenged_id=friend_id,
        habit_name=habit_name, description=description,
        end_date=end_date, status='pending'))
    db.session.commit()
    flash('Challenge sent! 🥊', 'success')
    return redirect(url_for('challenges.show'))

@challenges.route('/challenges/accept/<int:challenge_id>', methods=['POST'])
@login_required
def accept_challenge(challenge_id):
    ch = Challenge.query.get_or_404(challenge_id)
    if ch.challenged_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('challenges.show'))
    ch.status = 'active'
    db.session.commit()
    flash('Challenge accepted! Let the battle begin! ⚔️', 'success')
    return redirect(url_for('challenges.show'))

@challenges.route('/challenges/log/<int:challenge_id>', methods=['POST'])
@login_required
def log_progress(challenge_id):
    ch = Challenge.query.get_or_404(challenge_id)
    if ch.status != 'active':
        flash('Challenge is not active.', 'danger')
        return redirect(url_for('challenges.show'))
    if ch.challenger_id == current_user.id:
        ch.challenger_count += 1
    elif ch.challenged_id == current_user.id:
        ch.challenged_count += 1
    else:
        flash('Access denied.', 'danger')
        return redirect(url_for('challenges.show'))
    # Check if challenge ended
    if datetime.utcnow() >= ch.end_date:
        ch.status = 'completed'
        if ch.challenger_count > ch.challenged_count:
            ch.winner_id = ch.challenger_id
            winner = User.query.get(ch.challenger_id)
        elif ch.challenged_count > ch.challenger_count:
            ch.winner_id = ch.challenged_id
            winner = User.query.get(ch.challenged_id)
        else:
            winner = None
        if winner:
            winner.points += 50
            flash(f'Challenge over! {winner.username} wins! +50 pts 🏆', 'success')
    db.session.commit()
    flash('Progress logged! +1 to your count 💪', 'success')
    return redirect(url_for('challenges.show'))
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Challenge, User
from datetime import datetime, timedelta

challenges = Blueprint('challenges', __name__)

@challenges.route('/challenges')
@login_required
def show():
    my_friends = current_user.friends.all()
    sent       = Challenge.query.filter_by(challenger_id=current_user.id).order_by(Challenge.start_date.desc()).all()
    received   = Challenge.query.filter_by(challenged_id=current_user.id).order_by(Challenge.start_date.desc()).all()
    return render_template('challenges.html', my_friends=my_friends,
                           sent=sent, received=received)

@challenges.route('/challenges/send', methods=['POST'])
@login_required
def send_challenge():
    friend_id  = request.form.get('friend_id', type=int)
    habit_name = request.form.get('habit_name','').strip()
    description = request.form.get('description','')
    days       = request.form.get('days', 7, type=int)
    if not friend_id or not habit_name:
        flash('Please select a friend and enter a habit name.', 'danger')
        return redirect(url_for('challenges.show'))
    end_date = datetime.utcnow() + timedelta(days=days)
    db.session.add(Challenge(
        challenger_id=current_user.id, challenged_id=friend_id,
        habit_name=habit_name, description=description,
        end_date=end_date, status='pending'))
    db.session.commit()
    flash('Challenge sent! 🥊', 'success')
    return redirect(url_for('challenges.show'))

@challenges.route('/challenges/accept/<int:challenge_id>', methods=['POST'])
@login_required
def accept_challenge(challenge_id):
    ch = Challenge.query.get_or_404(challenge_id)
    if ch.challenged_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('challenges.show'))
    ch.status = 'active'
    db.session.commit()
    flash('Challenge accepted! Let the battle begin! ⚔️', 'success')
    return redirect(url_for('challenges.show'))

@challenges.route('/challenges/log/<int:challenge_id>', methods=['POST'])
@login_required
def log_progress(challenge_id):
    ch = Challenge.query.get_or_404(challenge_id)
    if ch.status != 'active':
        flash('Challenge is not active.', 'danger')
        return redirect(url_for('challenges.show'))
    if ch.challenger_id == current_user.id:
        ch.challenger_count += 1
    elif ch.challenged_id == current_user.id:
        ch.challenged_count += 1
    else:
        flash('Access denied.', 'danger')
        return redirect(url_for('challenges.show'))
    # Check if challenge ended
    if datetime.utcnow() >= ch.end_date:
        ch.status = 'completed'
        if ch.challenger_count > ch.challenged_count:
            ch.winner_id = ch.challenger_id
            winner = User.query.get(ch.challenger_id)
        elif ch.challenged_count > ch.challenger_count:
            ch.winner_id = ch.challenged_id
            winner = User.query.get(ch.challenged_id)
        else:
            winner = None
        if winner:
            winner.points += 50
            flash(f'Challenge over! {winner.username} wins! +50 pts 🏆', 'success')
    db.session.commit()
    flash('Progress logged! +1 to your count 💪', 'success')
    return redirect(url_for('challenges.show'))