from app import create_app, db
from datetime import datetime

app = create_app()

@app.context_processor
def inject_globals():
    return {'now': datetime.utcnow()}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ Database tables created!")
        print("👉 Next: python seed_badges.py")
    app.run(debug=True)