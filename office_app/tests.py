from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import Employee, LeaveRequest, Task


class AuthTests(APITestCase):
    def setUp(self):
        get_user_model().objects.create_user("alice", password="s3cret-pass")

    def test_login_returns_token(self):
        res = self.client.post("/api/auth/login/", {"username": "alice", "password": "s3cret-pass"})
        self.assertEqual(res.status_code, 200)
        self.assertIn("token", res.data)

    def test_wrong_password_is_rejected(self):
        res = self.client.post("/api/auth/login/", {"username": "alice", "password": "nope"})
        self.assertEqual(res.status_code, 400)

    def test_api_requires_login(self):
        self.assertEqual(self.client.get("/api/employees/").status_code, 401)


class SeededApiTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def setUp(self):
        res = self.client.post("/api/auth/login/", {"username": "demo", "password": "demo1234"})
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {res.data['token']}")

    def test_dashboard_has_every_section(self):
        res = self.client.get("/api/dashboard/")
        self.assertEqual(res.status_code, 200)
        for key in ("people", "agriculture", "construction", "transport", "finance"):
            self.assertIn(key, res.data)
        self.assertEqual(len(res.data["finance"]["monthly"]), 6)
        self.assertGreater(res.data["people"]["employees"], 0)

    def test_every_list_endpoint_responds(self):
        for path in (
            "departments", "employees", "tasks", "leave-requests", "chickens", "fish-ponds",
            "pig-pens", "projects", "vehicles", "trips", "transactions",
        ):
            with self.subTest(path=path):
                res = self.client.get(f"/api/{path}/")
                self.assertEqual(res.status_code, 200)
                self.assertGreater(len(res.data), 0)

    def test_filter_and_search(self):
        res = self.client.get("/api/tasks/?status=done")
        self.assertTrue(all(t["status"] == "done" for t in res.data))
        res = self.client.get("/api/employees/?search=Wanjiku")
        self.assertEqual(res.data[0]["last_name"], "Wanjiku")

    def test_create_task_and_move_it(self):
        assignee = Employee.objects.first()
        res = self.client.post(
            "/api/tasks/",
            {"title": "Test task", "assignee": assignee.id, "priority": "high", "status": "todo"},
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["assignee_name"], assignee.full_name)
        res = self.client.patch(f"/api/tasks/{res.data['id']}/", {"status": "done"}, format="json")
        self.assertEqual(Task.objects.get(pk=res.data["id"]).status, "done")

    def test_approve_leave(self):
        leave = LeaveRequest.objects.filter(status="pending").first()
        res = self.client.post(f"/api/leave-requests/{leave.id}/approve/")
        self.assertEqual(res.data["status"], "approved")

    def test_leave_end_date_must_follow_start(self):
        employee = Employee.objects.first()
        today = date.today()
        res = self.client.post(
            "/api/leave-requests/",
            {"employee": employee.id, "start_date": today, "end_date": today - timedelta(days=1)},
            format="json",
        )
        self.assertEqual(res.status_code, 400)
