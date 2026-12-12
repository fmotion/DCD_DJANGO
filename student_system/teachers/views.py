from django.shortcuts import redirect

from students.views import _record_delete, _record_detail, _record_form, _record_list
from .forms import TeacherForm
from .models import Teacher


def teacher_list(request):
    return _record_list(request, Teacher, 'teacher', 'Teacher', 'course', 'Course')


def teacher_detail(request, pk):
    return _record_detail(request, Teacher, 'teacher', 'Teacher', pk)


def teacher_create(request):
    return _record_form(request, TeacherForm, Teacher, 'teacher', 'Teacher')


def teacher_edit(request, pk):
    return _record_form(request, TeacherForm, Teacher, 'teacher', 'Teacher', pk)


def teacher_delete(request, pk):
    return _record_delete(request, Teacher, 'teacher', 'Teacher', pk)
