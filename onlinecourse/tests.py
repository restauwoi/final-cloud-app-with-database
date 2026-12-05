from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import Choice, Course, Enrollment, Lesson, Question, Submission


class AssessmentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.learner = users.create_user(username="learner", password="test-only-password")
        cls.other = users.create_user(username="other", password="test-only-password")
        cls.course = Course.objects.create(name="Django Fundamentals", description="Course")
        lesson = Lesson.objects.create(course=cls.course, title="Forms", content="Use CSRF.")
        Lesson.objects.create(course=cls.course, title="Models", order=1, content="Model data.")
        cls.enrollment = Enrollment.objects.create(course=cls.course, user=cls.learner)
        cls.question = Question.objects.create(lesson=lesson, question_text="Pick both.", grade=10)
        cls.correct = [
            Choice.objects.create(question=cls.question, choice_text=text, is_correct=True)
            for text in ("POST", "CSRF")
        ]
        cls.wrong = Choice.objects.create(question=cls.question, choice_text="GET")
        other_course = Course.objects.create(name="Other course")
        other_lesson = Lesson.objects.create(course=other_course, title="Other", content="Other")
        other_question = Question.objects.create(lesson=other_lesson, question_text="Other?")
        cls.foreign_choice = Choice.objects.create(question=other_question, choice_text="Foreign")

    def setUp(self):
        self.submit_url = reverse("onlinecourse:submit", args=[self.course.pk])
        self.client.force_login(self.learner)

    def test_detail_displays_all_lessons_and_exam(self):
        response = self.client.get(reverse("onlinecourse:course_details", args=[self.course.pk]))
        self.assertContains(response, "Django Fundamentals")
        self.assertContains(response, "Use CSRF.")
        self.assertContains(response, "Model data.")
        self.assertContains(response, "Pick both.")

    def test_complete_answer_set_passes_and_is_persisted(self):
        choices = [choice.pk for choice in self.correct]
        response = self.client.post(self.submit_url, {"choices": choices}, follow=True)
        self.assertContains(response, "Congratulations")
        self.assertContains(response, "10/10 (100%)")
        self.assertContains(response, "Your answer")
        attempt = Submission.objects.get()
        self.assertEqual(attempt.enrollment, self.enrollment)
        self.assertSetEqual(set(attempt.choices.values_list("pk", flat=True)), set(choices))

    def test_partial_or_extra_choice_does_not_earn_full_points(self):
        correct = [choice.pk for choice in self.correct]
        for choices in ([correct[0]], [*correct, self.wrong.pk], []):
            with self.subTest(choices=choices):
                response = self.client.post(self.submit_url, {"choices": choices}, follow=True)
                self.assertContains(response, "0/10 (0%)")
                self.assertContains(response, "Retake exam")

    def test_invalid_or_other_course_choices_are_rejected(self):
        for value in ("bad", self.foreign_choice.pk):
            response = self.client.post(self.submit_url, {"choices": [value]})
            self.assertEqual(response.status_code, 400)
        self.assertFalse(Submission.objects.exists())

    def test_submit_requires_enrollment_and_post(self):
        self.assertEqual(self.client.get(self.submit_url).status_code, 405)
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(self.submit_url).status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.post(self.submit_url).status_code, 302)

    def test_submit_requires_csrf(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.learner)
        self.assertEqual(csrf_client.post(self.submit_url).status_code, 403)

    def test_result_is_private_and_bound_to_course(self):
        attempt = Submission.objects.create(enrollment=self.enrollment)
        result_url = reverse("onlinecourse:show_exam_result", args=[self.course.pk, attempt.pk])
        wrong_course_url = reverse("onlinecourse:show_exam_result", args=[
            self.foreign_choice.question.lesson.course_id, attempt.pk,
        ])
        self.assertEqual(self.client.get(wrong_course_url).status_code, 404)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(result_url).status_code, 404)
