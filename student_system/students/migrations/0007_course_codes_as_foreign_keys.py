import re

import django.db.models.deletion
from django.db import migrations, models


IGNORED_WORDS = {'A', 'AN', 'AND', 'FOR', 'IN', 'OF', 'THE', 'TO'}


def make_code(name, used):
    words = re.findall(r'[A-Za-z0-9]+', name or '')
    if len(words) == 1:
        base = words[0].upper()
    else:
        base = ''.join(word[0] for word in words if word.upper() not in IGNORED_WORDS).upper()
    base = (base or 'COURSE')[:20]
    candidate = base
    suffix_number = 2
    while candidate in used:
        suffix = f'-{suffix_number}'
        candidate = f'{base[:20 - len(suffix)]}{suffix}'
        suffix_number += 1
    used.add(candidate)
    return candidate


def assign_course_codes(apps, schema_editor):
    Course = apps.get_model('students', 'Course')
    database = schema_editor.connection.alias
    used = set()
    for course in Course.objects.using(database).order_by('pk').iterator():
        code = make_code(course.name, used)
        Course.objects.using(database).filter(pk=course.pk).update(code=code)


def clear_course_codes(apps, schema_editor):
    Course = apps.get_model('students', 'Course')
    Course.objects.using(schema_editor.connection.alias).update(code=None)


def copy_course_code_relations(apps, schema_editor):
    Course = apps.get_model('students', 'Course')
    Student = apps.get_model('students', 'Student')
    Teacher = apps.get_model('students', 'Teacher')
    database = schema_editor.connection.alias

    for student in Student.objects.using(database).all().iterator():
        course = Course.objects.using(database).get(pk=student.course_id)
        student.course_code_ref_id = course.code
        student.save(using=database, update_fields=['course_code_ref'])

    for teacher in Teacher.objects.using(database).exclude(course_id__isnull=True).iterator():
        course = Course.objects.using(database).get(pk=teacher.course_id)
        teacher.course_code_ref_id = course.code
        teacher.save(using=database, update_fields=['course_code_ref'])


def restore_course_id_relations(apps, schema_editor):
    Course = apps.get_model('students', 'Course')
    Student = apps.get_model('students', 'Student')
    Teacher = apps.get_model('students', 'Teacher')
    database = schema_editor.connection.alias

    for student in Student.objects.using(database).all().iterator():
        course = Course.objects.using(database).get(code=student.course_code_ref_id)
        student.course_id = course.pk
        student.save(using=database, update_fields=['course'])

    for teacher in Teacher.objects.using(database).exclude(course_code_ref_id__isnull=True).iterator():
        course = Course.objects.using(database).get(code=teacher.course_code_ref_id)
        teacher.course_id = course.pk
        teacher.save(using=database, update_fields=['course'])


class Migration(migrations.Migration):
    dependencies = [('students', '0006_alter_student_email_alter_teacher_email')]

    operations = [
        migrations.AddField(
            model_name='course', name='code',
            field=models.CharField(blank=True, max_length=20, null=True),
        ),
        migrations.RunPython(assign_course_codes, clear_course_codes),
        migrations.AlterField(
            model_name='course', name='code',
            field=models.CharField(max_length=20, unique=True),
        ),
        migrations.AddField(
            model_name='student', name='course_code_ref',
            field=models.ForeignKey(
                db_column='course', null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='+', to='students.course', to_field='code',
            ),
        ),
        migrations.AddField(
            model_name='teacher', name='course_code_ref',
            field=models.ForeignKey(
                db_column='course', null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='+', to='students.course', to_field='code',
            ),
        ),
        migrations.RunPython(copy_course_code_relations, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='student', name='course',
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='students', to='students.course',
            ),
        ),
        migrations.RunPython(migrations.RunPython.noop, restore_course_id_relations),
        migrations.RemoveField(model_name='student', name='course'),
        migrations.RenameField(model_name='student', old_name='course_code_ref', new_name='course'),
        migrations.AlterField(
            model_name='student', name='course',
            field=models.ForeignKey(
                db_column='course', on_delete=django.db.models.deletion.PROTECT,
                related_name='students', to='students.course', to_field='code',
            ),
        ),
        migrations.RemoveField(model_name='teacher', name='course'),
        migrations.RenameField(model_name='teacher', old_name='course_code_ref', new_name='course'),
        migrations.AlterField(
            model_name='teacher', name='course',
            field=models.ForeignKey(
                db_column='course', null=True, on_delete=django.db.models.deletion.PROTECT,
                related_name='teachers', to='students.course', to_field='code',
            ),
        ),
    ]
