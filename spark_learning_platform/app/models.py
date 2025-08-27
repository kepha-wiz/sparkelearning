from datetime import datetime
from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True)
    email = db.Column(db.String(120), unique=True)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='student')  # student, instructor, admin, mentor
    bio = db.Column(db.Text)
    skills = db.Column(db.Text)  # JSON array of skills
    linkedin = db.Column(db.String(200))
    github = db.Column(db.String(200))
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    description = db.Column(db.Text)
    instructor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # New fields
    category = db.Column(db.String(50), default='data-science')  # data-science, programming, statistics, etc.
    difficulty_level = db.Column(db.String(20), default='beginner')  # beginner, intermediate, advanced
    thumbnail_path = db.Column(db.String(255))  # Path to course thumbnail image
    duration_weeks = db.Column(db.Integer, default=8)  # Course duration in weeks
    tags = db.Column(db.Text)  # JSON array of tags for the course
    
    # Relationship to User
    instructor = db.relationship('User', backref='courses_taught')
class InteractiveModule(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    content = db.Column(db.Text)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    order = db.Column(db.Integer, default=1)
    module_type = db.Column(db.String(20), default='jupyter')  # jupyter, shiny, text
    # Add fields for real content
    code_content = db.Column(db.Text)
    file_path = db.Column(db.String(255))  # Path to uploaded file
    
    # Relationship to Course
    course = db.relationship('Course', backref='modules')

class VirtualLab(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    description = db.Column(db.Text)
    instructions = db.Column(db.Text)
    file_path = db.Column(db.String(255))  # Path to uploaded lab files
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Add fields for real lab environments
    environment = db.Column(db.String(50), default='jupyter')  # jupyter, r-studio, python, spark, docker
    setup_script = db.Column(db.Text)  # Script to set up the environment
    status = db.Column(db.String(20), default='active')  # active, inactive, maintenance
    
    # Relationship to Course
    course = db.relationship('Course', backref='labs')
class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    description = db.Column(db.Text)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    assessment_type = db.Column(db.String(20), default='quiz')  # quiz, assignment, project
    due_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to Course
    course = db.relationship('Course', backref='assessments')

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text)
    options = db.Column(db.Text)  # JSON array of options
    correct_answer = db.Column(db.Integer)  # Index of correct option
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'))
    
    # Relationship to Assessment
    assessment = db.relationship('Assessment', backref='questions')

class AssessmentSubmission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    assessment_id = db.Column(db.Integer, db.ForeignKey('assessment.id'))
    answers = db.Column(db.Text)  # JSON array of answers
    score = db.Column(db.Float)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', backref='assessment_submissions')
    assessment = db.relationship('Assessment', backref='submissions')

class CapstoneProject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    description = db.Column(db.Text)
    requirements = db.Column(db.Text)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to Course
    course = db.relationship('Course', backref='projects')

class ProjectSubmission(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('capstone_project.id'))
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    content = db.Column(db.Text)
    file_path = db.Column(db.String(255))
    github_url = db.Column(db.String(255))
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    grade = db.Column(db.Float)
    feedback = db.Column(db.Text)
    
    # Relationships
    project = db.relationship('CapstoneProject', backref='submissions')
    student = db.relationship('User', backref='project_submissions')

class Webinar(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    description = db.Column(db.Text)
    scheduled_at = db.Column(db.DateTime)
    duration = db.Column(db.Integer)  # in minutes
    recording_url = db.Column(db.String(255))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    
    # Relationship to Course
    course = db.relationship('Course', backref='webinars')

class DiscussionThread(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    content = db.Column(db.Text)
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    author = db.relationship('User', backref='threads')
    course = db.relationship('Course', backref='threads')
    replies = db.relationship('DiscussionReply', backref='thread', lazy='dynamic')

class DiscussionReply(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text)
    thread_id = db.Column(db.Integer, db.ForeignKey('discussion_thread.id'))
    author_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    author = db.relationship('User', backref='replies')

class Mentorship(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mentor_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    mentee_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    status = db.Column(db.String(20), default='pending')  # pending, active, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    mentor = db.relationship('User', foreign_keys=[mentor_id], backref='mentorships')
    mentee = db.relationship('User', foreign_keys=[mentee_id], backref='menteeships')

class CareerResource(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140))
    content = db.Column(db.Text)
    resource_type = db.Column(db.String(20))  # resume, interview, portfolio, job_search
    file_path = db.Column(db.String(255))  # Path to the resource file
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Add a property to get the file URL
    @property
    def file_url(self):
        if self.file_path:
            # Convert file_path to URL format
            return self.file_path.replace('\\', '/').replace('app/static/', '')
        return None
class LearningAnalytics(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    module_progress = db.Column(db.Text)  # JSON array of completed module IDs
    lab_progress = db.Column(db.Text)  # JSON array of completed lab IDs
    assessment_scores = db.Column(db.Text)  # JSON object of assessment_id: score pairs
    last_accessed = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', backref='analytics')
    course = db.relationship('Course', backref='analytics')

class Enrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'))
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    student = db.relationship('User', backref='enrollments')
    course = db.relationship('Course', backref='enrollments')