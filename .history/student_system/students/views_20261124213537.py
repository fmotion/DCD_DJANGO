from django.shortcuts import render, redirect
from .models import Student


def home(request):
    return render(request, 'students/home.html')


def about(request):
    return render(request, 'students/about.html')


def student_list(request):
    if request.method == 'POST':
        nameCMSM = request.POST.get('name', '').strip()
        courseCMSM = request.POST.get('course', '').strip()
        emailCMSM = request.POST.get('email', '').strip()

        if nameCMSM and courseCMSM:
            Student.objects.create(
                name=nameCMSM,
                course=courseCMSM,
                email=emailCMSM or None
            )

        return redirect('student_list')

    studentsCMSM = Student.objects.all()

    return render(request, 'students/student_list.html', {
        'studentsCMSM': studentsCMSM
    })