from app import app, db
from app.models import User

with app.app_context():
    db.drop_all()  # Drop all tables to start fresh
    db.create_all()  # Recreate tables with new schema
    admin = User(username='admin', role='admin')
    admin.set_password('adminpassword')
    db.session.add(admin)
    db.session.commit()