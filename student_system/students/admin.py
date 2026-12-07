from django.contrib import admin

from .models import Course, Student, Teacher


class PersonAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email')
    search_fields = ('id', 'first_name', 'middle_name', 'last_name', 'email')
    readonly_fields = ('id',)


@admin.register(Student)
class StudentAdmin(PersonAdmin):
    list_display = PersonAdmin.list_display + ('course',)
    list_filter = ('course',)


@admin.register(Teacher)
class TeacherAdmin(PersonAdmin):
    list_display = PersonAdmin.list_display + ('course', 'department')
    list_filter = ('course', 'department')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    search_fields = ('code', 'name')
