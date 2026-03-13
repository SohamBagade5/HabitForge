from app import create_app, db
from app.models import Badge

BADGES = [
    dict(name='First Step',       icon='👟', description='Complete your first streak day',     condition_type='streak',   condition_value=1,    rarity='common'),
    dict(name='Week Warrior',     icon='⚔️', description='7-day streak',                       condition_type='streak',   condition_value=7,    rarity='common'),
    dict(name='Fortnight Force',  icon='💪', description='14-day streak',                      condition_type='streak',   condition_value=14,   rarity='rare'),
    dict(name='Monthly Master',   icon='🗓️', description='30-day streak',                      condition_type='streak',   condition_value=30,   rarity='epic'),
    dict(name='Quarter Legend',   icon='🦁', description='90-day streak',                      condition_type='streak',   condition_value=90,   rarity='legendary'),
    dict(name='Newcomer',         icon='🌱', description='Earn 50 points',                     condition_type='points',   condition_value=50,   rarity='common'),
    dict(name='Rising Star',      icon='⭐', description='Earn 500 points',                    condition_type='points',   condition_value=500,  rarity='common'),
    dict(name='Point Hunter',     icon='🎯', description='Earn 1,000 points',                  condition_type='points',   condition_value=1000, rarity='rare'),
    dict(name='Elite Achiever',   icon='🏆', description='Earn 5,000 points',                  condition_type='points',   condition_value=5000, rarity='epic'),
    dict(name='Grand Champion',   icon='👑', description='Earn 10,000 points',                 condition_type='points',   condition_value=10000,rarity='legendary'),
    dict(name='First Session',    icon='🎉', description='Complete first habit session',        condition_type='sessions', condition_value=1,    rarity='common'),
    dict(name='Getting Warmed Up',icon='🔥', description='Complete 10 sessions',               condition_type='sessions', condition_value=10,   rarity='common'),
    dict(name='Habit Builder',    icon='🧱', description='Complete 50 sessions',               condition_type='sessions', condition_value=50,   rarity='rare'),
    dict(name='Habit Machine',    icon='🤖', description='Complete 100 sessions',              condition_type='sessions', condition_value=100,  rarity='epic'),
    dict(name='Habit God',        icon='⚡', description='Complete 500 sessions',              condition_type='sessions', condition_value=500,  rarity='legendary'),
    dict(name='Early Bird',       icon='🌅', description='7 daily check-ins',                  condition_type='checkins', condition_value=7,    rarity='common'),
    dict(name='Consistent',       icon='📆', description='30 daily check-ins',                 condition_type='checkins', condition_value=30,   rarity='rare'),
    dict(name='Disciplined',      icon='🧘', description='100 daily check-ins',                condition_type='checkins', condition_value=100,  rarity='epic'),
    dict(name='Zen Master',       icon='☯️', description='365 daily check-ins',                condition_type='checkins', condition_value=365,  rarity='legendary'),
    dict(name='Dedicated',        icon='💎', description='Complete 25 sessions',               condition_type='sessions', condition_value=25,   rarity='common'),
]

def seed():
    app = create_app()
    with app.app_context():
        if Badge.query.count() > 0:
            print('Badges already seeded.')
            return
        for b in BADGES:
            db.session.add(Badge(**b))
        db.session.commit()
        print(f'✅ Seeded {len(BADGES)} badges!')

if __name__ == '__main__':
    seed()