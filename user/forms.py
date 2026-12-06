# myapp/forms.py
from django import forms
import os


class UploadFileForm(forms.Form):
    file = forms.FileField()

    def clean_file(self):
        file = self.cleaned_data['file']
        if file.name.endswith('.csv'):
            return file
        raise forms.ValidationError("文件必须是.csv格式。")