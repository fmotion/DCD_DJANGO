from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render

from .forms import CourseForm, StudentForm, TeacherForm
from .models import Course, Student, preview_identifier
from teachers.models import Teacher


def home(request):
    return render(request, 'students/home.html')


def about(request):
    return render(request, 'students/about.html')


def _record_list(request, model, entity, entity_label, filter_field, filter_label):
    filter_value = request.GET.get(filter_field, '').strip()
    search_query = request.GET.get('q', '').strip()
    queryset = model.objects.select_related('course').all().order_by('last_name', 'first_name', 'id')
    if filter_value:
        queryset = queryset.filter(course_id=filter_value)
    if search_query:
        queryset = queryset.filter(
            Q(id__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(middle_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
        )
    page_obj = Paginator(queryset, 10).get_page(request.GET.get('page'))
    return render(request, f'students/{entity}_list.html', {
        'records': page_obj.object_list,
        'page_obj': page_obj,
        'is_paginated': page_obj.paginator.num_pages > 1,
        'filter_options': Course.objects.order_by('name'),
        'filter_value': filter_value,
        'filter_field': filter_field,
        'filter_label': filter_label,
        'search_query': search_query,
        'entity': entity,
        'entity_label': entity_label,
    })


def student_list(request):
    return _record_list(request, Student, 'student', 'Student', 'course', 'Course')


def teacher_list(request):
    return _record_list(request, Teacher, 'teacher', 'Teacher', 'course', 'Course')


def _record_detail(request, model, entity, entity_label, pk):
    record = get_object_or_404(model, pk=pk)
    return render(request, f'students/{entity}_detail.html', {
        'record': record, 'entity': entity, 'entity_label': entity_label,
    })


def student_detail(request, pk):
    return _record_detail(request, Student, 'student', 'Student', pk)


def teacher_detail(request, pk):
    return _record_detail(request, Teacher, 'teacher', 'Teacher', pk)


def _record_form(request, form_class, model, entity, entity_label, pk=None, template_name='students/record_form.html'):
    record = get_object_or_404(model, pk=pk) if pk else None
    form = form_class(request.POST or None, instance=record)
    if request.method == 'POST':
        if form.is_valid():
            saved_record = form.save()
            messages.success(request, f'{entity_label} saved successfully.')
            return redirect(f'{entity}_detail', pk=saved_record.pk)
        messages.error(request, 'Please correct the errors below.')
    return render(request, template_name, {
        'form': form, 'object': record, 'entity': entity, 'entity_label': entity_label,
        'id_preview': record.pk if record else preview_identifier('SC' if entity == 'student' else 'TC'),
    })


def student_create(request):
    return _record_form(request, StudentForm, Student, 'student', 'Student', template_name='students/student_form.html')


def student_edit(request, pk):
    return _record_form(request, StudentForm, Student, 'student', 'Student', pk, 'students/student_form.html')


def teacher_create(request):
    return _record_form(request, TeacherForm, Teacher, 'teacher', 'Teacher')


def teacher_edit(request, pk):
    return _record_form(request, TeacherForm, Teacher, 'teacher', 'Teacher', pk)


def _record_delete(request, model, entity, entity_label, pk):
    record = get_object_or_404(model, pk=pk)
    if request.method == 'POST':
        record.delete()
        messages.success(request, f'{entity_label} deleted successfully.')
        return redirect(f'{entity}_list')
    return render(request, 'students/record_confirm_delete.html', {
        'object': record, 'entity': entity, 'entity_label': entity_label,
    })


def student_delete(request, pk):
    return _record_delete(request, Student, 'student', 'Student', pk)


def teacher_delete(request, pk):
    return _record_delete(request, Teacher, 'teacher', 'Teacher', pk)


def course_list(request):
    records = Course.objects.annotate(
        student_count=Count('students', distinct=True),
        teacher_count=Count('teachers', distinct=True),
    ).order_by('name')
    return render(request, 'students/course_list.html', {'records': records})


def _course_form(request, pk=None):
    course = get_object_or_404(Course, pk=pk) if pk else None
    form = CourseForm(request.POST or None, instance=course)
    if request.method == 'POST':
        if form.is_valid():
            saved_course = form.save()
            messages.success(request, f'Course "{saved_course}" saved successfully.')
            return redirect('course_list')
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'students/course_form.html', {'form': form, 'object': course})


def course_create(request):
    return _course_form(request)


def course_edit(request, pk):
    return _course_form(request, pk)


def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        try:
            with transaction.atomic():
                course.delete()
        except ProtectedError:
            messages.error(request, 'This course cannot be deleted because students or teachers are assigned to it.')
            return redirect('course_list')
        messages.success(request, f'Course "{course}" deleted successfully.')
        return redirect('course_list')
    return render(request, 'students/course_confirm_delete.html', {'object': course})
