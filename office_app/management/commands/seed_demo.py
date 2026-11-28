"""
Fill the database with realistic demo data.

    python manage.py seed_demo            # add demo data (refuses if data exists)
    python manage.py seed_demo --reset    # wipe office data first, then seed

It also creates a login you can hand to clients:
    username: demo    password: demo1234
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from office_app import demo_data
from office_app.models import (
    ChickenBatch,
    Company,
    ConstructionProject,
    Department,
    Employee,
    FishPond,
    LeaveRequest,
    PigPen,
    Task,
    Transaction,
    Trip,
    Vehicle,
)

DEMO_USERNAME = "demo"
DEMO_PASSWORD = "demo1234"

# Deleted children first so foreign keys never block the reset.
RESET_ORDER = [
    Transaction, Trip, Vehicle, ConstructionProject, PigPen, FishPond, ChickenBatch,
    LeaveRequest, Task, Employee, Department, Company,
]


class Command(BaseCommand):
    help = "Load realistic demo data for client presentations."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete existing office data before seeding.")

    @transaction.atomic
    def handle(self, *args, reset=False, **options):
        if reset:
            Department.objects.update(head=None)
            for model in RESET_ORDER:
                model.objects.all().delete()
        elif Employee.objects.exists():
            self.stdout.write(self.style.WARNING("Data already exists. Run with --reset to replace it."))
            return

        data = demo_data.build()
        company = Company.objects.create(**data["company"])

        depts = {}
        for row in data["departments"]:
            row = dict(row)
            local_id, head = row.pop("id"), row.pop("head")
            depts[local_id] = (Department.objects.create(company=company, **row), head)

        employees = {}
        for row in data["employees"]:
            row = dict(row)
            local_id = row.pop("id")
            row["department"] = depts[row["department"]][0]
            employees[local_id] = Employee.objects.create(**row)

        for dept, head in depts.values():
            if head:
                dept.head = employees[head]
                dept.save(update_fields=["head"])

        dept = lambda local_id: depts[local_id][0] if local_id else None  # noqa: E731
        emp = lambda local_id: employees.get(local_id) if local_id else None  # noqa: E731

        def strip(row):
            row = dict(row)
            row.pop("id", None)
            return row

        for row in data["chickens"]:
            row = strip(row)
            row["department"] = dept(row["department"])
            ChickenBatch.objects.create(**row)
        for row in data["fish_ponds"]:
            row = strip(row)
            row["department"] = dept(row["department"])
            FishPond.objects.create(**row)
        for row in data["pig_pens"]:
            row = strip(row)
            row["department"] = dept(row["department"])
            PigPen.objects.create(**row)
        for row in data["projects"]:
            row = strip(row)
            row["department"] = dept(row["department"])
            row["manager"] = emp(row["manager"])
            ConstructionProject.objects.create(**row)

        vehicles = {}
        for row in data["vehicles"]:
            local_id = row["id"]
            row = strip(row)
            row["department"] = dept(row["department"])
            row["driver"] = emp(row["driver"])
            vehicles[local_id] = Vehicle.objects.create(**row)

        Trip.objects.bulk_create(
            [
                Trip(**{**strip(row), "vehicle": vehicles[row["vehicle"]], "driver": emp(row["driver"])})
                for row in data["trips"]
            ]
        )
        for row in data["tasks"]:
            row = strip(row)
            row["department"] = dept(row["department"])
            row["assignee"] = emp(row["assignee"])
            Task.objects.create(**row)
        for row in data["leave_requests"]:
            row = strip(row)
            row["employee"] = emp(row["employee"])
            LeaveRequest.objects.create(**row)
        Transaction.objects.bulk_create(
            [Transaction(**{**strip(row), "department": dept(row["department"])}) for row in data["transactions"]]
        )

        User = get_user_model()
        user, created = User.objects.get_or_create(
            username=DEMO_USERNAME,
            defaults={"first_name": "Grace", "last_name": "Wanjiku", "email": "grace.wanjiku@kilele.co.ke", "is_staff": True},
        )
        user.set_password(DEMO_PASSWORD)
        user.save()
        md = employees[1]
        if md.user_id is None:
            Employee.objects.filter(user=user).update(user=None)
            md.user = user
            md.save(update_fields=["user"])

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {len(employees)} employees, {len(vehicles)} vehicles, {len(data['trips'])} trips "
                f"and {len(data['transactions'])} transactions.\n"
                f"Log in with  username: {DEMO_USERNAME}   password: {DEMO_PASSWORD}"
            )
        )
