from django.test import TestCase
from django.urls import reverse
from .forms import StudentForm, TeacherForm
from .models import Course, Student, Teacher, IdentifierSequence

# s
class StudentTeacherCrudTests(TestCase):
    def setUp(self):
        self.course = Course.objects.create(code='BSIT', name='Computing')

    def student_data(self, email='student@gmail.com', **extra):
        return {'first_name': 'Alex', 'middle_name': 'Jordan', 'last_name': 'Rivera', 'course': self.course.code, 'email': email, **extra}

    def teacher_data(self, email='teacher@gmail.com', **extra):
        return {'first_name': 'Jamie', 'middle_name': '', 'last_name': 'Santos', 'department': 'Science', 'course': self.course.code, 'email': email, **extra}

    def test_student_crud_filter_pagination_and_identifier(self):
        create_page = self.client.get(reverse('student_create'))
        self.assertTemplateUsed(create_page, 'students/student_form.html')
        self.assertRegex(create_page.context['id_preview'], r'^\d{2}-SC-0001$')
        self.assertContains(create_page, create_page.context['id_preview'])
        response = self.client.post(reverse('student_create'), self.student_data())
        student = Student.objects.get()
        self.assertEqual(student.pk, create_page.context['id_preview'])
        self.assertEqual(response.status_code, 302)
        self.assertRegex(student.pk, r'^\d{2}-SC-0001$')
        self.assertEqual(student.course_id, 'BSIT')
        self.assertEqual(str(student.course), 'BSIT - Computing')
        self.assertEqual(student.full_name, 'Alex J. Rivera')
        self.assertContains(self.client.get(reverse('student_detail', args=[student.pk])), 'BSIT - Computing')
        edit_page = self.client.get(reverse('student_edit', args=[student.pk]))
        self.assertEqual(edit_page.context['form']['course'].value(), 'BSIT')
        self.assertContains(edit_page, 'BSIT - Computing')
        response = self.client.post(reverse('student_edit', args=[student.pk]), self.student_data(email='new@gmail.com', first_name='Taylor'))
        student.refresh_from_db()
        self.assertEqual(student.first_name, 'Taylor')
        self.assertEqual(response.status_code, 302)
        response = self.client.post(reverse('student_edit', args=[student.pk]), self.student_data(email='new@gmail.com', first_name='Taylor'))
        self.assertEqual(response.status_code, 302)  # The current email remains valid on update.
        self.assertEqual(self.client.post(reverse('student_create'), self.student_data(email='new@gmail.com')).status_code, 200)
        for index in range(11):
            Student.objects.create(first_name=f'Name{index}', last_name='Person', course=self.course, email=f'{index}@gmail.com')
        response = self.client.get(reverse('student_list'), {'course': self.course.code, 'q': 'Name', 'page': 1})
        self.assertEqual(response.status_code, 200)
        self.assertLessEqual(len(response.context['records']), 10)
        self.assertTrue(response.context['is_paginated'])
        self.assertContains(response, f'course={self.course.code}')
        self.assertContains(response, 'BSIT - Computing')
        student = Student.objects.get(email='new@gmail.com')
        self.assertContains(self.client.get(reverse('student_delete', args=[student.pk])), 'BSIT - Computing')
        deleted_id = student.pk
        self.assertEqual(self.client.post(reverse('student_delete', args=[deleted_id])).status_code, 302)
        self.assertFalse(Student.objects.filter(pk=student.pk).exists())
        next_student = Student.objects.create(first_name='Morgan', last_name='Rivera', course=self.course, email='after-delete@gmail.com')
        self.assertNotEqual(next_student.pk, deleted_id)
        self.assertGreater(int(next_student.pk[-4:]), int(deleted_id[-4:]))
        self.assertGreater(IdentifierSequence.objects.get(entity='SC').value, 1)

    def test_teacher_crud_and_course_filter(self):
        create_page = self.client.get(reverse('teacher_create'))
        self.assertRegex(create_page.context['id_preview'], r'^\d{2}-TC-0001$')
        self.assertContains(create_page, create_page.context['id_preview'])
        response = self.client.post(reverse('teacher_create'), self.teacher_data())
        teacher = Teacher.objects.get()
        self.assertEqual(teacher.pk, create_page.context['id_preview'])
        self.assertEqual(response.status_code, 302)
        self.assertEqual(teacher.course_id, 'BSIT')
        self.assertRegex(teacher.pk, r'^\d{2}-TC-0001$')
        self.assertEqual(teacher.full_name, 'Jamie Santos')
        self.assertEqual(self.client.get(reverse('teacher_detail', args=[teacher.pk])).status_code, 200)
        response = self.client.get(reverse('teacher_list'), {'course': self.course.code})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['records']), 1)
        self.client.post(reverse('teacher_edit', args=[teacher.pk]), self.teacher_data(email='updated@gmail.com'))
        teacher.refresh_from_db()
        self.assertEqual(teacher.email, 'updated@gmail.com')
        self.client.post(reverse('teacher_delete', args=[teacher.pk]))
        self.assertFalse(Teacher.objects.filter(pk=teacher.pk).exists())

    def test_validation_and_emails_are_unique_per_module(self):
        Student.objects.create(first_name='Alex', last_name='Rivera', course=self.course, email='shared@gmail.com')
        self.assertEqual(self.client.post(reverse('student_create'), self.student_data(email='shared@gmail.com')).status_code, 200)
        # Student and teacher email uniqueness is enforced separately.
        self.assertEqual(self.client.post(reverse('teacher_create'), self.teacher_data(email='shared@gmail.com')).status_code, 302)
        bad = self.student_data(email='not-an-email', first_name='A', last_name='Li')
        response = self.client.post(reverse('student_create'), bad)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Student.objects.count(), 1)

    def test_name_lengths_are_validated_for_both_forms(self):
        student_form = StudentForm(data=self.student_data(first_name='A', last_name='Li'))
        teacher_form = TeacherForm(data=self.teacher_data(first_name='A', last_name='Li'))
        self.assertFalse(student_form.is_valid())
        self.assertIn('first_name', student_form.errors)
        self.assertIn('last_name', student_form.errors)
        self.assertFalse(teacher_form.is_valid())
        self.assertIn('first_name', teacher_form.errors)
        self.assertIn('last_name', teacher_form.errors)

    def test_courses_are_selectable_unique_and_protected_from_deletion(self):
        response = self.client.post(reverse('course_create'), {'code': 'design', 'name': 'Design'})
        self.assertEqual(response.status_code, 302)
        design = Course.objects.get(code='DESIGN', name='Design')
        self.assertEqual(self.client.get(reverse('student_create')).context['form'].fields['course'].queryset.count(), 2)
        self.assertEqual(self.client.get(reverse('teacher_create')).context['form'].fields['course'].queryset.count(), 2)
        self.assertContains(self.client.get(reverse('student_create')), 'BSIT - Computing')
        self.assertEqual(self.client.post(reverse('course_edit', args=[design.pk]), {'code': 'gd', 'name': 'Graphic Design'}).status_code, 302)
        design.refresh_from_db()
        self.assertEqual(design.name, 'Graphic Design')
        self.assertEqual(design.code, 'GD')
        self.assertEqual(self.client.post(reverse('course_create'), {'code': 'gd', 'name': 'Duplicate'}).status_code, 200)
        Student.objects.create(first_name='Alex', last_name='Rivera', course=design, email='assigned@gmail.com')
        response = self.client.post(reverse('course_delete', args=[design.pk]), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Course.objects.filter(pk=design.pk).exists())
        self.assertContains(response, 'cannot be deleted')
        science = Course.objects.create(code='SCI', name='Science')
        Teacher.objects.create(first_name='Jamie', last_name='Santos', department='Science', course=science, email='teacher-course@gmail.com')
        self.assertEqual(self.client.post(reverse('course_delete', args=[science.pk])).status_code, 302)
        self.assertTrue(Course.objects.filter(pk=science.pk).exists())
        unused = Course.objects.create(code='UNUSED', name='Unused')
        self.assertEqual(self.client.post(reverse('course_delete', args=[unused.pk])).status_code, 302)
        self.assertFalse(Course.objects.filter(pk=unused.pk).exists())

    def test_student_and_teacher_emails_must_be_gmail(self):
        student_form = StudentForm(data=self.student_data(email='student@example.com'))
        teacher_form = TeacherForm(data=self.teacher_data(email='teacher@googlemail.com'))
        self.assertFalse(student_form.is_valid())
        self.assertIn('email', student_form.errors)
        self.assertFalse(teacher_form.is_valid())
        self.assertIn('email', teacher_form.errors)
        student_form = StudentForm(data=self.student_data(first_name='A' * 51, middle_name='M' * 51))
        teacher_form = TeacherForm(data=self.teacher_data(last_name='S' * 51))
        self.assertFalse(student_form.is_valid())
        self.assertIn('first_name', student_form.errors)
        self.assertIn('middle_name', student_form.errors)
        self.assertFalse(teacher_form.is_valid())
        self.assertIn('last_name', teacher_form.errors)
