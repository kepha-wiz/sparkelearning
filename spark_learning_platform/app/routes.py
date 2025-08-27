from flask import render_template, redirect, url_for, flash, request
from app import app, db
from app.models import (User, Course, InteractiveModule, VirtualLab, Assessment, Question, AssessmentSubmission, 
                      CapstoneProject, ProjectSubmission, Webinar, DiscussionThread, DiscussionReply, 
                      Mentorship, CareerResource, LearningAnalytics, Enrollment)
from app.forms import LoginForm, RegistrationForm, CourseForm, ModuleForm, LabForm
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.urls import url_parse
from datetime import datetime

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')

# Login and Registration routes
# Login and Registration routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            flash('Invalid username or password')
            return redirect(url_for('login'))
        login_user(user, remember=form.remember_me.data)
        next_page = request.args.get('next')
        if not next_page or url_parse(next_page).netloc != '':
            next_page = url_for('index')
        return redirect(next_page)
    return render_template('login.html', title='Sign In', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role=form.role.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Congratulations, you are now a registered user!')
        return redirect(url_for('login'))
    return render_template('register.html', title='Register', form=form)
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))
# Course Management Routes
from flask import render_template, redirect, url_for, flash, request, current_app
from werkzeug.utils import secure_filename
import os
import json

# Course Management Routes
@app.route('/course/create', methods=['GET', 'POST'])
@login_required
def create_course():
    if current_user.role != 'instructor' and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    form = CourseForm()
    if form.validate_on_submit():
        # Create the course
        course = Course(
            title=form.title.data,
            description=form.description.data,
            instructor_id=current_user.id,
            category=form.category.data,
            difficulty_level=form.difficulty_level.data,
            duration_weeks=form.duration_weeks.data,
            tags=json.dumps([tag.strip() for tag in form.tags.data.split(',') if tag.strip()])
        )
        
        # Handle thumbnail upload
        if form.thumbnail.data and form.thumbnail.data.filename:
            upload_folder = os.path.join(current_app.root_path, 'static/uploads/thumbnails')
            file_path = save_file(form.thumbnail.data, upload_folder)
            if file_path:
                course.thumbnail_path = file_path
        
        db.session.add(course)
        db.session.commit()
        flash('Course created successfully!')
        return redirect(url_for('course_detail', course_id=course.id))
    
    return render_template('create_course.html', form=form)

@app.route('/course/<int:course_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    course = Course.query.get_or_404(course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('course_detail', course_id=course.id))
    
    # Pre-populate form with existing data
    form = CourseForm(obj=course)
    
    # Convert tags from JSON to comma-separated string for the form
    if course.tags:
        try:
            tags_list = json.loads(course.tags)
            form.tags.data = ', '.join(tags_list)
        except:
            form.tags.data = ''
    
    if form.validate_on_submit():
        course.title = form.title.data
        course.description = form.description.data
        course.category = form.category.data
        course.difficulty_level = form.difficulty_level.data
        course.duration_weeks = form.duration_weeks.data
        course.tags = json.dumps([tag.strip() for tag in form.tags.data.split(',') if tag.strip()])
        
        # Handle thumbnail upload
        if form.thumbnail.data and form.thumbnail.data.filename:
            upload_folder = os.path.join(current_app.root_path, 'static/uploads/thumbnails')
            file_path = save_file(form.thumbnail.data, upload_folder)
            if file_path:
                # Delete old thumbnail if exists
                if course.thumbnail_path and os.path.exists(course.thumbnail_path):
                    os.remove(course.thumbnail_path)
                course.thumbnail_path = file_path
        
        db.session.commit()
        flash('Course updated successfully!')
        return redirect(url_for('course_detail', course_id=course.id))
    
    return render_template('edit_course.html', form=form, course=course)
@app.route('/course/<int:course_id>/delete', methods=['POST'])
@login_required
def delete_course(course_id):
    course = Course.query.get_or_404(course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('course_detail', course_id=course.id))
    
    db.session.delete(course)
    db.session.commit()
    flash('Course deleted successfully!')
    return redirect(url_for('course_catalog'))

# Module Management Routes
from flask import render_template, redirect, url_for, flash, request, current_app
from werkzeug.utils import secure_filename
from app.utils import save_file, allowed_file
import os

# Module Management Routes
@app.route('/course/<int:course_id>/module/create', methods=['GET', 'POST'])
@login_required
def create_module(course_id):
    course = Course.query.get_or_404(course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('course_detail', course_id=course_id))
    
    form = ModuleForm()
    if form.validate_on_submit():
        # Get the highest order number for modules in this course
        max_order = db.session.query(db.func.max(InteractiveModule.order)).filter_by(course_id=course_id).scalar() or 0
        
        # Create the module
        module = InteractiveModule(
            title=form.title.data,
            content=form.content.data,
            course_id=course_id,
            order=max_order + 1,
            module_type=form.module_type.data,
            code_content=form.code_content.data
        )
        
        # Handle file upload
        if form.code_file.data and allowed_file(form.code_file.data.filename):
            upload_folder = os.path.join(current_app.root_path, 'static/uploads/modules')
            file_path = save_file(form.code_file.data, upload_folder)
            if file_path:
                module.file_path = file_path
        
        db.session.add(module)
        db.session.commit()
        flash('Module created successfully!')
        return redirect(url_for('course_detail', course_id=course_id))
    
    return render_template('create_module.html', form=form, course=course)

@app.route('/module/<int:module_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_module(module_id):
    module = InteractiveModule.query.get_or_404(module_id)
    course = Course.query.get(module.course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('module_detail', module_id=module.id))
    
    form = ModuleForm(obj=module)
    if form.validate_on_submit():
        module.title = form.title.data
        module.content = form.content.data
        module.module_type = form.module_type.data
        module.code_content = form.code_content.data
        
        # Handle file upload
        if form.code_file.data and allowed_file(form.code_file.data.filename):
            upload_folder = os.path.join(current_app.root_path, 'static/uploads/modules')
            file_path = save_file(form.code_file.data, upload_folder)
            if file_path:
                # Delete old file if exists
                if module.file_path and os.path.exists(module.file_path):
                    os.remove(module.file_path)
                module.file_path = file_path
        
        db.session.commit()
        flash('Module updated successfully!')
        return redirect(url_for('module_detail', module_id=module.id))
    
    return render_template('edit_module.html', form=form, module=module, course=course)

# Lab Management Routes
@app.route('/course/<int:course_id>/lab/create', methods=['GET', 'POST'])
@login_required
def create_lab(course_id):
    course = Course.query.get_or_404(course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('course_detail', course_id=course_id))
    
    form = LabForm()
    if form.validate_on_submit():
        # Create the lab
        lab = VirtualLab(
            title=form.title.data,
            description=form.description.data,
            instructions=form.instructions.data,
            course_id=course_id,
            environment=form.environment.data,
            setup_script=form.setup_script.data
        )
        
        # Handle file upload
        if form.lab_files.data and allowed_file(form.lab_files.data.filename):
            upload_folder = os.path.join(current_app.root_path, 'static/uploads/labs')
            file_path = save_file(form.lab_files.data, upload_folder)
            if file_path:
                lab.file_path = file_path
        
        db.session.add(lab)
        db.session.commit()
        flash('Lab created successfully!')
        return redirect(url_for('course_detail', course_id=course_id))
    
    return render_template('create_lab.html', form=form, course=course)
@app.route('/module/<int:module_id>/delete', methods=['POST'])
@login_required
def delete_module(module_id):
    module = InteractiveModule.query.get_or_404(module_id)
    course = Course.query.get(module.course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('module_detail', module_id=module.id))
    
    course_id = module.course_id
    db.session.delete(module)
    db.session.commit()
    flash('Module deleted successfully!')
    return redirect(url_for('course_detail', course_id=course_id))
@app.route('/lab/<int:lab_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_lab(lab_id):
    lab = VirtualLab.query.get_or_404(lab_id)
    course = Course.query.get(lab.course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('virtual_lab_detail', lab_id=lab.id))
    
    form = LabForm(obj=lab)
    if form.validate_on_submit():
        lab.title = form.title.data
        lab.description = form.description.data
        lab.instructions = form.instructions.data
        lab.environment = form.environment.data
        lab.setup_script = form.setup_script.data
        
        # Handle file upload
        if form.lab_files.data and allowed_file(form.lab_files.data.filename):
            upload_folder = os.path.join(current_app.root_path, 'static/uploads/labs')
            file_path = save_file(form.lab_files.data, upload_folder)
            if file_path:
                # Delete old file if exists
                if lab.file_path and os.path.exists(lab.file_path):
                    os.remove(lab.file_path)
                lab.file_path = file_path
        
        db.session.commit()
        flash('Lab updated successfully!')
        return redirect(url_for('virtual_lab_detail', lab_id=lab.id))
    
    return render_template('edit_lab.html', form=form, lab=lab, course=course)
@app.route('/lab/<int:lab_id>/delete', methods=['POST'])
@login_required
def delete_lab(lab_id):
    lab = VirtualLab.query.get_or_404(lab_id)
    course = Course.query.get(lab.course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('virtual_lab_detail', lab_id=lab.id))
    
    course_id = lab.course_id
    db.session.delete(lab)
    db.session.commit()
    flash('Lab deleted successfully!')
    return redirect(url_for('course_detail', course_id=course_id))
# Course catalog
@app.route('/courses')
def course_catalog():
    courses = Course.query.all()
    return render_template('course_catalog.html', courses=courses)
# Course detail
@app.route('/course/<int:course_id>')
def course_detail(course_id):
    course = Course.query.get_or_404(course_id)
    instructor = User.query.get(course.instructor_id)
    
    # Get modules for this course
    modules = InteractiveModule.query.filter_by(course_id=course.id).order_by(InteractiveModule.order).all()
    
    # Get virtual labs for this course
    labs = VirtualLab.query.filter_by(course_id=course.id).all()
    
    # Get assessments for this course
    assessments = Assessment.query.filter_by(course_id=course.id).all()
    
    # Get capstone projects for this course
    projects = CapstoneProject.query.filter_by(course_id=course.id).all()
    
    # Get webinars for this course
    webinars = Webinar.query.filter_by(course_id=course.id).all()
    
    # Get enrollments for this course
    enrollments = Enrollment.query.filter_by(course_id=course.id).all()
    enrolled_students = [User.query.get(e.student_id) for e in enrollments]
    
    # Get recent discussion threads for this course with their authors
    recent_threads = DiscussionThread.query.filter_by(course_id=course.id).order_by(DiscussionThread.created_at.desc()).limit(3).all()
    
    return render_template('course_detail.html', course=course, instructor=instructor, 
                          enrolled_students=enrolled_students, modules=modules, labs=labs, 
                          assessments=assessments, projects=projects, webinars=webinars,
                          recent_threads=recent_threads)
# Enrollment with admin approval
@app.route('/enroll/<int:course_id>', methods=['POST'])
@login_required
def enroll(course_id):
    course = Course.query.get_or_404(course_id)
    
    # Check if already enrolled
    existing = Enrollment.query.filter_by(
        student_id=current_user.id, 
        course_id=course_id
    ).first()
    
    if existing:
        flash('You already have a pending enrollment for this course')
        return redirect(url_for('course_detail', course_id=course_id))
    
    enrollment = Enrollment(
        student_id=current_user.id,
        course_id=course_id,
        status='pending'
    )
    db.session.add(enrollment)
    db.session.commit()
    
    flash('Enrollment request submitted. Pending admin approval.')
    return redirect(url_for('course_detail', course_id=course_id))

# Interactive Module detail page
@app.route('/module/<int:module_id>')
@login_required
def module_detail(module_id):
    module = InteractiveModule.query.get_or_404(module_id)
    course = Course.query.get(module.course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to access this module')
        return redirect(url_for('course_detail', course_id=course.id))
    
    # Update learning analytics
    analytics = LearningAnalytics.query.filter_by(
        student_id=current_user.id,
        course_id=course.id
    ).first()
    
    if analytics:
        analytics.last_accessed = datetime.utcnow()
        db.session.commit()
    
    return render_template('module_detail.html', module=module, course=course)

# Virtual Lab detail page
@app.route('/virtual_lab/<int:lab_id>')
@login_required
def virtual_lab_detail(lab_id):
    lab = VirtualLab.query.get_or_404(lab_id)
    course = Course.query.get(lab.course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to access this lab')
        return redirect(url_for('course_detail', course_id=course.id))
    
    return render_template('virtual_lab_detail.html', lab=lab, course=course)

# Assessment detail page
@app.route('/assessment/<int:assessment_id>')
@login_required
def assessment_detail(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    course = Course.query.get(assessment.course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to access this assessment')
        return redirect(url_for('course_detail', course_id=course.id))
    
    # Check if student has already submitted
    submission = AssessmentSubmission.query.filter_by(
        assessment_id=assessment.id,
        student_id=current_user.id
    ).first()
    
    return render_template('assessment_detail.html', assessment=assessment, course=course, submission=submission)

# Submit assessment
@app.route('/submit_assessment/<int:assessment_id>', methods=['POST'])
@login_required
def submit_assessment(assessment_id):
    assessment = Assessment.query.get_or_404(assessment_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=assessment.course_id,
        status='approved'
    ).first()
    
    if not enrollment:
        flash('You need to be enrolled in this course to submit assessments')
        return redirect(url_for('course_detail', course_id=assessment.course_id))
    
    content = request.form.get('content')
    
    # Check if already submitted
    existing_submission = AssessmentSubmission.query.filter_by(
        assessment_id=assessment.id,
        student_id=current_user.id
    ).first()
    
    if existing_submission:
        # Update existing submission
        existing_submission.content = content
        existing_submission.submitted_at = datetime.utcnow()
        db.session.commit()
        flash('Assessment updated successfully')
    else:
        # Create new submission
        submission = AssessmentSubmission(
            assessment_id=assessment.id,
            student_id=current_user.id,
            content=content
        )
        db.session.add(submission)
        db.session.commit()
        flash('Assessment submitted successfully')
    
    return redirect(url_for('assessment_detail', assessment_id=assessment.id))

# Capstone project detail
@app.route('/capstone/<int:project_id>')
@login_required
def capstone_detail(project_id):
    project = CapstoneProject.query.get_or_404(project_id)
    course = Course.query.get(project.course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to access this project')
        return redirect(url_for('course_detail', course_id=course.id))
    
    # Check if student has submitted
    submission = ProjectSubmission.query.filter_by(
        project_id=project.id,
        student_id=current_user.id
    ).first()
    
    return render_template('capstone_detail.html', project=project, course=course, submission=submission)

# Submit capstone project
@app.route('/submit_capstone/<int:project_id>', methods=['POST'])
@login_required
def submit_capstone(project_id):
    project = CapstoneProject.query.get_or_404(project_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=project.course_id,
        status='approved'
    ).first()
    
    if not enrollment:
        flash('You need to be enrolled in this course to submit projects')
        return redirect(url_for('course_detail', course_id=project.course_id))
    
    repository_url = request.form.get('repository_url')
    report_url = request.form.get('report_url')
    demo_url = request.form.get('demo_url')
    
    # Check if already submitted
    existing_submission = ProjectSubmission.query.filter_by(
        project_id=project.id,
        student_id=current_user.id
    ).first()
    
    if existing_submission:
        # Update existing submission
        existing_submission.repository_url = repository_url
        existing_submission.report_url = report_url
        existing_submission.demo_url = demo_url
        existing_submission.submitted_at = datetime.utcnow()
        db.session.commit()
        flash('Project submission updated successfully')
    else:
        # Create new submission
        submission = ProjectSubmission(
            project_id=project.id,
            student_id=current_user.id,
            repository_url=repository_url,
            report_url=report_url,
            demo_url=demo_url
        )
        db.session.add(submission)
        db.session.commit()
        flash('Project submitted successfully')
    
    return redirect(url_for('capstone_detail', project_id=project.id))

# Webinar detail
@app.route('/webinar/<int:webinar_id>')
@login_required
def webinar_detail(webinar_id):
    webinar = Webinar.query.get_or_404(webinar_id)
    course = Course.query.get(webinar.course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to access this webinar')
        return redirect(url_for('course_detail', course_id=course.id))
    
    return render_template('webinar_detail.html', webinar=webinar, course=course)

# Discussion forum
# Discussion forum
@app.route('/course/<int:course_id>/forum')
@login_required
def course_forum(course_id):
    course = Course.query.get_or_404(course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to access the forum')
        return redirect(url_for('course_detail', course_id=course.id))
    
    threads = DiscussionThread.query.filter_by(course_id=course.id).order_by(DiscussionThread.created_at.desc()).all()
    
    return render_template('course_forum.html', course=course, threads=threads)
# Discussion thread detail
# Discussion thread detail
@app.route('/forum/thread/<int:thread_id>')
@login_required
def thread_detail(thread_id):
    thread = DiscussionThread.query.get_or_404(thread_id)
    course = Course.query.get(thread.course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to access this thread')
        return redirect(url_for('course_detail', course_id=course.id))
    
    replies = DiscussionReply.query.filter_by(thread_id=thread.id).order_by(DiscussionReply.created_at.asc()).all()
    
    return render_template('thread_detail.html', thread=thread, course=course, replies=replies)
# Create discussion thread
@app.route('/course/<int:course_id>/create_thread', methods=['POST'])
@login_required
def create_thread(course_id):
    course = Course.query.get_or_404(course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to create threads')
        return redirect(url_for('course_detail', course_id=course.id))
    
    title = request.form.get('title')
    content = request.form.get('content')
    
    thread = DiscussionThread(
        title=title,
        content=content,
        course_id=course.id,
        author_id=current_user.id
    )
    db.session.add(thread)
    db.session.commit()
    
    flash('Thread created successfully')
    return redirect(url_for('course_forum', course_id=course.id))

# Reply to thread
@app.route('/thread/<int:thread_id>/reply', methods=['POST'])
@login_required
def reply_to_thread(thread_id):
    thread = DiscussionThread.query.get_or_404(thread_id)
    course = Course.query.get(thread.course_id)
    
    # Check if student is enrolled in the course
    enrollment = Enrollment.query.filter_by(
        student_id=current_user.id,
        course_id=course.id,
        status='approved'
    ).first()
    
    if not enrollment and current_user.role != 'instructor' and current_user.role != 'admin':
        flash('You need to be enrolled in this course to reply')
        return redirect(url_for('course_detail', course_id=course.id))
    
    content = request.form.get('content')
    
    reply = DiscussionReply(
        content=content,
        thread_id=thread.id,
        author_id=current_user.id
    )
    db.session.add(reply)
    db.session.commit()
    
    flash('Reply posted successfully')
    return redirect(url_for('thread_detail', thread_id=thread.id))

# Mentorship request
@app.route('/request_mentor/<int:mentor_id>', methods=['POST'])
@login_required
def request_mentor(mentor_id):
    mentor = User.query.get_or_404(mentor_id)
    
    # Check if mentor role
    if mentor.role != 'mentor':
        flash('This user is not a mentor')
        return redirect(url_for('index'))
    
    # Check if already requested or active
    existing = Mentorship.query.filter_by(
        mentor_id=mentor.id,
        mentee_id=current_user.id,
        status='pending'
    ).first()
    
    if existing:
        flash('You already have a pending request to this mentor')
        return redirect(url_for('user_profile', user_id=mentor.id))
    
    # Check if already active
    active = Mentorship.query.filter_by(
        mentor_id=mentor.id,
        mentee_id=current_user.id,
        status='active'
    ).first()
    
    if active:
        flash('You already have an active mentorship with this mentor')
        return redirect(url_for('user_profile', user_id=mentor.id))
    
    mentorship = Mentorship(
        mentor_id=mentor.id,
        mentee_id=current_user.id,
        status='pending'
    )
    db.session.add(mentorship)
    db.session.commit()
    
    flash('Mentorship request sent successfully')
    return redirect(url_for('user_profile', user_id=mentor.id))

# Learning analytics dashboard
@app.route('/analytics')
@login_required
def learning_analytics():
    if current_user.role == 'student':
        # Student analytics
        enrollments = Enrollment.query.filter_by(student_id=current_user.id, status='approved').all()
        
        analytics_data = []
        for enrollment in enrollments:
            course = Course.query.get(enrollment.course_id)
            analytics = LearningAnalytics.query.filter_by(
                student_id=current_user.id,
                course_id=course.id
            ).first()
            
            if analytics:
                analytics_data.append({
                    'course': course,
                    'module_completion': analytics.module_completion,
                    'lab_completion': analytics.lab_completion,
                    'assessment_scores': analytics.assessment_scores,
                    'last_accessed': analytics.last_accessed
                })
            else:
                analytics_data.append({
                    'course': course,
                    'module_completion': 0,
                    'lab_completion': 0,
                    'assessment_scores': 0,
                    'last_accessed': None
                })
        
        return render_template('student_analytics.html', analytics_data=analytics_data)
    
    elif current_user.role == 'instructor':
        # Instructor analytics
        courses = Course.query.filter_by(instructor_id=current_user.id).all()
        
        course_data = []
        for course in courses:
            enrollments = Enrollment.query.filter_by(course_id=course.id, status='approved').count()
            analytics = LearningAnalytics.query.filter_by(course_id=course.id).all()
            
            # Calculate averages
            if analytics:
                avg_module_completion = sum(a.module_completion or 0 for a in analytics) / len(analytics)
                avg_lab_completion = sum(a.lab_completion or 0 for a in analytics) / len(analytics)
                avg_assignment_scores = sum(a.assessment_scores or 0 for a in analytics) / len(analytics)
            else:
                avg_module_completion = 0
                avg_lab_completion = 0
                avg_assignment_scores = 0
            
            course_data.append({
                'course': course,
                'enrollments': enrollments,
                'avg_module_completion': avg_module_completion,
                'avg_lab_completion': avg_lab_completion,
                'avg_assignment_scores': avg_assignment_scores
            })
        
        return render_template('instructor_analytics.html', course_data=course_data)
    
    elif current_user.role == 'admin':
        # Admin analytics - system-wide
        total_users = User.query.count()
        total_courses = Course.query.count()
        total_enrollments = Enrollment.query.filter_by(status='approved').count()
        
        # Role distribution
        students = User.query.filter_by(role='student').count()
        instructors = User.query.filter_by(role='instructor').count()
        mentors = User.query.filter_by(role='mentor').count()
        
        # Enrollment trends
        enrollments_by_month = db.session.query(
            db.func.strftime('%Y-%m', Enrollment.enrolled_at).label('month'),
            db.func.count(Enrollment.id).label('count')
        ).group_by('month').order_by('month').all()
        
        return render_template('admin_analytics.html', 
                              total_users=total_users,
                              total_courses=total_courses,
                              total_enrollments=total_enrollments,
                              students=students,
                              instructors=instructors,
                              mentors=mentors,
                              enrollments_by_month=enrollments_by_month)
    
    else:
        flash('Access denied')
        return redirect(url_for('index'))

# Career resources
@app.route('/career_resources')
@login_required
def career_resources():
    resources = CareerResource.query.all()
    return render_template('career_resources.html', resources=resources)
# User profile
@app.route('/user/<int:user_id>')
@login_required
def user_profile(user_id):
    user = User.query.get_or_404(user_id)
    
    # Get user's enrollments
    if user.role == 'student':
        enrollments = Enrollment.query.filter_by(student_id=user.id, status='approved').all()
        courses = [Course.query.get(e.course_id) for e in enrollments]
    else:
        courses = []
    
    # Get user's mentorships
    if user.role == 'mentor':
        mentorships = Mentorship.query.filter_by(mentor_id=user.id).all()
    elif user.role == 'student':
        mentorships = Mentorship.query.filter_by(mentee_id=user.id).all()
    else:
        mentorships = []
    
    return render_template('user_profile.html', user=user, courses=courses, mentorships=mentorships)

# Student Dashboard
@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        flash('Access denied')
        return redirect(url_for('index'))
    
    # Get all enrollments for this student
    enrollments = Enrollment.query.filter_by(student_id=current_user.id, status='approved').all()
    enrolled_courses = []
    
    for enrollment in enrollments:
        course = Course.query.get(enrollment.course_id)
        enrolled_courses.append({
            'course': course,
            'status': enrollment.status,
            'enrolled_at': enrollment.enrolled_at
        })
    
    # Get recent activity
    recent_threads = DiscussionThread.query.filter_by(author_id=current_user.id).order_by(DiscussionThread.created_at.desc()).limit(5).all()
    
    return render_template('student_dashboard.html', enrolled_courses=enrolled_courses, recent_threads=recent_threads)

# Instructor Dashboard
# Instructor Dashboard
@app.route('/instructor/dashboard')
@login_required
def instructor_dashboard():
    if current_user.role != 'instructor' and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    # Get courses taught by this instructor
    courses = Course.query.filter_by(instructor_id=current_user.id).all()
    
    # Get all pending enrollments for these courses
    pending_enrollments = []
    for course in courses:
        enrollments = Enrollment.query.filter_by(course_id=course.id, status='pending').all()
        pending_enrollments.extend(enrollments)
    
    # Calculate total students
    total_students = 0
    for course in courses:
        total_students += Enrollment.query.filter_by(course_id=course.id, status='approved').count()
    
    return render_template('instructor_dashboard.html', 
                          courses=courses, 
                          pending_enrollments=pending_enrollments,
                          total_students=total_students)
# Approve Enrollment
@app.route('/enrollment/<int:enrollment_id>/approve', methods=['POST'])
@login_required
def approve_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    course = Course.query.get(enrollment.course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('instructor_dashboard'))
    
    enrollment.status = 'approved'
    db.session.commit()
    flash('Enrollment approved successfully!')
    return redirect(url_for('instructor_dashboard'))

# Reject Enrollment
@app.route('/enrollment/<int:enrollment_id>/reject', methods=['POST'])
@login_required
def reject_enrollment(enrollment_id):
    enrollment = Enrollment.query.get_or_404(enrollment_id)
    course = Course.query.get(enrollment.course_id)
    
    # Check if user is the instructor of this course or an admin
    if course.instructor_id != current_user.id and current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('instructor_dashboard'))
    
    enrollment.status = 'rejected'
    db.session.commit()
    flash('Enrollment rejected successfully!')
    return redirect(url_for('instructor_dashboard'))
# Admin Dashboard
@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Access denied')
        return redirect(url_for('index'))
    
    # Get all pending enrollments
    pending_enrollments = []
    enrollments = Enrollment.query.filter_by(status='pending').all()
    
    for enrollment in enrollments:
        course = Course.query.get(enrollment.course_id)
        student = User.query.get(enrollment.student_id)
        instructor = User.query.get(course.instructor_id)
        
        pending_enrollments.append({
            'enrollment': enrollment,
            'course': course,
            'student': student,
            'instructor': instructor
        })
    
    # Get all courses
    courses = Course.query.all()
    
    # Get all users
    users = User.query.all()
    
    return render_template(
        'admin_dashboard.html',
        pending_enrollments=pending_enrollments,
        courses=courses,
        users=users
    )

# Approve Enrollment (Admin/Instructor)
