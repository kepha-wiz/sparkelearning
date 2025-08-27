from app import app, db
from app.models import (User, Course, InteractiveModule, VirtualLab, Assessment, Question, CapstoneProject, 
                      Webinar, DiscussionThread, DiscussionReply, Mentorship, CareerResource, 
                      LearningAnalytics, Enrollment)
from datetime import datetime, timedelta, timezone

with app.app_context():
    # Drop all tables to start fresh
    db.drop_all()
    
    # Create all tables
    db.create_all()
    
    # Create admin user
    admin = User(username='admin', role='admin', bio='System administrator with expertise in data science and education.')
    admin.set_password('adminpassword')
    db.session.add(admin)
    db.session.commit()
    
    # Create a sample instructor
    instructor = User(username='instructor', role='instructor', 
                    bio='Dr. Sarah Johnson is a data scientist with 10+ years of experience in academia and industry. She holds a PhD in Statistics from MIT and has worked with companies like Google and Microsoft on various machine learning projects.')
    instructor.set_password('instructorpassword')
    db.session.add(instructor)
    db.session.commit()
    
    # Create a sample student
    student = User(username='student', role='student', 
                  bio='Aspiring data scientist with a background in computer science. Interested in machine learning and data visualization.')
    student.set_password('studentpassword')
    db.session.add(student)
    db.session.commit()
    
    # Create Data Science Core Course
    ds_course = Course(
        title='Data Science Fundamentals',
        description='Master the fundamentals of data science including Python programming, statistical analysis, data visualization, and machine learning. This comprehensive course will take you from beginner to proficient data scientist through hands-on projects and real-world applications.',
        instructor_id=instructor.id
    )
    db.session.add(ds_course)
    db.session.commit()
    
    # Create Interactive Modules with realistic content
    module1 = InteractiveModule(
        title='Introduction to Python for Data Science',
        content='''<h2>Module Overview</h2>
<p>Python is the most popular programming language for data science. In this module, you'll learn the fundamentals of Python programming with a focus on data science applications.</p>

<h3>What You'll Learn</h3>
<ul>
    <li>Python syntax and basic programming concepts</li>
    <li>Data structures: lists, dictionaries, tuples, sets</li>
    <li>Control flow: conditionals and loops</li>
    <li>Functions and modules</li>
    <li>Working with external libraries</li>
</ul>''',
        course_id=ds_course.id,
        order=1,
        module_type='text'
    )
    db.session.add(module1)
    
    # Create Virtual Labs with realistic content
    lab1 = VirtualLab(
        title='Python Programming Lab',
        description='Practice Python programming fundamentals with hands-on exercises. This lab will help you solidify your understanding of Python basics through practical coding exercises.',
        instructions='''<h2>Lab Instructions</h2>
<p>In this lab, you'll practice Python programming fundamentals through a series of exercises. Follow the instructions below to complete the lab.</p>

<h3>Lab Objectives</h3>
<ul>
    <li>Practice working with Python data structures</li>
    <li>Implement functions to solve specific problems</li>
    <li>Apply control flow and iteration techniques</li>
    <li>Work with external libraries like NumPy and Pandas</li>
</ul>''',
        course_id=ds_course.id
    )
    db.session.add(lab1)
    
    # Create Assessments
    assessment1 = Assessment(
        title='Python Programming Quiz',
        description='Test your knowledge of Python programming basics.',
        course_id=ds_course.id,
        assessment_type='quiz',
        due_date=datetime.now(timezone.utc) + timedelta(days=7)
    )
    db.session.add(assessment1)
    db.session.commit()  # Commit to get the assessment ID
    
    # Add questions to the assessment
    q1 = Question(
        content='Which of the following is used to create a list in Python?',
        options='["list()", "[]", "{}", "()"]',
        correct_answer=1,
        assessment_id=assessment1.id
    )
    db.session.add(q1)
    
    q2 = Question(
        content='What does the `len()` function do in Python?',
        options='["Returns the length of an object", "Creates a list", "Converts to string", "Finds the maximum value"]',
        correct_answer=0,
        assessment_id=assessment1.id
    )
    db.session.add(q2)
    
    # Create Capstone Project
    project1 = CapstoneProject(
        title='Customer Segmentation Analysis',
        description='Perform customer segmentation analysis using clustering algorithms on a real dataset.',
        requirements='''1. Data preprocessing and cleaning
2. Exploratory data analysis
3. Feature engineering
4. Implement clustering algorithms (K-means, hierarchical clustering)
5. Determine the optimal number of clusters
6. Interpret the clusters and provide business insights
7. Visualize the clusters
8. Document your methodology and findings''',
        course_id=ds_course.id
    )
    db.session.add(project1)
    
    # Create Webinar
    webinar1 = Webinar(
        title='Introduction to Machine Learning',
        description='Learn the basics of machine learning and its applications in data science.',
        scheduled_at=datetime.now(timezone.utc) + timedelta(days=5),
        duration=90,
        course_id=ds_course.id
    )
    db.session.add(webinar1)
    
    # Create Discussion Threads
    thread1 = DiscussionThread(
        title='Welcome to the Data Science Course!',
        content='Welcome everyone! I\'m excited to have you in this course. Please introduce yourself and share your goals for this course.',
        course_id=ds_course.id,
        author_id=instructor.id
    )
    db.session.add(thread1)
    
    thread2 = DiscussionThread(
        title='Python Resources',
        content='I wanted to share some great Python learning resources I\'ve found:\n\n1. Python for Data Analysis by Wes McKinney\n2. Real Python website (realpython.com)\n3. Python Data Science Handbook by Jake VanderPlas\n\nWhat other resources would you recommend?',
        course_id=ds_course.id,
        author_id=student.id
    )
    db.session.add(thread2)
    
    # Create Replies
    reply1 = DiscussionReply(
        content='Welcome everyone! I\'m Dr. Sarah Johnson, your instructor for this course. I have over 10 years of experience in data science and I\'m excited to share my knowledge with you. Please don\'t hesitate to ask questions and participate in discussions.',
        thread_id=thread1.id,
        author_id=instructor.id
    )
    db.session.add(reply1)
    
    reply2 = DiscussionReply(
        content='Hi everyone! I\'m Alex, a computer science student interested in transitioning to data science. My goal for this course is to gain practical skills that I can apply to real-world problems. Looking forward to learning with all of you!',
        thread_id=thread1.id,
        author_id=student.id
    )
    db.session.add(reply2)
    
    # Create Enrollment
    enrollment = Enrollment(
        student_id=student.id,
        course_id=ds_course.id,
        status='approved'
    )
    db.session.add(enrollment)
    
    # Create Career Resources
    resource1 = CareerResource(
        title='Data Science Resume Template',
        content='Professional resume template tailored for data science positions. Includes sections for technical skills, projects, and work experience.',
        resource_type='resume',
        file_path='app/static/career_resources/data_science_resume_template.docx'
    )
    db.session.add(resource1)
    
    resource2 = CareerResource(
        title='Common Data Science Interview Questions',
        content='A comprehensive list of technical and behavioral interview questions for data science roles. Includes questions about statistics, programming, machine learning, and problem-solving.',
        resource_type='interview',
        file_path='app/static/career_resources/data_science_interview_questions.pdf'
    )
    db.session.add(resource2)
    
    # Create Learning Analytics
    analytics = LearningAnalytics(
        student_id=student.id,
        course_id=ds_course.id,
        module_progress='[1]',
        lab_progress='[]',
        assessment_scores='{}'
    )
    db.session.add(analytics)
    
    # Commit all changes
    db.session.commit()
    
    print("Database initialized successfully!")
    print("Admin user: username=admin, password=adminpassword")
    print("Instructor user: username=instructor, role='instructor', password=instructorpassword")
    print("Student user: username=student, password=studentpassword")
    print("Data Science Core Course created with realistic modules, labs, assessments, and capstone project")