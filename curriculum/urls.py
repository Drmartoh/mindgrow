from django.urls import path
from . import views

app_name = "curriculum"

urlpatterns = [
    path("", views.SubjectListView.as_view(), name="subject_list"),
    path("subject/<slug:slug>/", views.SubjectDetailView.as_view(), name="subject_detail"),
    path("curriculum/<int:id>/", views.CurriculumDetailView.as_view(), name="curriculum_detail"),
    path("continue/", views.ContinueLearningView.as_view(), name="continue_learning"),
    path("submit/", views.SubmitAnswerView.as_view(), name="submit_answer"),
    path("progress/", views.SkillProgressView.as_view(), name="skill_progress"),
    path("progress/attempts/", views.AttemptHistoryView.as_view(), name="attempt_history"),
    path("progress/redo/", views.RedoQuestionView.as_view(), name="redo_question"),
    path("progress/pdf/", views.ProgressReportPDFView.as_view(), name="progress_pdf"),
    path("progress/pdf/<int:student_id>/", views.ProgressReportPDFView.as_view(), name="progress_pdf_student"),
    path("progress/report-card/", views.ReportCardPDFView.as_view(), name="report_card_pdf"),
    path("progress/report-card/<int:student_id>/", views.ReportCardPDFView.as_view(), name="report_card_pdf_student"),
]
