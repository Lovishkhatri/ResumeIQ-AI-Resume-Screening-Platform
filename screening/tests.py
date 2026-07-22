from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .forms import ResumeUploadForm
from .models import ScreeningResult


class ScreeningResultTests(TestCase):
    def test_screening_result_model_can_be_created(self):
        result = ScreeningResult.objects.create(
            candidate_name='Alice Johnson',
            resume_file_name='alice.pdf',
            job_description='Python Django backend developer',
            match_score=84.5,
            is_suitable=True,
            matched_skills='Python, Django',
            missing_skills='AWS',
        )

        self.assertEqual(result.candidate_name, 'Alice Johnson')
        self.assertTrue(result.is_suitable)

    def test_history_and_dashboard_pages_load(self):
        history_response = self.client.get(reverse('history'))
        dashboard_response = self.client.get(reverse('dashboard'))

        self.assertEqual(history_response.status_code, 200)
        self.assertEqual(dashboard_response.status_code, 200)

    def test_upload_form_rejects_unsupported_extension(self):
        form = ResumeUploadForm(
            data={'jd_text': 'Python developer'},
            files={'resume_file': SimpleUploadedFile('resume.exe', b'not-a-resume', content_type='application/octet-stream')},
        )

        self.assertFalse(form.is_valid())
        self.assertIn('Only PDF, DOCX, and TXT files are allowed.', form.errors['resume_file'])

    def test_upload_form_rejects_large_files(self):
        large_content = b'a' * (6 * 1024 * 1024)
        form = ResumeUploadForm(
            data={'jd_text': 'Python developer'},
            files={'resume_file': SimpleUploadedFile('resume.pdf', large_content, content_type='application/pdf')},
        )

        self.assertFalse(form.is_valid())
        self.assertIn('must be 5 MB or less', form.errors['resume_file'][0])
