# Teacher: show all videos in a playlist
from django.urls import reverse
from urllib import request
from django.shortcuts import render, redirect, get_object_or_404
from appadmin.models import QuizQuestions, Signupdata_db,Playlist,Video,feedback,Quiz,Donation, PDF, StudentQuizResults
import random,qrcode,base64
from io import BytesIO
from django.conf import settings
import os
from django.core.files.storage import FileSystemStorage
from appadmin.ai_check import transcribe_video, is_video_related
from django.utils import timezone

# Home Pages
def home(request):
    msg = {}
    if request.method == "POST":
        f_name = request.POST.get("name")
        f_email = request.POST.get("email")
        f_msg = request.POST.get("message")
        f_category = request.POST.get("category")
        f_rating = request.POST.get("rating")

        feedback.objects.create(
            name=f_name,
            email=f_email,
            message=f_msg,
            category=f_category,
            rating=f_rating
        )
        if f_name and f_email and f_msg:
            msg = {'success': 'Thank you for your feedback!'}
    return render(request, 'index.html', {'messages': msg})

def about(request):
    return render(request, 'about.html')

def services(request):
    return render(request, 'services.html')

def contact(request):
    return render(request, 'contact.html')

# Teacher profile view
def profile(request):
    return render(request, 'teacher/profile.html')

# Login View
def login(request):
    msg = {}
    context = {}
    signup_success = request.session.pop('signup_success', False)
    if request.method == "POST":
        usertype = request.POST.get('usertype')
        context = {"usertype": usertype}

        # If only usertype is posted, show the next step (login form for that type)
        if (
            'login_id' not in request.POST and
            'password' not in request.POST
        ):
            render_context = {**context, 'messages': msg}
            return render(request, 'login.html', render_context)

        # Otherwise, process the login
        login_id = request.POST.get('login_id') or request.POST.get('Login_ID')
        userpassword = request.POST.get('password') or request.POST.get('Password')
        Department = request.POST.get('Department')

        userdb = Signupdata_db.objects.filter(loginid_db=login_id, department=Department).first()
        print(f"Login attempt: login_id={login_id}, userpassword={userpassword}")
        print(f"User found: {userdb}")
        from django.contrib.auth.hashers import check_password
        if userdb:
            password_match = check_password(userpassword, userdb.passworddb)
            print(f"Password match: {password_match}")
            if password_match:
                request.session['login_success'] = True
                request.session['login_id'] = userdb.loginid_db
                # Update last_active for students
                if userdb.user_type == "student" or userdb.user_type == "Student":
                    userdb.last_active = timezone.now()
                    userdb.save()
                if userdb.user_type == "teacher" or userdb.user_type == "Teacher":
                    return redirect('teacher_index')
                else:
                    return redirect('student_index')
        msg = {'error': 'Invalid login ID or password. Please check your Login ID and Password.'}

    render_context = {**context, 'messages': msg, 'signup_success': signup_success}
    return render(request, 'login.html', render_context)

# Signup View
def signup(request):
    msg = {}
    context = {}
    if request.method == "POST":
        usertype = request.POST.get("usertype")
        context = {"usertype": usertype}

        # If only usertype is posted, show the next step (student/teacher form)
        if (
            'Username' not in request.POST and
            'Password' not in request.POST and
            'Confirm_Password' not in request.POST
        ):
            render_context = {**context, 'messages': msg}
            return render(request, 'signup.html', render_context)

        # Otherwise, process the full signup
        username = request.POST.get('Username')
        user_contact = request.POST.get('Contact_No')
        useremail = request.POST.get('Email')
        userpassword = request.POST.get('Password')
        confirm_password = request.POST.get('Confirm_Password')
        department = request.POST.get('Department')

        # First, check password match
        if userpassword != confirm_password:
            msg = {'error': 'Passwords do not match.'}
        else:

            from django.contrib.auth.hashers import make_password
            hashed_password = make_password(userpassword)

            # Generate a unique user_id for loginid_db
            from appadmin.models import Signupdata_db
            while True:
                user_id = random.randint(1000000000, 9999999999)
                if not Signupdata_db.objects.filter(loginid_db=user_id).exists():
                    break
                
            if usertype == "Teacher":
                msg = {'success': f'Teacher registered successfully. Your ID is {user_id}'}
            else:
                msg = {'success': f'Student registered successfully. Your ID is {user_id}'}


            # Save user to database
            Signupdata_db.objects.create(
                usernamedb=username,
                contactdb=user_contact,
                emaildb=useremail,
                passworddb=hashed_password,
                loginid_db=user_id,
                user_type=usertype,
                department=department
            )
            # Set session variable for signup success and redirect to login
            request.session['signup_success'] = True
            

    # Merge msg and context for rendering
    render_context = {**context, 'messages': msg}
    return render(request, 'signup.html', render_context)

def donation_page(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        amount = request.POST.get('amount')
        # Save donation details if needed
        if request.POST.get('action') == 'paid':
            Donation.objects.create(name=name, email=email, amount=amount)
        # Redirect to payment page with amount as GET parameter
        return redirect(f'{reverse("donation_payment")}?amount={amount}')
    
    return render(request, 'donation.html')

def donation_payment(request):
    amount = request.GET.get('amount')
    qr_code_base64 = None
    upi_id = "rajatchouksey2005@okicici"
    upi_url = f"upi://pay?pa={upi_id}&pn=Rajat%20Chouksey&am={amount}&cu=INR"
    # Generate QR code for UPI payment
    qr = qrcode.make(upi_url)
    buffer = BytesIO()
    qr.save(buffer, format="PNG")
    qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
    if request.method == 'POST':
        if request.POST.get('action') == 'paid':
            request.session['donation_success'] = True
            return redirect('donation_complete')
    return render(request, 'donation_payment.html', {
        'amount': amount,
        'upi_id': upi_id,
        'qr_code_base64': qr_code_base64,
    })

def donation_complete(request):
    if not request.session.get('donation_success'):
        return redirect('donation_payment')
    return render(request, 'donation_complete.html')

def expert_teachers(request):
    return render(request, 'expert_teacher.html')

def interactive_lessons(request):
    button_clicked = request.POST.get('action')
    if button_clicked == 'signup':
        return redirect('signup')
    return render(request, 'interactive_lessons.html')

def online_platform(request):
    return render(request, 'online_platform.html')

def certification_page(request):
    return render(request, 'certification.html')

def feedback_page(request):
    category = request.GET.get('category', '').strip().lower()
    if category and category != 'all':
        feedbacks = feedback.objects.filter(category__iexact=category).order_by('-submitted_at')
    else:
        feedbacks = feedback.objects.all().order_by('-submitted_at')
    return render(request, 'recent_feedback.html', {
        'feedbacks': feedbacks,
        'selected_category': category or 'all'
    })


# teacher block

def teacher_index(request):
    if not request.session.get('login_success'):
        return redirect('login')
    return render(request, 'teacher/index.html')

def teacher_logout(request):
    request.session.flush()  # Clear all session data
    return redirect('home')

def teacher_courses(request):
    if not request.session.get('login_success'):
        return redirect('login')
    playlists = Playlist.objects.all()
    search_query = request.GET.get('search')
    if search_query:
        filter_playlist = playlists.filter(title__icontains=search_query)
    else:
        filter_playlist = playlists
    return render(request, 'teacher/courses.html', {'playlists': filter_playlist})



def teacher_playlist_detail(request, playlist_id):
    if not request.session.get('login_success'):
        return redirect('login')
    playlist = Playlist.objects.get(id=playlist_id)
    videos = playlist.videos.all()
    return render(request, 'teacher/playlist_detail.html', {'playlist': playlist, 'videos': videos})




def teacher_reports(request):
    if not request.session.get('login_success'):
        return redirect('login')
    student_details=[]
    student_details = Signupdata_db.objects.filter(user_type='Student')
    student_details_count = student_details.count()
    search_query = request.GET.get('search')
    if search_query:
        student_details = student_details.filter(usernamedb__icontains=search_query)
    # average_completion = student_details.aggregate(Avg('course__completion_percentage'))['course__completion_percentage__avg'] or 0
    # average_rating = student_details.aggregate(Avg('course__rating'))['course__rating__avg'] or 0
    return render(request, 'teacher/reports.html', {'student_details': student_details, 'student_details_count': student_details_count})

def teacher_report_detail(request, student_id):
    if not request.session.get('login_success'):
        return redirect('login')

    student = get_object_or_404(Signupdata_db, id=student_id)

    # Fetch all quiz results for this student
    results_qs = StudentQuizResults.objects.filter(student=student).select_related('quiz')

    results = []
    for r in results_qs:
        quiz = r.quiz
        # total questions for the quiz (safe check)
        try:
            total_questions = quiz.questions.count()
        except Exception:
            total_questions = 0

        # percent: if total_questions > 0 compute percentage, otherwise keep raw score
        percent = int((r.score / total_questions) * 100) if total_questions > 0 else int(r.score or 0)

        results.append({
            'quiz_title': quiz.title,
            'score': r.score,
            'total_questions': total_questions,
            'percent': percent,
            'attempt': r,  # whole object if template needs date or id
        })

    quizzes_taken = len(results)
    average_percent = int(sum([item['percent'] for item in results]) / quizzes_taken) if quizzes_taken else 0
    highest_percent = max([item['percent'] for item in results]) if quizzes_taken else 0
    lowest_percent = min([item['percent'] for item in results]) if quizzes_taken else 0

    return render(request, 'teacher/reports_detail.html', {
        'student': student,
        'results': results,
        'quizzes_taken': quizzes_taken,
        'average_percent': average_percent,
        'highest_percent': highest_percent,
        'lowest_percent': lowest_percent,
    })

def teacher_add_quiz(request):
    playlists = Playlist.objects.all()
    if not request.session.get('login_success'):
        return redirect('login')
    if request.method == "POST":
        quiz_title = request.POST.get('quiz_title')
        quiz_description = request.POST.get('quiz_description')
        playlist_title = request.POST.get('playlist')

        # compare quiz playlist title it is valid
        if not Playlist.objects.filter(title=playlist_title).exists():
            return render(request, 'teacher/add_quiz.html', {'error': 'Invalid playlist selected.'})

        # Save the quiz data (you'll need to implement the Quiz model and save logic)
        playlist_id = request.POST.get('playlist')
        playlist_obj = Playlist.objects.get(id=playlist_id)
        Quiz.objects.create(
            title=quiz_title,
            description=quiz_description,
            playlist=playlist_obj
        )
        return redirect('teacher_index')
    return render(request, 'teacher/add_quiz.html', {'playlists': playlists})

#for add questions in quiz
def add_questions(request):
    if request.method == "POST":
        question_text = request.POST.get('question')
        options = [
            request.POST.get('options_1'),
            request.POST.get('options_2'),
            request.POST.get('options_3'),
            request.POST.get('options_4'),
            request.POST.get('correct_option')
        ]
        # Save the question data (you'll need to implement the Question model and save logic)
        QuizQuestions.objects.create(
            text=question_text,
            options=options,
            answer=request.POST.get('correct_option')
        )
        if request.POST.get('action') == 'add_another':
            return redirect('add_questions')
        if request.POST.get('finish'):
            return redirect('teacher_index')
    return render(request, 'teacher/add_questions.html')

def teacher_quizzes(request):
    if not request.session.get('login_success'):
        return redirect('login')
    quizzes = Quiz.objects.all()
    search_query = request.GET.get('search')
    if search_query:
        quizzes = quizzes.filter(title__icontains=search_query)
    else:
        quizzes = quizzes
    return render(request, 'teacher/quiz.html', {'quizzes': quizzes})

def teacher_quiz_detail(request, quiz_id):
    quiz = Quiz.objects.get(id=quiz_id)
    raw_questions = QuizQuestions.objects.filter(quiz=quiz)
    questions = []
    for q in raw_questions:
        options_list = q.options  # Use the list directly
        question_dict = {
            'text': q.question_text,
            'options': []
        }
        for opt in options_list:
            question_dict['options'].append({
                'text': opt,
                'is_correct': opt == q.answer  # Mark correct option
            })
        questions.append(question_dict)
    return render(request, 'teacher/quiz_detail.html', {
        'quiz': quiz,
        'questions': questions
    })
    
    #teacher add pdf for notes
def teacher_add_pdf(request):
    playlists = Playlist.objects.all()
    if not request.session.get('login_success'):
        return redirect('login')
    if request.method == "POST":
       pdf = request.FILES.get('pdf_file')
       pdf_title = request.POST.get('title')
       playlist_id = request.POST.get('playlist')
       playlist_obj = Playlist.objects.get(id=playlist_id)
       PDF.objects.create(
           title=pdf_title,
           playlist=playlist_obj,
           pdf_file=pdf
       )
       return redirect('teacher_index')
    return render(request, 'teacher/add_pdf.html', {'playlists': playlists})

def teacher_pdf_details(request, playlist_id):
    playlist = Playlist.objects.get(id=playlist_id)
    pdfs = playlist.pdfs.all()
    return render(request, 'teacher/pdf_details.html', {'pdfs': pdfs, 'playlist': playlist})

# for student

def student_index(request):
    if not request.session.get('login_success'):
        return redirect('login')
    return render(request, 'student/index.html')

# Show a selected playlist and its videos to students
def student_playlist_detail(request, playlist_id):
    if not request.session.get('login_success'):
        return redirect('login')
    playlist = Playlist.objects.get(id=playlist_id)
    videos = Video.objects.filter(playlist=playlist)
    return render(request, 'student/playlist_detail.html', {'playlist': playlist, 'videos': videos})

def student_courses(request):
    if not request.session.get('login_success'):
        return redirect('login')
    # Get the logged-in student (by session or however you store it)
    playlists = Playlist.objects.all()
    search_query = request.GET.get('search')
    if search_query:
        filter_playlist = playlists.filter(title__icontains=search_query)
    else:
        filter_playlist = playlists
    return render(request, 'student/courses.html', {'playlists': filter_playlist})

def student_profile(request):
    if not request.session.get('login_success'):
        return redirect('login')
    # user_id = request.session.get('user_id')
    # if not user_id:
    #     return redirect('login')
    # user = Signupdata_db.objects.get(id=user_id)
    return render(request, 'student/profile.html')

def student_home(request):
    if not request.session.get('login_success'):
        return redirect('login')
    return render(request, 'student/home.html')

def student_logout(request):
    request.session.flush()  # Clear all session data
    return redirect('home')

def student_quizzes(request):
    if not request.session.get('login_success'):
        return redirect('login')
    quizzes = Quiz.objects.all()
    search_query = request.GET.get('search')
    if search_query:
        quizzes = quizzes.filter(title__icontains=search_query)
    else:
        quizzes = quizzes
    return render(request, 'student/quiz.html', {'quizzes': quizzes})

def search_playlists(request):
    if not request.session.get('login_success'):
        return redirect('login')
    search_playlists = request.GET.get('search')
    if search_playlists:
        playlists = Playlist.objects.filter(title__icontains=search_playlists)
    d={
        's_playlists': playlists
    }
    return render(request, 'student/courses.html', d)

def student_quiz_detail(request, quiz_id):
    if not request.session.get('login_success'):
        return redirect('login')
    quiz = Quiz.objects.get(id=quiz_id)
    questions = list(quiz.questions.all())
    question_index = int(request.POST.get('question_index', 0))
    selected_answers = request.session.get('selected_answers', {})
    result = None

    if request.method == 'POST':
        if request.POST.get('action') == 'next':
            selected_option = request.POST.get('selected_option')
            selected_answers[str(question_index)] = selected_option
            request.session['selected_answers'] = selected_answers
            question_index += 1
            score = 0
            for idx, question in enumerate(questions):
                if str(idx) in selected_answers and selected_answers[str(idx)] == question.answer:
                    score += 1
        elif request.POST.get('action') == 'finish':
            selected_option = request.POST.get('selected_option')
            selected_answers[str(question_index)] = selected_option
            request.session['selected_answers'] = selected_answers
            # Calculate score
            score = 0
            for idx, question in enumerate(questions):
                if str(idx) in selected_answers and selected_answers[str(idx)] == question.answer:
                    score += 1

            result = {
                'score': score,
                'total': len(questions)
            }

            # --- new: persist result for student+quiz ---
            # resolve logged-in student (accepts login_id or student_id)
            session_val = request.session.get('login_id') or request.session.get('student_id')
            if session_val:
                student = Signupdata_db.objects.filter(loginid_db=session_val).first() or Signupdata_db.objects.filter(id=session_val).first()
                if student:
                        # create or update one row per student+quiz
                        obj, created = StudentQuizResults.objects.update_or_create(
                            student=student,
                            quiz=quiz,
                            defaults={'score': score}
                        )

            # Clear answers from session after showing result
            if 'selected_answers' in request.session:
                del request.session['selected_answers']
        if request.POST.get('action') == 'home':
            return redirect('student_index')

    current_question = questions[question_index] if question_index < len(questions) else None
    return render(request, 'student/quiz_detail.html', {
        'quiz': quiz,
        'questions': questions,
        'question_index': question_index,
        'current_question': current_question,
        'result': result
    })
    

def student_pdf_details(request, playlist_id):
    if not request.session.get('login_success'):
        return redirect('login')
    playlist = Playlist.objects.get(id=playlist_id)
    pdfs = playlist.pdfs.all()
    return render(request, 'student/pdf-details.html', {
        'playlist': playlist,
        'pdfs': pdfs
    })

def calculate_score(post_data):
    quiz_id = post_data.get('quiz_id')
    quiz = Quiz.objects.get(id=quiz_id)
    questions = quiz.questions.all()
    score = 0
    for idx, question in enumerate(questions):
        selected_option = post_data.get(f'question_{idx}')
        if selected_option == question.answer:
            score += 1
    return score
