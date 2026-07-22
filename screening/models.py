from django.db import models


class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    contact_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"


class ScreeningResult(models.Model):
    candidate_name = models.CharField(max_length=200)
    resume_file_name = models.CharField(max_length=255)
    job_description = models.TextField()
    match_score = models.FloatField()
    is_suitable = models.BooleanField(default=False)
    matched_skills = models.TextField(blank=True, default='')
    missing_skills = models.TextField(blank=True, default='')
    detected_skills = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.candidate_name} - {self.match_score}%"
