from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import (User, Habit, HabitSession, DailyCheckin,
                        PendingTask, UserBadge, Badge, DailyRandomChallenge, SpinResult)
from datetime import datetime, timedelta
from datetime import datetime,date
from collections import defaultdict
import random

dashboard = Blueprint('dashboard', __name__)

QUOTES = [
    ("We are what we repeatedly do. Excellence is not an act, but a habit.", "Aristotle"),
    ("The secret of getting ahead is getting started.", "Mark Twain"),
    ("Small daily improvements are the key to staggering long-term results.", "Robin Sharma"),
    ("Motivation is what gets you started. Habit is what keeps you going.", "Jim Ryun"),
    ("You do not rise to the level of your goals. You fall to the level of your systems.", "James Clear"),
    ("Success is the sum of small efforts, repeated day in and day out.", "Robert Collier"),
    ("Chains of habit are too light to be felt until they are too heavy to be broken.", "Warren Buffett"),
    ("Every action you take is a vote for the type of person you wish to become.", "James Clear"),
    ("Dream big. Start small. Act now.", "Robin Sharma"),
    ("It's not about perfect. It's about effort.", "Jillian Michaels"),
    ("A year from now you may wish you had started today.", "Karen Lamb"),
    ("First forget inspiration. Habit is more dependable.", "Octavia Butler"),
]

RANDOM_CHALLENGES = [
    ("Drink 3L of water today", "Stay hydrated all day long!", 25),
    ("Do 20 pushups", "Strength starts with one rep!", 30),
    ("Read 10 pages of any book", "Feed your mind today!", 20),
    ("Meditate for 10 minutes", "Clear your mind, sharpen your focus.", 25),
    ("Write 3 things you're grateful for", "Gratitude changes everything.", 20),
    ("Go for a 15-minute walk", "Move your body, refresh your mind.", 25),
    ("No social media for 2 hours", "Reclaim your focus!", 35),
    ("Learn 5 new words in any language", "Expand your world!", 20),
    ("Do 10 minutes of stretching", "Your body will thank you!", 20),
    ("Write your goals for the week", "Plan it to achieve it!", 30),
]

SPIN_PRIZES = [
    ("🎯 +10 Bonus Points!", 10),
    ("⚡ +25 Power Points!", 25),
    ("🔥 +50 Streak Bonus!", 50),
    ("💎 +15 Diamond Points!", 15),
    ("🌟 +30 Star Points!", 30),
    ("🎁 +20 Gift Points!", 20),
    ("🏆 +5 Points", 5),
    ("💫 +40 Super Bonus!", 40),
]

@dashboard.route('/dashboard')
@login_required
def home():
    user = current_user
    from datetime import date
    today_sessions = HabitSession.query.filter(
        HabitSession.user_id == user.id,
        db.func.date(HabitSession.completed_at) == date.today()
    ).all()
    active_habits = Habit.query.filter_by(user_id=user.id, is_active=True).all()
    pending = PendingTask.query.filter_by(user_id=user.id, is_completed=False)\
                               .order_by(PendingTask.due_date.asc()).limit(5).all()
    recent_badges = UserBadge.query.filter_by(user_id=user.id)\
                                   .order_by(UserBadge.earned_at.desc()).limit(4).all()
    random.seed(datetime.utcnow().date().toordinal())
    quote_text, quote_author = random.choice(QUOTES)
    chart_data   = _get_weekly_chart_data(user.id)
    friends_board = _get_friends_leaderboard(user)
    daily_challenge = _get_or_create_daily_challenge(user)
    already_spun = SpinResult.query.filter(
        SpinResult.user_id == user.id,
        db.func.date(SpinResult.spin_date) == date.today()
    ).first()

    return render_template('dashboard.html',
        user=user,
        active_habits=active_habits,
        today_sessions=today_sessions,
        pending_tasks=pending,
        recent_badges=recent_badges,
        quote_text=quote_text,
        quote_author=quote_author,
        chart_data=chart_data,
        friends_board=friends_board,
        daily_challenge=daily_challenge,
        already_spun=already_spun,
        greeting=user.get_greeting(),
        now=datetime.now(),
    )

@dashboard.route('/checkin', methods=['POST'])
@login_required
def daily_checkin():
    from datetime import date
    user = current_user
    if user.checked_in_today():
        flash('Already checked in today! Come back tomorrow 🌅', 'info')
        return redirect(url_for('dashboard.home'))
    mood = request.form.get('mood', 'good')
    note = request.form.get('note', '')
    checkin = DailyCheckin(user_id=user.id, mood=mood, note=note, checkin_date=date.today())
    db.session.add(checkin)
    user.points += 5
    user.last_checkin = date.today()
    user.update_streak()
    db.session.commit()
    _check_and_award_badges(user)
    flash('Daily check-in complete! +5 points 🎯', 'success')
    return redirect(url_for('dashboard.home'))

@dashboard.route('/spin', methods=['POST'])
@login_required
def spin_wheel():
    from datetime import date
    user = current_user
    already = SpinResult.query.filter(
        SpinResult.user_id == user.id,
        db.func.date(SpinResult.spin_date) == date.today()
    ).first()
    if already:
        return jsonify({'error': 'Already spun today!'}), 400
    prize_text, prize_pts = random.choice(SPIN_PRIZES)
    multiplied = int(prize_pts * user.active_multiplier())
    spin = SpinResult(user_id=user.id, result=prize_text, points=multiplied, spin_date=date.today())
    db.session.add(spin)
    user.points += multiplied
    db.session.commit()
    return jsonify({'result': prize_text, 'points': multiplied, 'index': SPIN_PRIZES.index((prize_text, prize_pts))})

@dashboard.route('/complete-daily-challenge/<int:challenge_id>', methods=['POST'])
@login_required
def complete_daily_challenge(challenge_id):
    challenge = DailyRandomChallenge.query.get_or_404(challenge_id)
    if challenge.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard.home'))
    if not challenge.is_completed:
        challenge.is_completed = True
        current_user.points += challenge.points
        db.session.commit()
        flash(f'Daily challenge complete! +{challenge.points} pts 🎉', 'success')
    return redirect(url_for('dashboard.home'))

@dashboard.route('/api/chart-data')
@login_required
def chart_data_api():
    return jsonify(_get_weekly_chart_data(current_user.id))

@dashboard.route('/api/heatmap-data')
@login_required
def heatmap_data_api():
    year_ago = datetime.utcnow() - timedelta(days=365)
    sessions = HabitSession.query.filter(
        HabitSession.user_id == current_user.id,
        HabitSession.completed_at >= year_ago).all()
    data = defaultdict(int)
    for s in sessions:
        data[s.completed_at.strftime('%Y-%m-%d')] += 1
    return jsonify(dict(data))

def _get_or_create_daily_challenge(user):
    from datetime import date
    today = date.today()
    existing = DailyRandomChallenge.query.filter(
        DailyRandomChallenge.user_id == user.id,
        DailyRandomChallenge.challenge_date == today
    ).first()
    if existing:
        return existing
    random.seed(today.toordinal() + user.id)
    title, desc, pts = random.choice(RANDOM_CHALLENGES)
    challenge = DailyRandomChallenge(
        user_id=user.id, challenge_date=today,
        title=title, description=desc, points=pts)
    db.session.add(challenge)
    db.session.commit()
    return challenge

def _get_weekly_chart_data(user_id):
    labels, points, sessions_count = [], [], []
    for i in range(6, -1, -1):
        day = (datetime.utcnow() - timedelta(days=i)).date()
        labels.append(day.strftime('%a'))
        day_s = HabitSession.query.filter(
            HabitSession.user_id == user_id,
            db.func.date(HabitSession.completed_at) == day).all()
        sessions_count.append(len(day_s))
        points.append(sum(s.points_earned for s in day_s))
    return {'labels': labels, 'points': points, 'sessions': sessions_count}

def _get_friends_leaderboard(user):
    ids = [f.id for f in user.friends.all()] + [user.id]
    return User.query.filter(User.id.in_(ids)).order_by(User.points.desc()).limit(5).all()

def _check_and_award_badges(user):
    all_badges  = Badge.query.all()
    earned_ids  = {ub.badge_id for ub in user.badges}
    new_badges  = []
    total_s     = user.total_sessions()
    for badge in all_badges:
        if badge.id in earned_ids:
            continue
        earned = False
        if   badge.condition_type == 'streak'   and user.streak  >= badge.condition_value: earned = True
        elif badge.condition_type == 'points'   and user.points  >= badge.condition_value: earned = True
        elif badge.condition_type == 'sessions' and total_s      >= badge.condition_value: earned = True
        elif badge.condition_type == 'checkins':
            if DailyCheckin.query.filter_by(user_id=user.id).count() >= badge.condition_value: earned = True
        if earned:
            db.session.add(UserBadge(user_id=user.id, badge_id=badge.id))
            user.points += 15
            new_badges.append(badge.name)
    if new_badges:
        db.session.commit()
    return new_badges