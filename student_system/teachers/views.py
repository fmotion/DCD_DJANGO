from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TeacherForm
from .models import Teacher
from students.models import Course, preview_identifier


def teacher_list(request):
    course_code = request.GET.get('course', '').strip()
    search_query = request.GET.get('q', '').strip()
    queryset = Teacher.objects.select_related('course').all().order_by('last_name', 'first_name', 'id')
    if course_code:
        queryset = queryset.filter(course_id=course_code)
    if search_query:
        queryset = queryset.filter(
            Q(id__icontains=search_query)
            | Q(first_name__icontains=search_query)
            | Q(middle_name__icontains=search_query)
            | Q(last_name__icontains=search_query)
            | Q(email__icontains=search_query)
            | Q(department__icontains=search_query)
        )
    page_obj = Paginator(queryset, 10).get_page(request.GET.get('page'))
    return render(request, 'teachers/teacher_list.html', {
        'records': page_obj.object_list,
        'page_obj': page_obj,
        'is_paginated': page_obj.paginator.num_pages > 1,
        'filter_options': Course.objects.order_by('name'),
        'filter_value': course_code,
        'search_query': search_query,
    })


def teacher_detail(request, pk):
    record = get_object_or_404(Teacher, pk=pk)
    return render(request, 'teachers/teacher_detail.html', {'record': record})


def teacher_create(request):
    return _teacher_form(request)


def teacher_edit(request, pk):
    return _teacher_form(request, pk)


def teacher_delete(request, pk):
    record = get_object_or_404(Teacher, pk=pk)
    if request.method == 'POST':
        record.delete()
        messages.success(request, 'Teacher deleted successfully.')
        return redirect('teacher_list')
    return render(request, 'teachers/teacher_confirm_delete.html', {'object': record})


def _teacher_form(request, pk=None):
    record = get_object_or_404(Teacher, pk=pk) if pk else None
    form = TeacherForm(request.POST or None, instance=record)
    if request.method == 'POST':
        if form.is_valid():
            saved_record = form.save()
            messages.success(request, 'Teacher saved successfully.')
            return redirect('teacher_detail', pk=saved_record.pk)
        messages.error(request, 'Please correct the errors below.')
    return render(request, 'teachers/teacher_form.html', {
        'form': form,
        'object': record,
        'id_preview': record.pk if record else preview_identifier('TC'),
    })
