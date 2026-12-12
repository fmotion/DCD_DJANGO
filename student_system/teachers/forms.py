from django import forms

from students.models import Course
from students.validators import validate_gmail_address
from .models import Teacher


class TeacherForm(forms.ModelForm):
    first_name = forms.CharField(min_length=2, max_length=50)
    middle_name = forms.CharField(required=False, min_length=1, max_length=50)
    last_name = forms.CharField(min_length=3, max_length=50)
    email = forms.EmailField(max_length=254)

    class Meta:
        model = Teacher
        fields = ('first_name', 'middle_name', 'last_name', 'department', 'course', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['course'].queryset = Course.objects.order_by('name')
        self.fields['course'].required = True

    def clean_middle_name(self):
        return self.cleaned_data.get('middle_name') or None

    def clean_email(self):
        email = self.cleaned_data['email']
        validate_gmail_address(email)
        return email
