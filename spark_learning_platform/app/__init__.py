from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from app.utils import from_json

app = Flask(__name__)
app.config.from_pyfile('../config.py')

db = SQLAlchemy(app)
migrate = Migrate(app, db)
login = LoginManager(app)
login.login_view = 'login'

# Register custom filter
app.jinja_env.filters['from_json'] = from_json

from app import routes, models

# Add user_loader callback
@login.user_loader
def load_user(id):
    return models.User.query.get(int(id))