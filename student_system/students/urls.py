from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/add/', views.course_create, name='course_create'),
    path('courses/<int:pk>/edit/', views.course_edit, name='course_edit'),
    path('courses/<int:pk>/delete/', views.course_delete, name='course_delete'),
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.student_create, name='student_create'),
    path('students/<str:pk>/', views.student_detail, name='student_detail'),
    path('students/<str:pk>/edit/', views.student_edit, name='student_edit'),
    path('students/<str:pk>/delete/', views.student_delete, name='student_delete'),
    path('teachers/', views.teacher_list, name='teacher_list'),
    path('teachers/add/', views.teacher_create, name='teacher_create'),
    path('teachers/<str:pk>/', views.teacher_detail, name='teacher_detail'),
    path('teachers/<str:pk>/edit/', views.teacher_edit, name='teacher_edit'),
    path('teachers/<str:pk>/delete/', views.teacher_delete, name='teacher_delete'),
]
