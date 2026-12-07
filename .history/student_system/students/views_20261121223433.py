
from django.shortcuts import render
from .models import Student

def home(request):
    return render(request, 'students/home.html')

def about(request):
    return render(request, 'students/about.html')

def student_list(request):
    students = Student.objects.all()
    return render(request, 'students/student_list.html', {
        'students': students
    })
