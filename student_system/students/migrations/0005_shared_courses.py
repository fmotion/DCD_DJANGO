from django.db import migrations, models
import django.db.models.deletion


def link_students_to_courses(apps, schema_editor):
    Course = apps.get_model('students', 'Course')
    Student = apps.get_model('students', 'Student')
    database = schema_editor.connection.alias

    for student in Student.objects.using(database).all().iterator():
        name = (student.course_name or '').strip() or 'Unassigned'
        course, _ = Course.objects.using(database).get_or_create(name=name[:100])
        student.course = course
        student.save(using=database, update_fields=['course'])


def restore_student_course_names(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    database = schema_editor.connection.alias

    for student in Student.objects.using(database).select_related('course').all().iterator():
        student.course_name = student.course.name if student.course_id else ''
        student.save(using=database, update_fields=['course_name'])


class Migration(migrations.Migration):
    dependencies = [('students', '0004_person_field_validation')]

    operations = [
        migrations.CreateModel(
            name='Course',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
            ],
            options={'ordering': ['name']},
        ),
        migrations.RenameField(model_name='student', old_name='course', new_name='course_name'),
        migrations.AlterField(
            model_name='student', name='course_name',
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AddField(
            model_name='student', name='course',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='students', to='students.course'),
        ),
        migrations.AddField(
            model_name='teacher', name='course',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT, related_name='teachers', to='students.course'),
        ),
        migrations.RunPython(link_students_to_courses, restore_student_course_names),
        migrations.AlterField(
            model_name='student', name='course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='students', to='students.course'),
        ),
        migrations.RemoveField(model_name='student', name='course_name'),
    ]
