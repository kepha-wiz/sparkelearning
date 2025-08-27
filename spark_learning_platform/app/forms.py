from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, SelectField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, NumberRange
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', choices=[('student', 'Student'), ('instructor', 'Instructor')], default='student')
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')

class CourseForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    category = SelectField('Category', choices=[
        ('data-science', 'Data Science'),
        ('programming', 'Programming'),
        ('statistics', 'Statistics'),
        ('machine-learning', 'Machine Learning'),
        ('data-visualization', 'Data Visualization'),
        ('big-data', 'Big Data'),
        ('business-analytics', 'Business Analytics')
    ], default='data-science')
    difficulty_level = SelectField('Difficulty Level', choices=[
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced')
    ], default='beginner')
    duration_weeks = IntegerField('Duration (weeks)', validators=[DataRequired(), NumberRange(min=1, max=52)], default=8)
    tags = StringField('Tags (comma separated)', description='Enter tags separated by commas')
    thumbnail = FileField('Course Thumbnail', validators=[
        FileAllowed(['jpg', 'jpeg', 'png', 'gif'], 'Images only!')
    ])
    submit = SubmitField('Submit')

class ModuleForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    content = TextAreaField('Content', validators=[DataRequired()])
    module_type = SelectField('Module Type', choices=[('jupyter', 'Jupyter Notebook'), ('shiny', 'R Shiny App'), ('text', 'Text Content')], default='text')
    # Add fields for file uploads or code
    code_file = FileField('Upload Code File (optional)')
    code_content = TextAreaField('Code Content (optional)')
    submit = SubmitField('Submit')

class LabForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    instructions = TextAreaField('Instructions', validators=[DataRequired()])
    # Add fields for real lab components
    lab_files = FileField('Upload Lab Files')
    environment = SelectField('Lab Environment', choices=[
        ('jupyter', 'Jupyter Notebook'),
        ('r-studio', 'R Studio'),
        ('python', 'Python Environment'),
        ('spark', 'Apache Spark'),
        ('docker', 'Docker Container')
    ], default='jupyter')
    setup_script = TextAreaField('Environment Setup Script (optional)')
    submit = SubmitField('Submit')