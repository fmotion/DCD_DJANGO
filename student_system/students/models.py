from django.core.validators import MinLengthValidator
from django.db import models, transaction, IntegrityError
from django.utils import timezone
from .validators import validate_gmail_address


class IdentifierSequence(models.Model):
    entity = models.CharField(max_length=2)
    year = models.CharField(max_length=2)
    value = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['entity', 'year'], name='unique_identifier_sequence')]


def next_identifier(entity):
    """Allocate a persistent, transactionally locked identifier for SC or TC."""
    year = timezone.localdate().strftime('%y')
    with transaction.atomic():
        try:
            sequence = IdentifierSequence.objects.select_for_update().get(entity=entity, year=year)
        except IdentifierSequence.DoesNotExist:
            try:
                with transaction.atomic():
                    sequence = IdentifierSequence.objects.create(entity=entity, year=year, value=0)
            except IntegrityError:
                sequence = IdentifierSequence.objects.select_for_update().get(entity=entity, year=year)
        sequence.value += 1
        sequence.save(update_fields=['value'])
        return f'{year}-{entity}-{sequence.value:04d}'


def preview_identifier(entity):
    """Show the next likely ID without reserving or consuming its sequence."""
    year = timezone.localdate().strftime('%y')
    sequence = IdentifierSequence.objects.filter(entity=entity, year=year).first()
    next_value = sequence.value + 1 if sequence else 1
    return f'{year}-{entity}-{next_value:04d}'


class PersonFields(models.Model):
    id = models.CharField(primary_key=True, max_length=32, editable=False)
    first_name = models.CharField(max_length=50, validators=[MinLengthValidator(2)])
    middle_name = models.CharField(max_length=50, blank=True, null=True)
    last_name = models.CharField(max_length=50, validators=[MinLengthValidator(3)])
    email = models.EmailField(max_length=254, unique=True, blank=True, null=True, validators=[validate_gmail_address])

    class Meta:
        abstract = True

    @property
    def full_name(self):
        first = (self.first_name or '').strip()
        middle = (self.middle_name or '').strip()
        last = (self.last_name or '').strip()
        initial = f'{middle[0]}.' if middle else ''
        return ' '.join(part for part in (first, initial, last) if part)


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ['name']

    def clean(self):
        super().clean()
        if self.code:
            self.code = self.code.strip().upper()

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.code} - {self.name}' if self.name else self.code


class Student(PersonFields):
    course = models.ForeignKey(
        Course,
        to_field='code',
        db_column='course',
        on_delete=models.PROTECT,
        related_name='students',
    )

    def save(self, *args, **kwargs):
        if not self.pk:
            self.id = next_identifier('SC')
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name


class Teacher(PersonFields):
    department = models.CharField(max_length=100)
    course = models.ForeignKey(
        Course,
        to_field='code',
        db_column='course',
        on_delete=models.PROTECT,
        related_name='teachers',
        null=True,
    )

    def save(self, *args, **kwargs):
        if not self.pk:
            self.id = next_identifier('TC')
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name
