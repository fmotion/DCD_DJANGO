from django.contrib import admin

from .models import Teacher


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'course', 'department')
    search_fields = ('id', 'first_name', 'middle_name', 'last_name', 'email')
    readonly_fields = ('id',)
    list_filter = ('course', 'department')
