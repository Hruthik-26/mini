from django import forms
from .models import Employee
import re

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            'full_name', 'email', 'phone', 'department', 'designation', 
            'salary', 'gender', 'date_of_joining', 'address', 'profile_photo', 'status'
        ]
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Enter full name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Enter email address'}),
            'phone': forms.TextInput(attrs={'placeholder': 'Enter phone number (e.g. +1234567890)'}),
            'department': forms.TextInput(attrs={'placeholder': 'Enter department (e.g. IT, HR)'}),
            'designation': forms.TextInput(attrs={'placeholder': 'Enter designation (e.g. Software Engineer)'}),
            'salary': forms.NumberInput(attrs={'placeholder': 'Enter annual/monthly salary', 'step': '0.01'}),
            'gender': forms.Select(),
            'date_of_joining': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'placeholder': 'Enter complete residential address', 'rows': 3}),
            'profile_photo': forms.FileInput(attrs={'accept': 'image/*'}),
            'status': forms.Select(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Apply Bootstrap 5 classes to all form controls
        for field_name, field in self.fields.items():
            if isinstance(field.widget, (forms.Select, forms.NullBooleanSelect)):
                field.widget.attrs['class'] = 'form-select'
            elif isinstance(field.widget, (forms.CheckboxInput)):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, (forms.FileInput)):
                field.widget.attrs['class'] = 'form-control form-control-file'
            else:
                field.widget.attrs['class'] = 'form-control'

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Basic digits-only/plus sign verification
        if phone:
            # Strip spaces, dashes, parentheses
            cleaned_phone = re.sub(r'[\s\-()]', '', phone)
            if not re.match(r'^\+?\d{9,15}$', cleaned_phone):
                raise forms.ValidationError("Invalid phone number format. Use 9-15 digits (optional '+' prefix).")
            return cleaned_phone
        return phone
