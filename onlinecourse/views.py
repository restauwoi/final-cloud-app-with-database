import logging

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import transaction
from django.http import HttpResponseBadRequest, HttpResponseForbidden, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views import generic
from django.views.decorators.http import require_POST

from .models import Choice, Course, Enrollment, Question, Submission

logger = logging.getLogger(__name__)
PASS_PERCENT = 80


def registration_request(request):
    context = {}
    if request.method == 'GET':
        return render(request, 'onlinecourse/user_registration_bootstrap.html', context)
    elif request.method == 'POST':
        # Check if user exists
        username = request.POST['username']
        password = request.POST['psw']
        first_name = request.POST['firstname']
        last_name = request.POST['lastname']
        user_exist = False
        try:
            User.objects.get(username=username)
            user_exist = True
        except:
            logger.error("New user")
        if not user_exist:
            user = User.objects.create_user(username=username, first_name=first_name, last_name=last_name,
                                            password=password)
            login(request, user)
            return redirect("onlinecourse:index")
        else:
            context['message'] = "User already exists."
            return render(request, 'onlinecourse/user_registration_bootstrap.html', context)


def login_request(request):
    context = {}
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['psw']
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('onlinecourse:index')
        else:
            context['message'] = "Invalid username or password."
            return render(request, 'onlinecourse/user_login_bootstrap.html', context)
    else:
        return render(request, 'onlinecourse/user_login_bootstrap.html', context)


def logout_request(request):
    logout(request)
    return redirect('onlinecourse:index')


def check_if_enrolled(user, course):
    is_enrolled = False
    if user.id is not None:
        # Check if user enrolled
        num_results = Enrollment.objects.filter(user=user, course=course).count()
        if num_results > 0:
            is_enrolled = True
    return is_enrolled


# CourseListView
class CourseListView(generic.ListView):
    template_name = 'onlinecourse/course_list_bootstrap.html'
    context_object_name = 'course_list'

    def get_queryset(self):
        user = self.request.user
        courses = Course.objects.order_by('-total_enrollment')[:10]
        for course in courses:
            if user.is_authenticated:
                course.is_enrolled = check_if_enrolled(user, course)
        return courses


class CourseDetailView(generic.DetailView):
    model = Course
    template_name = 'onlinecourse/course_details_bootstrap.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["lessons"] = self.object.lesson_set.order_by("order", "pk")
        context["is_enrolled"] = check_if_enrolled(self.request.user, self.object)
        if context["is_enrolled"]:
            context["questions"] = (
                Question.objects.filter(lesson__course=self.object)
                .order_by("lesson__order", "lesson_id", "pk")
                .prefetch_related("choice_set")
            )
        return context


def enroll(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user

    is_enrolled = check_if_enrolled(user, course)
    if not is_enrolled and user.is_authenticated:
        # Create an enrollment
        Enrollment.objects.create(user=user, course=course, mode='honor')
        course.total_enrollment += 1
        course.save()

    return HttpResponseRedirect(reverse(viewname='onlinecourse:course_details', args=(course.id,)))


@login_required
@require_POST
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = Enrollment.objects.filter(course=course, user=request.user).first()
    if enrollment is None:
        return HttpResponseForbidden("Enroll in the course before taking its exam.")
    if not Question.objects.filter(lesson__course=course).exists():
        return HttpResponseBadRequest("This course has no exam questions yet.")

    try:
        selected_ids = {int(value) for value in request.POST.getlist("choices")}
    except ValueError:
        return HttpResponseBadRequest("An invalid answer was submitted.")

    choices = list(Choice.objects.filter(pk__in=selected_ids, question__lesson__course=course))
    if len(choices) != len(selected_ids):
        return HttpResponseBadRequest("An answer does not belong to this course.")

    with transaction.atomic():
        submission = Submission.objects.create(enrollment=enrollment)
        submission.choices.set(choices)

    return redirect("onlinecourse:show_exam_result", course_id=course.pk, submission_id=submission.pk)


@login_required
def show_exam_result(request, course_id, submission_id):
    submission = get_object_or_404(
        Submission.objects.select_related("enrollment__course"),
        pk=submission_id,
        enrollment__course_id=course_id,
        enrollment__user=request.user,
    )
    course = submission.enrollment.course
    selected_ids = set(submission.choices.values_list("pk", flat=True))
    questions = (
        Question.objects.filter(lesson__course=course)
        .order_by("lesson__order", "lesson_id", "pk")
        .prefetch_related("choice_set")
    )
    results = []
    score = 0
    total = 0
    for question in questions:
        points = question.grade if question.is_get_score(selected_ids) else 0
        score += points
        total += question.grade
        results.append({
            "question": question,
            "points": points,
            "choices": [
                {"choice": choice, "selected": choice.pk in selected_ids}
                for choice in question.choice_set.all()
            ],
        })

    return render(request, "onlinecourse/exam_result_bootstrap.html", {
        "course": course,
        "submission": submission,
        "results": results,
        "score": score,
        "total": total,
        "grade": round(score * 100 / total, 1) if total else 0,
        "passed": bool(total and score * 100 >= total * PASS_PERCENT),
        "pass_percent": PASS_PERCENT,
    })
