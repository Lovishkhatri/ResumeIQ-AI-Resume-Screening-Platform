import re
from collections import Counter

from django.core.paginator import Paginator
from django.db.models import Avg, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from docx import Document
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .forms import ResumeUploadForm
from .models import Contact, ScreeningResult
import fitz  # PyMuPDF

SKILL_DICTIONARY = [
    'python', 'sql', 'excel', 'power bi', 'tableau', 'pandas', 'numpy',
    'machine learning', 'deep learning', 'django', 'flask', 'html', 'css',
    'javascript', 'react', 'git', 'docker', 'aws', 'azure', 'communication',
    'leadership', 'problem solving'
]


def extract_text_from_pdf(file):
    doc = fitz.open(stream=file.read(), filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text


def extract_text_from_docx(file):
    document = Document(file)
    return '\n'.join(paragraph.text for paragraph in document.paragraphs if paragraph.text)


def extract_text_from_txt(file):
    return file.read().decode('utf-8', errors='ignore')


def extract_resume_text(file):
    file_name = file.name.lower()
    if file_name.endswith('.pdf'):
        return extract_text_from_pdf(file)
    if file_name.endswith('.docx'):
        return extract_text_from_docx(file)
    if file_name.endswith('.txt'):
        return extract_text_from_txt(file)
    return ''


def _normalize_skill_text(text):
    cleaned = re.sub(r'[^a-z0-9\s]+', ' ', text.lower())
    return re.sub(r'\s+', ' ', cleaned).strip()


def extract_skills(text):
    normalized_text = _normalize_skill_text(text)
    detected = []
    for skill in SKILL_DICTIONARY:
        if skill in normalized_text:
            detected.append(skill.title())
    return detected


def _build_skill_lists(job_text, resume_text):
    job_skills = set(extract_skills(job_text))
    resume_skills = set(extract_skills(resume_text))

    matched = sorted(job_skills & resume_skills)
    missing = sorted(job_skills - resume_skills)
    detected = sorted(resume_skills)

    return matched[:8], missing[:8], detected[:12]


def build_analysis_feedback(match_percent, matched_skills, missing_skills, detected_skills):
    strengths = []
    weaknesses = []
    improvements = []
    career_suggestions = []

    if match_percent >= 80:
        strengths.append('Strong alignment with the stated role requirements.')
        strengths.append('Resume demonstrates clear evidence of relevant experience.')
        weaknesses.append('Could add more depth in niche or leadership-focused areas if present.')
        interview_recommendation = 'Proceed to interview with a strong positive signal.'
        hiring_recommendation = 'Strong hire candidate.'
        confidence_level = 'High'
    elif match_percent >= 60:
        strengths.append('Good overlap with the role based on detected skills.')
        strengths.append('Candidate appears relevant and worth a closer review.')
        weaknesses.append('Some important skills are still missing from the profile.')
        improvements.append('Add evidence of the missing skills through projects or certifications.')
        interview_recommendation = 'Proceed to a screening interview.'
        hiring_recommendation = 'Moderate hire candidate.'
        confidence_level = 'Medium'
    else:
        strengths.append('Resume contains some relevant background and transferable experience.')
        weaknesses.append('The current profile shows limited alignment with the role.')
        weaknesses.append('Several expected skills are not reflected in the resume.')
        improvements.append('Focus on strengthening the most relevant technical or domain competencies.')
        interview_recommendation = 'Consider a follow-up screening only if the profile improves.'
        hiring_recommendation = 'Low priority hire candidate.'
        confidence_level = 'Low'

    if matched_skills:
        strengths.append('Matched skills include: ' + ', '.join(matched_skills[:4]))
    if missing_skills:
        weaknesses.append('Missing skills include: ' + ', '.join(missing_skills[:4]))
    if detected_skills:
        career_suggestions.append('Build on detected strengths in ' + ', '.join(detected_skills[:3]))
    if missing_skills:
        career_suggestions.append('Target growth areas such as ' + ', '.join(missing_skills[:3]))
    if not career_suggestions:
        career_suggestions.append('Continue building domain expertise and practical project experience.')

    summary = (
        'The candidate shows a ' + ('strong' if match_percent >= 80 else 'moderate' if match_percent >= 60 else 'limited') +
        ' match against the provided role based on both semantic similarity and skill overlap.'
    )

    return {
        'summary': summary,
        'strengths': strengths,
        'weaknesses': weaknesses,
        'improvements': improvements,
        'interview_recommendation': interview_recommendation,
        'hiring_recommendation': hiring_recommendation,
        'confidence_level': confidence_level,
        'career_suggestions': career_suggestions,
    }


def screen_resume(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            jd_text = form.cleaned_data['jd_text']
            resume_file = form.cleaned_data['resume_file']

            resume_text = extract_resume_text(resume_file)

            documents = [jd_text, resume_text]
            tfidf = TfidfVectorizer().fit_transform(documents)
            similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]
            match_percent = round(similarity * 100, 2)
            is_suitable = match_percent >= 60
            matched_skills, missing_skills, detected_skills = _build_skill_lists(jd_text, resume_text)
            analysis_feedback = build_analysis_feedback(match_percent, matched_skills, missing_skills, detected_skills)

            result = ScreeningResult.objects.create(
                candidate_name=resume_file.name.rsplit('.', 1)[0],
                resume_file_name=resume_file.name,
                job_description=jd_text,
                match_score=match_percent,
                is_suitable=is_suitable,
                matched_skills=', '.join(matched_skills),
                missing_skills=', '.join(missing_skills),
                detected_skills=', '.join(detected_skills),
            )

            return render(request, 'screening/index.html', {
                'form': form,
                'match': match_percent,
                'is_suitable': is_suitable,
                'matched_skills': matched_skills,
                'missing_skills': missing_skills,
                'detected_skills': detected_skills,
                'analysis_feedback': analysis_feedback,
                'result_id': result.id,
            })
    else:
        form = ResumeUploadForm()

    return render(request, 'screening/index.html', {'form': form})


def download_report(request, result_id):
    result = get_object_or_404(ScreeningResult, id=result_id)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="screening_report_{result.id}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter, rightMargin=0.75 * inch, leftMargin=0.75 * inch, topMargin=0.75 * inch, bottomMargin=0.75 * inch)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=16, textColor=colors.HexColor('#1f4ed8'), spaceAfter=12)
    section_style = ParagraphStyle('SectionStyle', parent=styles['Heading2'], fontSize=11, textColor=colors.HexColor('#111827'), spaceBefore=10, spaceAfter=6)
    body_style = ParagraphStyle('BodyStyle', parent=styles['BodyText'], fontSize=10, leading=13)

    story = []
    story.append(Paragraph('Resume Screening Report', title_style))
    story.append(Paragraph('Professional candidate analysis summary generated from the application workflow.', body_style))
    story.append(Spacer(1, 0.12 * inch))

    data = [
        ['Field', 'Value'],
        ['Candidate', result.candidate_name],
        ['Resume Name', result.resume_file_name],
        ['Date', result.created_at.strftime('%Y-%m-%d %H:%M')],
        ['Match Score', f'{result.match_score:.2f}%'],
        ['Matched Skills', result.matched_skills or 'None'],
        ['Missing Skills', result.missing_skills or 'None'],
        ['AI Summary', result.job_description[:120] + '...'],
        ['Recommendation', 'Suitable' if result.is_suitable else 'Needs review'],
        ['Technology Used', 'TF-IDF + Cosine Similarity + Rule-based Feedback'],
    ]
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4ed8')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#d1d5db')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
    ]))
    story.append(table)
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph('Analysis Summary', section_style))
    story.append(Paragraph('This report contains the screening score, detected skills, and a deterministic hiring assessment produced by the application.', body_style))

    doc.build(story)
    return response


def history_view(request):
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    page_number = request.GET.get('page', 1)

    results = ScreeningResult.objects.all()
    if query:
        results = results.filter(
            Q(candidate_name__icontains=query) |
            Q(resume_file_name__icontains=query) |
            Q(job_description__icontains=query)
        )
    if status_filter == 'suitable':
        results = results.filter(is_suitable=True)
    elif status_filter == 'rejected':
        results = results.filter(is_suitable=False)

    paginator = Paginator(results, 8)
    page_obj = paginator.get_page(page_number)

    return render(request, 'screening/history.html', {
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
    })


def dashboard_view(request):
    results = ScreeningResult.objects.all()
    total_screenings = results.count()
    suitable_candidates = results.filter(is_suitable=True).count()
    rejected_candidates = results.filter(is_suitable=False).count()
    average_match_score = round(results.aggregate(Avg('match_score'))['match_score__avg'] or 0, 2)
    recent_screenings = results.order_by('-created_at')[:5]

    daily_screenings = []
    for item in results.order_by('created_at').values('created_at'):
        date_key = item['created_at'].strftime('%Y-%m-%d')
        daily_screenings.append(date_key)

    from collections import Counter
    daily_counts = Counter(daily_screenings)
    daily_labels = list(daily_counts.keys())
    daily_values = list(daily_counts.values())

    skill_counter = Counter()
    for result in results:
        for skill in (result.detected_skills or '').split(','):
            skill_name = skill.strip()
            if skill_name:
                skill_counter[skill_name] += 1

    top_skills = skill_counter.most_common(5)

    return render(request, 'screening/dashboard.html', {
        'total_screenings': total_screenings,
        'suitable_candidates': suitable_candidates,
        'rejected_candidates': rejected_candidates,
        'average_match_score': average_match_score,
        'recent_screenings': recent_screenings,
        'daily_labels': daily_labels,
        'daily_values': daily_values,
        'suitability_labels': ['Suitable', 'Rejected'],
        'suitability_values': [suitable_candidates, rejected_candidates],
        'skill_labels': [skill[0] for skill in top_skills],
        'skill_values': [skill[1] for skill in top_skills],
    })


def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        # Save to the database
        Contact.objects.create(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        return render(request, 'screening/contact_success.html')

    return render(request, 'screening/contact.html')
