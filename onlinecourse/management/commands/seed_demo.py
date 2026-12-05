from django.core.management.base import BaseCommand
from django.db import transaction

from onlinecourse.models import Choice, Course, Lesson, Question


LESSONS = (
    ("Models and migrations", "A model describes stored data and its relationships.",
     "Which command generates migration files?",
     (("makemigrations", True), ("migrate", False), ("runserver", False)), 40),
    ("Templates and forms", "Django templates render HTML. POST requests can update data.",
     "Which practices protect a form that saves answers?",
     (("Use a POST request", True), ("Include a CSRF token", True),
      ("Save answers through a GET link", False)), 30),
    ("Scoring an exam", "Compare each question's selected answers with its answer key.",
     "When is a multiple-answer question awarded full points?",
     (("When all and only the correct choices are selected", True),
      ("When at least one correct choice is selected", False)), 30),
)


class Command(BaseCommand):
    help = "Create a sample course and exam for local evaluation."

    @transaction.atomic
    def handle(self, *args, **options):
        course, _ = Course.objects.get_or_create(
            name="Django Fundamentals",
            defaults={
                "description": "Learn models, forms, and assessments in a Django web application.",
                "image": "course_images/django.png",
            },
        )
        for order, (title, content, prompt, answers, points) in enumerate(LESSONS):
            lesson, _ = Lesson.objects.get_or_create(
                course=course, title=title, defaults={"content": content, "order": order},
            )
            question, _ = Question.objects.get_or_create(
                lesson=lesson, question_text=prompt, defaults={"grade": points},
            )
            for choice_text, is_correct in answers:
                Choice.objects.get_or_create(
                    question=question, choice_text=choice_text, defaults={"is_correct": is_correct},
                )
        self.stdout.write(self.style.SUCCESS(f"Demo course ready at /onlinecourse/{course.pk}/"))
