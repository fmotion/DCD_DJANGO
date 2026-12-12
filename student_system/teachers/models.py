from django.core.validators import MinLengthValidator
from django.db import models, transaction
from django.utils import timezone

from students.models import Course
from students.validators import validate_gmail_address


class Teacher(models.Model):
    id = models.CharField(primary_key=True, max_length=32, editable=False)
    first_name = models.CharField(max_length=50, validators=[MinLengthValidator(2)])
    middle_name = models.CharField(max_length=50, blank=True, null=True)
    last_name = models.CharField(max_length=50, validators=[MinLengthValidator(3)])
    email = models.EmailField(
        max_length=254,
        unique=True,
        blank=True,
        null=True,
        validators=[validate_gmail_address],
    )
    department = models.CharField(max_length=100)
    course = models.ForeignKey(
        Course,
        to_field='code',
        db_column='course',
        on_delete=models.PROTECT,
        related_name='teachers',
        null=True,
    )

    class Meta:
        db_table = 'students_teacher'

    @property
    def full_name(self):
        first = (self.first_name or '').strip()
        middle = (self.middle_name or '').strip()
        last = (self.last_name or '').strip()
        initial = f'{middle[0]}.' if middle else ''
        return ' '.join(part for part in (first, initial, last) if part)

    def save(self, *args, **kwargs):
        if not self.pk:
            year = timezone.localdate().strftime('%y')
            with transaction.atomic():
                from students.models import IdentifierSequence

                sequence, _ = IdentifierSequence.objects.select_for_update().get_or_create(
                    entity='TC',
                    year=year,
                    defaults={'value': 0},
                )
                sequence.value += 1
                sequence.save(update_fields=['value'])
                self.id = f'{year}-TC-{sequence.value:04d}'
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name
