from app import create_app, db
from app.models import Quote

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
    ("The difference between who you are and who you want to be is what you do.", "Bill Phillips"),
    ("Good habits are worth being fanatical about.", "John Irving"),
    ("Winning is not a sometime thing. It is an all-the-time thing.", "Vince Lombardi"),
    ("Do something today that your future self will thank you for.", "Sean Patrick Flanery"),
    ("You don't have to be great to start, but you have to start to be great.", "Zig Ziglar"),
    ("The secret to success is to start before you are ready.", "Marie Forleo"),
    ("Action is the foundational key to all success.", "Pablo Picasso"),
    ("Believe you can and you're halfway there.", "Theodore Roosevelt"),
]

def seed():
    app = create_app()
    with app.app_context():
        if Quote.query.count() > 0:
            print('Quotes already seeded. Skipping.')
            return
        for text, author in QUOTES:
            db.session.add(Quote(text=text, author=author))
        db.session.commit()
        print(f'✅ Seeded {len(QUOTES)} quotes successfully!')

if __name__ == '__main__':
    seed()