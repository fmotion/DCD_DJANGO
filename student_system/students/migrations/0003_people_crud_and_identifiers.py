from django.db import migrations, models
import django.utils.timezone


def migrate_students(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    Sequence = apps.get_model('students', 'IdentifierSequence')
    year = django.utils.timezone.now().strftime('%y')
    # Preserve the legacy display name across first_name and last_name where possible.
    sequence = 0
    seen_emails = set()
    for student in Student.objects.all().order_by('id').iterator():
        sequence += 1
        old_name = (student.name or '').strip()
        parts = old_name.split(None, 1)
        student.first_name = (parts[0] if parts else 'Unknown')[:50]
        student.last_name = (parts[1] if len(parts) > 1 else '')[:50]
        student.middle_name = None
        email = (student.email or '').strip().lower()
        if email and email in seen_emails:
            student.email = None
        elif email:
            student.email = email
            seen_emails.add(email)
        student.id = f'{year}-SC-{sequence:04d}'
        student.save(update_fields=['id', 'first_name', 'middle_name', 'last_name', 'email'])
    if sequence:
        Sequence.objects.create(entity='SC', year=year, value=sequence)


def reverse_students(apps, schema_editor):
    Student = apps.get_model('students', 'Student')
    for student in Student.objects.all().iterator():
        student.name = ' '.join(part for part in (student.first_name, student.middle_name, student.last_name) if part)
        student.id = int(student.id.rsplit('-', 1)[-1])
        student.save(update_fields=['id', 'name'])


class Migration(migrations.Migration):
    dependencies = [('students', '0002_student_email')]

    operations = [
        migrations.CreateModel(
            name='IdentifierSequence',
            fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                    ('entity', models.CharField(max_length=2)), ('year', models.CharField(max_length=2)),
                    ('value', models.PositiveIntegerField(default=0))],
        ),
        migrations.AddConstraint(model_name='identifiersequence', constraint=models.UniqueConstraint(fields=('entity', 'year'), name='unique_identifier_sequence')),
        migrations.AddField(model_name='student', name='first_name', field=models.CharField(max_length=50, null=True)),
        migrations.AddField(model_name='student', name='middle_name', field=models.CharField(blank=True, max_length=50, null=True)),
        migrations.AddField(model_name='student', name='last_name', field=models.CharField(max_length=50, null=True)),
        migrations.AlterField(model_name='student', name='id', field=models.CharField(max_length=32, primary_key=True, serialize=False, editable=False)),
        migrations.RunPython(migrate_students, reverse_students),
        migrations.RemoveField(model_name='student', name='name'),
        migrations.AlterField(model_name='student', name='first_name', field=models.CharField(max_length=50)),
        migrations.AlterField(model_name='student', name='last_name', field=models.CharField(max_length=50)),
        migrations.AlterField(model_name='student', name='email', field=models.EmailField(blank=True, max_length=254, null=True, unique=True)),
        migrations.CreateModel(
            name='Teacher',
            fields=[('id', models.CharField(editable=False, max_length=32, primary_key=True, serialize=False)),
                    ('first_name', models.CharField(max_length=50)),
                    ('middle_name', models.CharField(blank=True, max_length=50, null=True)),
                    ('last_name', models.CharField(max_length=50)),
                    ('email', models.EmailField(blank=True, max_length=254, null=True, unique=True)),
                    ('department', models.CharField(max_length=100))],
        ),
    ]
