from django import forms


class ResumeUploadForm(forms.Form):
    jd_text = forms.CharField(widget=forms.Textarea, label="Job Description")
    resume_file = forms.FileField(label="Upload Resume")

    def clean_resume_file(self):
        resume_file = self.cleaned_data.get('resume_file')
        if not resume_file:
            return resume_file

        allowed_extensions = {'.pdf', '.docx', '.txt'}
        file_name = resume_file.name.lower()
        file_extension = ''.join(__import__('os').path.splitext(file_name)[1:])

        if file_extension not in allowed_extensions:
            raise forms.ValidationError('Only PDF, DOCX, and TXT files are allowed.')

        max_size = 5 * 1024 * 1024
        if resume_file.size > max_size:
            raise forms.ValidationError('The uploaded file must be 5 MB or less.')

        return resume_file
