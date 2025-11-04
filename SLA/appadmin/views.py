from .models import Playlist, Quiz, Signupdata_db, QuizQuestions,Video
from django.shortcuts import render, redirect
# from appadmin.ai_check import transcribe_video, is_video_related
# import os
from django.core.files.storage import FileSystemStorage 

# Teacher creates a playlist
def create_playlist(request):
    students = Signupdata_db.objects.filter(user_type='Student')

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        student_ids = request.POST.getlist('students')
        playlist = Playlist.objects.create(title=title, description=description)
        if student_ids:
            playlist.students.set(student_ids)
        return redirect('/teacher/index/')

    if request.POST.get('action') == 'home':
        return redirect('/teacher/index/')
    if request.POST.get('action') == 'create_playlist':
        return redirect('/teacher/index/')
    return render(request, 'teacher/playlist_form.html', {'students': students})


# Add video to playlist view
def add_video(request):
    playlists = Playlist.objects.all()
    if request.method == 'POST':
        playlist_id = request.POST.get('playlist')
        title = request.POST.get('title')
        description = request.POST.get('description')
        video_file = request.FILES.get('video_file')
        playlist = Playlist.objects.get(id=playlist_id)
        
        Video.objects.create(
            playlist=playlist,
            title=title,
            video_file=video_file,
            description=description
        )
        return redirect('/teacher/index/')
    return render(request, 'teacher/add_video.html', {'playlists': playlists})

# Add quiz list view
def teacher_add_quiz(request):
    if not request.session.get('login_success'):
        return redirect('login')

    playlists = Playlist.objects.all()

    if request.method == "POST":
        quiz_title = request.POST.get('quiz_title')
        quiz_description = request.POST.get('quiz_description')
        playlist_id = request.POST.get('playlist')

        # Validate description
        if not quiz_description or quiz_description.strip() == "":
            return render(request, 'teacher/add_quiz.html', {
                'playlists': playlists,
                'error': 'Quiz description cannot be empty.'
            })

        # Check if playlist exists by ID
        try:
            playlist_obj = Playlist.objects.get(id=playlist_id)
        except Playlist.DoesNotExist:
            return render(request, 'teacher/add_quiz.html', {'playlists': playlists, 'error': 'Invalid playlist selected.'})

        # Prevent duplicate quiz titles for the same playlist
        if Quiz.objects.filter(title=quiz_title, playlist=playlist_obj).exists():
            return render(request, 'teacher/add_quiz.html', {
                'playlists': playlists,
                'error': 'A quiz with this title already exists for the selected playlist. Please choose a different name.'
            })

        quiz = Quiz.objects.create(
            title=quiz_title,
            description=quiz_description,
            playlist=playlist_obj
        )
        # Store quiz_id in session for adding questions
        request.session['quiz_id'] = quiz.id
        return redirect('add_questions')
    return render(request, 'teacher/add_quiz.html', {'playlists': playlists})

# Add question view
def add_questions(request):
    quiz_id = request.session.get('quiz_id')
    if not quiz_id:
        return redirect('teacher_add_quiz')

    from .models import QuizQuestions, Quiz
    error = None
    if request.method == "POST":
        question_text = request.POST.get('question')
        options = [
            request.POST.get('options_1'),
            request.POST.get('options_2'),
            request.POST.get('options_3'),
            request.POST.get('options_4')
        ]
        correct_option_key = request.POST.get('correct_option')
        quiz = Quiz.objects.get(id=quiz_id)
        # Prevent duplicate questions in the same quiz
        if quiz.questions.filter(question_text=question_text).exists():
            error = 'This question already exists in this quiz. Please enter a different question.'
        else:
            # Map key to option text
            option_map = {
                'options_1': options[0],
                'options_2': options[1],
                'options_3': options[2],
                'options_4': options[3]
            }
            correct_option_text = option_map.get(correct_option_key, '')
            QuizQuestions.objects.create(
                quiz=quiz,
                question_text=question_text,
                options=options,
                answer=correct_option_text
            )
            if request.POST.get('action') == 'Add Another Question':
                return redirect('add_questions')
            if request.POST.get('action') == 'Finish':
                # Remove quiz_id from session after finishing
                del request.session['quiz_id']
                return redirect('teacher_index')
    quiz = Quiz.objects.get(id=quiz_id)
    questions = quiz.questions.all()
    return render(request, 'teacher/add_questions.html', {'quiz_id': quiz_id, 'error': error, 'questions': questions})