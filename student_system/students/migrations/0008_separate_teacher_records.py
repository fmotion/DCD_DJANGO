# Generated separately for teacher records.

import re

from django.db import migrations
from django.utils import timezone


def normalize_teacher_codes(apps, schema_editor):
    Teacher = apps.get_model('students', 'Teacher')
    IdentifierSequence = apps.get_model('students', 'IdentifierSequence')
    database = schema_editor.connection.alias
    year = timezone.localdate().strftime('%y')

    sequence, _ = IdentifierSequence.objects.using(database).get_or_create(
        entity='TC',
        year=year,
        defaults={'value': 0},
    )
    next_value = sequence.value

    for teacher in Teacher.objects.using(database).order_by('pk').iterator():
        if re.match(r'^\d{2}-TC-\d{4}$', teacher.pk or ''):
            match = re.match(r'^(\d{2})-TC-(\d{4})$', teacher.pk)
            if match:
                next_value = max(next_value, int(match.group(2)))
            continue

        next_value += 1
        old_pk = teacher.pk
        teacher.pk = f'{year}-TC-{next_value:04d}'
        teacher.save(using=database, force_insert=True)
        Teacher.objects.using(database).filter(pk=old_pk).delete()

    sequence.value = next_value
    sequence.save(using=database, update_fields=['value'])


def reverse_teacher_codes(apps, schema_editor):
    # The original IDs cannot be safely reconstructed; keep the normalized IDs.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('students', '0007_course_codes_as_foreign_keys'),
    ]

    operations = [
        migrations.RunPython(normalize_teacher_codes, reverse_teacher_codes),
    ]
