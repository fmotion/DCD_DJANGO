from django.shortcuts import render, redirect
from .models import Student


def home(request):
    return render(request, 'students/home.html')


def about(request):
    return render(request, 'students/about.html')


def student_list(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        course = request.POST.get('course', '').strip()
        email = request.POST.get('email', '').strip()

        if name and course:
            Student.objects.create(
                name=name,
                course=course,
                email=email or None
            )

        return redirect('student_list')

    students = Student.objects.all()

    return render(request, 'students/student_list.html', {
        'students': students
    })