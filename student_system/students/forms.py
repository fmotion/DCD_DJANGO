from django import forms
from .models import Course, Student, Teacher
from .validators import validate_gmail_address


class PersonForm(forms.ModelForm):
    first_name = forms.CharField(min_length=2, max_length=50)
    middle_name = forms.CharField(required=False, min_length=1, max_length=50)
    last_name = forms.CharField(min_length=3, max_length=50)
    email = forms.EmailField(max_length=254)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'course' in self.fields:
            self.fields['course'].queryset = Course.objects.order_by('name')
            self.fields['course'].required = True

    def clean_middle_name(self):
        return self.cleaned_data.get('middle_name') or None

    def clean_email(self):
        email = self.cleaned_data['email']
        validate_gmail_address(email)
        return email


class StudentForm(PersonForm):
    class Meta:
        model = Student
        fields = ('first_name', 'middle_name', 'last_name', 'course', 'email')


class TeacherForm(PersonForm):
    class Meta:
        model = Teacher
        fields = ('first_name', 'middle_name', 'last_name', 'department', 'course', 'email')


class CourseForm(forms.ModelForm):
    code = forms.CharField(max_length=20, min_length=2)
    name = forms.CharField(max_length=100, min_length=2)

    class Meta:
        model = Course
        fields = ('code', 'name')

    def clean_code(self):
        return self.cleaned_data['code'].strip().upper()
