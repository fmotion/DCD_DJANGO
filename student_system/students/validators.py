from django.core.exceptions import ValidationError


def validate_gmail_address(value):
    if value and value.rsplit('@', 1)[-1].lower() != 'gmail.com':
        raise ValidationError('Use a Gmail address ending in @gmail.com.', code='gmail_domain')
