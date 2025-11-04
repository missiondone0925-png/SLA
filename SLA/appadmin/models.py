from django.db import models
from django.contrib.postgres.fields import JSONField  # For PostgreSQL
# For Django 3.1+, use models.JSONField
from django.utils import timezone

# Video model: videos belong to a playlist

class Video(models.Model):
    playlist = models.ForeignKey('Playlist', on_delete=models.CASCADE, related_name='videos')
    title = models.CharField(max_length=200)
    video_file = models.FileField(upload_to='videos/')
    description = models.TextField(blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

# Playlist model: created by teacher, visible to students
class Playlist(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    students = models.ManyToManyField('Signupdata_db', related_name='playlists', blank=True, limit_choices_to={'user_type': 'Student'})
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class feedback(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    message = models.TextField()
    category = models.CharField(max_length=100)
    rating = models.IntegerField()
    submitted_at = models.DateTimeField(auto_now_add=True)

class Donation(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)

class Signupdata_db(models.Model):
    usernamedb = models.CharField(max_length=100)
    contactdb = models.CharField(max_length=100)
    emaildb = models.EmailField(max_length=100)
    passworddb = models.CharField(max_length=100)
    loginid_db=models.CharField(default=0,max_length=100)
    User_types=[
        ('teacher','Teacher'),
        ('student','Student')
    ]
    user_type=models.CharField(max_length=8,choices=User_types,default='Student')
    department = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_active = models.DateTimeField(null=True, blank=True)



class Quiz(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    playlist = models.ForeignKey('Playlist', on_delete=models.CASCADE, related_name='quizzes')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class QuizQuestions(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    options = models.JSONField()  # Store options as a JSON field
    answer = models.CharField(max_length=200)

    def __str__(self):
        return self.question_text

class PDF(models.Model):
    title = models.CharField(max_length=200)
    playlist = models.ForeignKey('Playlist', on_delete=models.CASCADE, related_name='pdfs')
    pdf_file = models.FileField(upload_to='media/allpdf/', blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class StudentQuizResults(models.Model):
    student = models.ForeignKey(Signupdata_db, on_delete=models.CASCADE)  # Remove unique=True
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    score = models.IntegerField()