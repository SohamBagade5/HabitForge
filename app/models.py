from app import db
from flask_login import UserMixin
from datetime import datetime, timedelta

friendships = db.Table('friendships',
    db.Column('user_id',   db.Integer, db.ForeignKey('users.id'), primary_key=True),
    db.Column('friend_id', db.Integer, db.ForeignKey('users.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id             = db.Column(db.Integer, primary_key=True)
    username       = db.Column(db.String(80),  unique=True, nullable=False)
    email          = db.Column(db.String(120), unique=True, nullable=False)
    password_hash  = db.Column(db.String(255), nullable=False)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)
    points         = db.Column(db.Integer, default=0)
    streak         = db.Column(db.Integer, default=0)
    longest_streak = db.Column(db.Integer, default=0)
    last_activity  = db.Column(db.DateTime)
    last_checkin   = db.Column(db.Date)
    avatar_color   = db.Column(db.String(20), default='#6c63ff')
    bio            = db.Column(db.String(300))
    theme          = db.Column(db.String(10), default='dark')
    special_title  = db.Column(db.String(50))
    points_multiplier = db.Column(db.Float, default=1.0)
    multiplier_until  = db.Column(db.DateTime)

    habits        = db.relationship('Habit',        backref='user', lazy=True, cascade='all, delete-orphan')
    sessions      = db.relationship('HabitSession', backref='user', lazy=True, cascade='all, delete-orphan')
    badges        = db.relationship('UserBadge',    backref='user', lazy=True, cascade='all, delete-orphan')
    pending_tasks = db.relationship('PendingTask',  backref='user', lazy=True, cascade='all, delete-orphan')
    checkins      = db.relationship('DailyCheckin', backref='user', lazy=True, cascade='all, delete-orphan')
    feedbacks     = db.relationship('Feedback',     backref='user', lazy=True)
    sent_requests     = db.relationship('FriendRequest', foreign_keys='FriendRequest.sender_id',   backref='sender',   lazy=True)
    received_requests = db.relationship('FriendRequest', foreign_keys='FriendRequest.receiver_id', backref='receiver', lazy=True)
    friends = db.relationship('User', secondary=friendships,
        primaryjoin=(friendships.c.user_id == id),
        secondaryjoin=(friendships.c.friend_id == id), lazy='dynamic')

    @property
    def league(self):
        months = (datetime.utcnow() - self.created_at).days // 30
        if months >= 18: return 'Platinum'
        if months >= 12: return 'Gold'
        if months >= 6:  return 'Silver'
        if months >= 3:  return 'Bronze'
        return 'Newcomer'

    @property
    def league_icon(self):
        return {'Platinum':'💎','Gold':'🥇','Silver':'🥈','Bronze':'🥉','Newcomer':'🌱'}.get(self.league,'🌱')

    @property
    def league_color(self):
        return {'Platinum':'#e5e4e2','Gold':'#ffd700','Silver':'#c0c0c0',
                'Bronze':'#cd7f32','Newcomer':'#6bcb77'}.get(self.league,'#6bcb77')

    @property
    def level(self):
        return max(1, self.points // 100)

    @property
    def points_to_next_level(self):
        return 100 - (self.points % 100)

    @property
    def progress_percent(self):
        return self.points % 100

    def get_greeting(self):
        hour = datetime.utcnow().hour + 5  # IST offset
        if 5 <= hour < 12:  return f"Good Morning ☀️, {self.username}!"
        elif 12 <= hour < 17: return f"Good Afternoon 🌤️, {self.username}!"
        elif 17 <= hour < 21: return f"Good Evening 🌆, {self.username}!"
        else:                 return f"Good Night 🌙, {self.username}!"

    def total_sessions(self):
        return HabitSession.query.filter_by(user_id=self.id).count()

    def sessions_this_week(self):
        week_ago = datetime.utcnow() - timedelta(days=7)
        return HabitSession.query.filter(
            HabitSession.user_id == self.id,
            HabitSession.completed_at >= week_ago).count()

    def checked_in_today(self):
        from datetime import date
        return self.last_checkin == date.today()

    def active_multiplier(self):
        if self.multiplier_until and datetime.utcnow() < self.multiplier_until:
            return self.points_multiplier
        return 1.0

    def update_streak(self):
        from datetime import date
        today = date.today()
        if self.last_activity:
            diff = (today - self.last_activity.date()).days
            if diff == 1:   self.streak += 1
            elif diff > 1:  self.streak = 1
        else:
            self.streak = 1
        if self.streak > self.longest_streak:
            self.longest_streak = self.streak
        self.last_activity = datetime.utcnow()


class Habit(db.Model):
    __tablename__ = 'habits'
    id                = db.Column(db.Integer, primary_key=True)
    user_id           = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name              = db.Column(db.String(100), nullable=False)
    category          = db.Column(db.String(50), default='custom')
    description       = db.Column(db.Text)
    icon              = db.Column(db.String(10), default='✨')
    color             = db.Column(db.String(20), default='#6c63ff')
    frequency         = db.Column(db.String(20), default='daily')
    points_reward     = db.Column(db.Integer, default=10)
    requires_photo    = db.Column(db.Boolean, default=False)
    requires_location = db.Column(db.Boolean, default=False)
    created_at        = db.Column(db.DateTime, default=datetime.utcnow)
    is_active         = db.Column(db.Boolean, default=True)
    sessions = db.relationship('HabitSession', backref='habit', lazy=True)

    def completions_this_week(self, user_id):
        week_ago = datetime.utcnow() - timedelta(days=7)
        return HabitSession.query.filter(
            HabitSession.habit_id == self.id,
            HabitSession.user_id  == user_id,
            HabitSession.completed_at >= week_ago).count()


class HabitSession(db.Model):
    __tablename__ = 'habit_sessions'
    id               = db.Column(db.Integer, primary_key=True)
    user_id          = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    habit_id         = db.Column(db.Integer, db.ForeignKey('habits.id'), nullable=False)
    completed_at     = db.Column(db.DateTime, default=datetime.utcnow)
    proof_image      = db.Column(db.String(255))
    latitude         = db.Column(db.Float)
    longitude        = db.Column(db.Float)
    duration_minutes = db.Column(db.Integer)
    notes            = db.Column(db.Text)
    points_earned    = db.Column(db.Integer, default=0)


class DailyCheckin(db.Model):
    __tablename__ = 'daily_checkins'
    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    checkin_date = db.Column(db.Date, default=datetime.utcnow)
    mood         = db.Column(db.String(20))
    note         = db.Column(db.String(300))
    points_earned = db.Column(db.Integer, default=5)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)


class PendingTask(db.Model):
    __tablename__ = 'pending_tasks'
    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text)
    due_date     = db.Column(db.DateTime)
    priority     = db.Column(db.String(20), default='medium')
    is_completed = db.Column(db.Boolean, default=False)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)

    @property
    def is_overdue(self):
        return bool(self.due_date and not self.is_completed and datetime.utcnow() > self.due_date)


class Badge(db.Model):
    __tablename__ = 'badges'
    id              = db.Column(db.Integer, primary_key=True)
    name            = db.Column(db.String(100), nullable=False)
    description     = db.Column(db.Text)
    icon            = db.Column(db.String(10))
    condition_type  = db.Column(db.String(50))
    condition_value = db.Column(db.Integer)
    rarity          = db.Column(db.String(20), default='common')


class UserBadge(db.Model):
    __tablename__ = 'user_badges'
    id        = db.Column(db.Integer, primary_key=True)
    user_id   = db.Column(db.Integer, db.ForeignKey('users.id'),  nullable=False)
    badge_id  = db.Column(db.Integer, db.ForeignKey('badges.id'), nullable=False)
    earned_at = db.Column(db.DateTime, default=datetime.utcnow)
    badge     = db.relationship('Badge', backref='user_badges')


class FriendRequest(db.Model):
    __tablename__ = 'friend_requests'
    id          = db.Column(db.Integer, primary_key=True)
    sender_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status      = db.Column(db.String(20), default='pending')
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)


class Challenge(db.Model):
    __tablename__ = 'challenges'
    id           = db.Column(db.Integer, primary_key=True)
    challenger_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    challenged_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    habit_name   = db.Column(db.String(100), nullable=False)
    description  = db.Column(db.Text)
    start_date   = db.Column(db.DateTime, default=datetime.utcnow)
    end_date     = db.Column(db.DateTime)
    status       = db.Column(db.String(20), default='pending')  # pending, active, completed
    challenger_count = db.Column(db.Integer, default=0)
    challenged_count = db.Column(db.Integer, default=0)
    winner_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    challenger   = db.relationship('User', foreign_keys=[challenger_id], backref='sent_challenges')
    challenged   = db.relationship('User', foreign_keys=[challenged_id], backref='received_challenges')


class DailyRandomChallenge(db.Model):
    __tablename__ = 'daily_random_challenges'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    challenge_date = db.Column(db.Date, default=datetime.utcnow)
    title       = db.Column(db.String(200))
    description = db.Column(db.Text)
    points      = db.Column(db.Integer, default=30)
    is_completed = db.Column(db.Boolean, default=False)
    user        = db.relationship('User', backref='daily_challenges')


class SpinResult(db.Model):
    __tablename__ = 'spin_results'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    spin_date  = db.Column(db.Date, default=datetime.utcnow)
    result     = db.Column(db.String(200))
    points     = db.Column(db.Integer, default=0)
    user       = db.relationship('User', backref='spins')


class HallOfFame(db.Model):
    __tablename__ = 'hall_of_fame'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    month      = db.Column(db.String(20))  # e.g. "February 2025"
    rank       = db.Column(db.Integer)     # 1, 2, 3
    points     = db.Column(db.Integer)
    title      = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user       = db.relationship('User', backref='hall_of_fame')


class Feedback(db.Model):
    __tablename__ = 'feedback'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    name       = db.Column(db.String(100))
    email      = db.Column(db.String(120))
    category   = db.Column(db.String(50))
    message    = db.Column(db.Text, nullable=False)
    rating     = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_read    = db.Column(db.Boolean, default=False)

class Quote(db.Model):
    __tablename__ = 'quotes'
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), default='Unknown')
    