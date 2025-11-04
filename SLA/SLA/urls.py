"""SLA URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login, name='login'),
    path('signup/', views.signup, name='signup'),
    path('donation/', views.donation_page, name='donation_page'),
    path('donation/payment/', views.donation_payment, name='donation_payment'),
    path('donation/success/', views.donation_complete, name='donation_complete'),
    path('expert_teachers/', views.expert_teachers, name='expert_teachers'),
    path('interactive_lessons/', views.interactive_lessons, name='interactive_lessons'),
    path('online_platform/', views.online_platform, name='online_platform'),
    path('certification/', views.certification_page, name='certification_page'),
    path('feedback/recent/', views.feedback_page, name='recent_feedback'),


# teacher 
    path('teacher/index/', views.teacher_index, name='teacher_index'),
    path('teacher/logout/', views.teacher_logout, name='teacher_logout'),
    path('teacher/courses/', views.teacher_courses, name='teacher_courses'),
    path('teacher/profile/', views.profile, name='profile'),
    path('teacher/reports/', views.teacher_reports, name='teacher_reports'),
    path('teacher/reports_detail/<int:student_id>/', views.teacher_report_detail, name='teacher_reports_detail'),
    
    #add quiz
    path('teacher/add_quiz/', __import__('appadmin.views', fromlist=['teacher_add_quiz']).teacher_add_quiz, name='teacher_add_quiz'),
    path('add_questions/', __import__('appadmin.views', fromlist=['add_questions']).add_questions, name='add_questions'),
    path('teacher/add_questions/', __import__('appadmin.views', fromlist=['add_questions']).add_questions, name='teacher_add_questions'),
    path('teacher/quizzes/', views.teacher_quizzes, name='teacher_quizzes'),
    path('teacher/quiz/<int:quiz_id>/', views.teacher_quiz_detail, name='teacher_quiz_detail'),

    # teacher playlist detail
    path('teacher/playlist/<int:playlist_id>/', views.teacher_playlist_detail, name='teacher_playlist_detail'),

    # Playlist creation (handled in appadmin.views)
    path('teacher/playlist/add/', __import__('appadmin.views', fromlist=['create_playlist']).create_playlist, name='teacher_create_playlist'),
    path('teacher/playlist/add_video/', __import__('appadmin.views', fromlist=['add_video']).add_video, name='teacher_add_video'),
    # teacher add pdf
    path('teacher/playlist/add_pdf/', views.teacher_add_pdf, name='teacher_add_pdf'),
    path('teacher/pdf_details/<int:playlist_id>/', views.teacher_pdf_details, name='teacher_pdf_details'),
# student
    path('student/index/', views.student_index, name='student_index'), 
    path('student/courses/', views.student_courses, name='student_courses'),
    path('student/profile/', views.student_profile, name='student_profile'),
    # student playlist detail
    path('student/playlist/<int:playlist_id>/', views.student_playlist_detail, name='student_playlist_detail'),
    path('student/home/', views.student_home, name='student_home'),
    path('student/logout/', views.student_logout, name='student_logout'),
    path('student/quizzes/', views.student_quizzes, name='student_quizzes'),

    path('student/playlist/<int:playlist_id>/', views.student_playlist_detail, name='student_playlist_detail'),
    path('student/search/', views.search_playlists, name='search_playlists'),
    path('student/quiz/<int:quiz_id>/', views.student_quiz_detail, name='student_quiz_detail'),
    path('student/pdf_details/<int:playlist_id>/', views.student_pdf_details, name='student_pdf_details'),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

