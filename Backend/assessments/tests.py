from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from institutes.models import Department, Institute, Semester
from .models import AttemptAnswer, Option, Question, Quiz, QuizAttempt

User = get_user_model()


class AssessmentTestsBase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.institute = Institute.objects.create(name="Test Institute")

        cls.dept_a = Department.objects.create(
            name="Computer Science",
            institute=cls.institute,
        )
        cls.dept_b = Department.objects.create(
            name="Mechanical",
            institute=cls.institute,
        )

        cls.sem_a1 = Semester.objects.create(name="Sem 1", department=cls.dept_a)
        cls.sem_a2 = Semester.objects.create(name="Sem 2", department=cls.dept_a)
        cls.sem_b1 = Semester.objects.create(name="Sem 1", department=cls.dept_b)

        cls.teacher_a = User.objects.create_user(
            email="teacher_a@abc.com",
            password="Password123!",
            role="teacher",
            department=cls.dept_a,
            semester=None,
        )
        cls.teacher_b = User.objects.create_user(
            email="teacher_b@abc.com",
            password="Password123!",
            role="teacher",
            department=cls.dept_b,
            semester=None,
        )
        cls.student_a1 = User.objects.create_user(
            email="student_a1@abc.com",
            password="Password123!",
            role="student",
            department=cls.dept_a,
            semester=cls.sem_a1,
        )
        cls.student_a2 = User.objects.create_user(
            email="student_a2@abc.com",
            password="Password123!",
            role="student",
            department=cls.dept_a,
            semester=cls.sem_a2,
        )
        cls.student_b1 = User.objects.create_user(
            email="student_b1@abc.com",
            password="Password123!",
            role="student",
            department=cls.dept_b,
            semester=cls.sem_b1,
        )

    def _create_quiz_with_question(
        self,
        *,
        semester,
        created_by,
        title="Quiz 1",
        is_published=False,
        start_time=None,
        end_time=None,
    ):
        quiz = Quiz.objects.create(
            title=title,
            semester=semester,
            created_by=created_by,
            is_published=is_published,
            start_time=start_time,
            end_time=end_time,
        )
        question = Question.objects.create(quiz=quiz, text="2 + 2 = ?")
        opt_wrong = Option.objects.create(question=question, text="3", is_correct=False)
        opt_right = Option.objects.create(question=question, text="4", is_correct=True)
        return quiz, question, opt_wrong, opt_right


class TeacherQuizAndQuestionTests(AssessmentTestsBase):
    def test_teacher_scoped_to_own_department(self):
        quiz_b, *_ = self._create_quiz_with_question(
            semester=self.sem_b1, created_by=self.teacher_b, title="Dept B Quiz"
        )
        self.client.force_authenticate(user=self.teacher_a)

        res = self.client.get(reverse("quiz-list"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        ids = [q["id"] for q in res.data]
        self.assertNotIn(quiz_b.id, ids)

        detail_res = self.client.get(reverse("quiz-detail", args=[quiz_b.id]))
        self.assertEqual(detail_res.status_code, status.HTTP_404_NOT_FOUND)

    def test_student_cannot_access_teacher_quiz_endpoints(self):
        self.client.force_authenticate(user=self.student_a1)
        res = self.client.post(
            reverse("quiz-list"),
            {"title": "Hacked Quiz", "semester": self.sem_a1.id},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_publish_rejects_empty_or_invalid_quiz_then_succeeds(self):
        quiz = Quiz.objects.create(
            title="Draft Quiz",
            semester=self.sem_a1,
            created_by=self.teacher_a,
            is_published=False,
        )
        self.client.force_authenticate(user=self.teacher_a)

        res = self.client.post(reverse("quiz-publish", args=[quiz.id]))
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("problems", res.data)

        q = Question.objects.create(quiz=quiz, text="Capital of Pakistan?")
        Option.objects.create(question=q, text="Lahore", is_correct=False)
        Option.objects.create(question=q, text="Islamabad", is_correct=True)

        res_ok = self.client.post(reverse("quiz-publish", args=[quiz.id]))
        self.assertEqual(res_ok.status_code, status.HTTP_200_OK)
        quiz.refresh_from_db()
        self.assertTrue(quiz.is_published)

    def test_attempt_locks_quiz_edit_delete_and_question_changes(self):
        quiz, question, opt_wrong, _ = self._create_quiz_with_question(
            semester=self.sem_a1, created_by=self.teacher_a, is_published=True
        )
        attempt = QuizAttempt.objects.create(
            quiz=quiz, student=self.student_a1, score=0, total_questions=1
        )
        AttemptAnswer.objects.create(
            attempt=attempt, question=question, selected_option=opt_wrong
        )

        self.client.force_authenticate(user=self.teacher_a)

        res_patch = self.client.patch(
            reverse("quiz-detail", args=[quiz.id]),
            {"semester": self.sem_a2.id},
            format="json",
        )
        self.assertEqual(res_patch.status_code, status.HTTP_400_BAD_REQUEST)

        res_del = self.client.delete(reverse("quiz-detail", args=[quiz.id]))
        self.assertEqual(res_del.status_code, status.HTTP_400_BAD_REQUEST)

        res_q = self.client.post(
            reverse("question-list", args=[quiz.id]),
            {"text": "New Q"},
            format="json",
        )
        self.assertEqual(res_q.status_code, status.HTTP_400_BAD_REQUEST)


class StudentQuizFlowTests(AssessmentTestsBase):
    def test_student_list_only_shows_published_matching_semester_and_dept(self):
        published_match, *_ = self._create_quiz_with_question(
            semester=self.sem_a1,
            created_by=self.teacher_a,
            title="Published A1",
            is_published=True,
        )
        draft_match, *_ = self._create_quiz_with_question(
            semester=self.sem_a1,
            created_by=self.teacher_a,
            title="Draft A1",
            is_published=False,
        )
        other_sem, *_ = self._create_quiz_with_question(
            semester=self.sem_a2,
            created_by=self.teacher_a,
            title="Published A2",
            is_published=True,
        )
        other_dept, *_ = self._create_quiz_with_question(
            semester=self.sem_b1,
            created_by=self.teacher_b,
            title="Published B1",
            is_published=True,
        )

        self.client.force_authenticate(user=self.student_a1)
        res = self.client.get(reverse("student-quiz-list"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)

        returned_ids = [item["id"] for item in res.data]
        self.assertIn(published_match.id, returned_ids)
        self.assertNotIn(draft_match.id, returned_ids)
        self.assertNotIn(other_sem.id, returned_ids)
        self.assertNotIn(other_dept.id, returned_ids)

    def test_student_detail_hides_is_correct(self):
        quiz, *_ = self._create_quiz_with_question(
            semester=self.sem_a1, created_by=self.teacher_a, is_published=True
        )
        self.client.force_authenticate(user=self.student_a1)

        res = self.client.get(reverse("student-quiz-detail", args=[quiz.id]))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        options = res.data["questions"][0]["options"]
        self.assertTrue(len(options) >= 2)
        for opt in options:
            self.assertNotIn("is_correct", opt)

    def test_submit_grades_prevents_duplicate_and_appears_in_attempts(self):
        quiz, question, _, opt_right = self._create_quiz_with_question(
            semester=self.sem_a1, created_by=self.teacher_a, is_published=True
        )
        self.client.force_authenticate(user=self.student_a1)

        payload = {"answers": [{"question_id": question.id, "option_id": opt_right.id}]}
        url = reverse("student-quiz-submit", args=[quiz.id])

        res = self.client.post(url, payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["total_questions"], 1)

        res_dup = self.client.post(url, payload, format="json")
        self.assertEqual(res_dup.status_code, status.HTTP_400_BAD_REQUEST)

        list_res = self.client.get(reverse("student-quiz-list"))
        entry = next(i for i in list_res.data if i["id"] == quiz.id)
        self.assertTrue(entry["already_attempted"])

        attempts_res = self.client.get(reverse("student-attempt-list"))
        self.assertEqual(attempts_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(attempts_res.data), 1)

    def test_submit_rejects_outside_time_window_and_invalid_option(self):
        now = timezone.now()
        future_quiz, q_future, _, opt_future = self._create_quiz_with_question(
            semester=self.sem_a1,
            created_by=self.teacher_a,
            title="Future Quiz",
            is_published=True,
            start_time=now + timedelta(hours=2),
            end_time=now + timedelta(hours=3),
        )
        self.client.force_authenticate(user=self.student_a1)

        res_early = self.client.post(
            reverse("student-quiz-submit", args=[future_quiz.id]),
            {"answers": [{"question_id": q_future.id, "option_id": opt_future.id}]},
            format="json",
        )
        self.assertEqual(res_early.status_code, status.HTTP_400_BAD_REQUEST)

        open_quiz, q_open, _, _ = self._create_quiz_with_question(
            semester=self.sem_a1,
            created_by=self.teacher_a,
            title="Open Quiz",
            is_published=True,
        )
        other_quiz, _, _, opt_other = self._create_quiz_with_question(
            semester=self.sem_a1,
            created_by=self.teacher_a,
            title="Other Quiz",
            is_published=True,
        )

        res_bad_opt = self.client.post(
            reverse("student-quiz-submit", args=[open_quiz.id]),
            {"answers": [{"question_id": q_open.id, "option_id": opt_other.id}]},
            format="json",
        )
        self.assertEqual(res_bad_opt.status_code, status.HTTP_400_BAD_REQUEST)