from flask import Flask, request, session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_babel import Babel
from config import Config

db = SQLAlchemy()
migrate=Migrate()
login_manager = LoginManager()
babel = Babel()

def get_locale():
    return session.get('lang', 'en')

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app,db)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.signin'
    login_manager.login_message_category = 'info'
    babel.init_app(app, locale_selector=get_locale)

    from app.routes.auth       import auth
    from app.routes.dashboard  import dashboard
    from app.routes.sessions   import sessions
    from app.routes.leaderboard import leaderboard
    from app.routes.friends    import friends
    from app.routes.habits     import habits
    from app.routes.challenges import challenges
    from app.routes.admin      import admin

    for bp in [auth, dashboard, sessions, leaderboard, friends, habits, challenges, admin]:
        app.register_blueprint(bp)

    return app

from app.models import User

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))