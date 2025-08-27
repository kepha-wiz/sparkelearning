from app import app, db
from sqlalchemy import text

with app.app_context():
    # Get column info for course table
    result = db.session.execute(text("PRAGMA table_info(course)"))
    columns = [row[1] for row in result.fetchall()]
    
    # Add new columns to Course table if they don't exist
    if 'category' not in columns:
        db.session.execute(text('ALTER TABLE course ADD COLUMN category VARCHAR(50) DEFAULT "data-science"'))
        print("Added category column to course table")
    
    if 'difficulty_level' not in columns:
        db.session.execute(text('ALTER TABLE course ADD COLUMN difficulty_level VARCHAR(20) DEFAULT "beginner"'))
        print("Added difficulty_level column to course table")
    
    if 'thumbnail_path' not in columns:
        db.session.execute(text('ALTER TABLE course ADD COLUMN thumbnail_path VARCHAR(255)'))
        print("Added thumbnail_path column to course table")
    
    if 'duration_weeks' not in columns:
        db.session.execute(text('ALTER TABLE course ADD COLUMN duration_weeks INTEGER DEFAULT 8'))
        print("Added duration_weeks column to course table")
    
    if 'tags' not in columns:
        db.session.execute(text('ALTER TABLE course ADD COLUMN tags TEXT'))
        print("Added tags column to course table")
    
    # Commit the changes
    db.session.commit()
    
    print("Database schema updated successfully!")