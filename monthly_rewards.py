"""
Run this at the end of each month to award Hall of Fame titles.
Usage: python monthly_rewards.py
"""
from app import create_app, db
from app.models import User, HallOfFame
from datetime import datetime, timedelta

TITLES = {1: '⚡ Legend', 2: '🔥 Elite', 3: '💪 Champion'}
MULTIPLIERS = {1: 2.0, 2: 1.75, 3: 1.5}
TOP_10_MULTI = 1.25

def run():
    app = create_app()
    with app.app_context():
        top_users  = User.query.order_by(User.points.desc()).limit(10).all()
        last_month = (datetime.utcnow() - timedelta(days=1)).strftime('%B %Y')

        for i, user in enumerate(top_users[:3]):
            rank  = i + 1
            title = TITLES[rank]
            db.session.add(HallOfFame(
                user_id=user.id, month=last_month,
                rank=rank, points=user.points, title=title))
            user.special_title       = title
            user.points_multiplier   = MULTIPLIERS[rank]
            user.multiplier_until    = datetime.utcnow() + timedelta(days=7)
            print(f'🏆 Rank #{rank}: {user.username} → {title} (+{int((MULTIPLIERS[rank]-1)*100)}% bonus for 7 days)')

        for user in top_users[3:]:
            user.points_multiplier = TOP_10_MULTI
            user.multiplier_until  = datetime.utcnow() + timedelta(days=7)
            print(f'⭐ Top 10: {user.username} → +25% bonus for 7 days')

        db.session.commit()
        print(f'\n✅ Monthly rewards done for {last_month}!')

if __name__ == '__main__':
    run()