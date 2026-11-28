from datetime import date
from decimal import Decimal

from django.contrib.auth import authenticate
from django.db.models import Avg, Count, Q, Sum
from django.db.models.functions import TruncMonth
from rest_framework import permissions, status, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from .models import (
    ChickenBatch,
    Company,
    ConstructionProject,
    Department,
    Division,
    Employee,
    FishPond,
    LeaveRequest,
    PigPen,
    Task,
    Transaction,
    Trip,
    Vehicle,
)
from .serializers import (
    ChickenBatchSerializer,
    CompanySerializer,
    ConstructionProjectSerializer,
    DepartmentSerializer,
    EmployeeSerializer,
    FishPondSerializer,
    LeaveRequestSerializer,
    PigPenSerializer,
    TaskSerializer,
    TransactionSerializer,
    TripSerializer,
    UserSerializer,
    VehicleSerializer,
)


# --------------------------------------------------------------------------
# Authentication
# --------------------------------------------------------------------------
@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login_view(request):
    username = (request.data.get("username") or "").strip()
    password = request.data.get("password") or ""
    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response(
            {"detail": "That username and password don't match an account."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"token": token.key, "user": UserSerializer(user).data})


@api_view(["POST"])
def logout_view(request):
    Token.objects.filter(user=request.user).delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["GET"])
def me_view(request):
    return Response(UserSerializer(request.user).data)


# --------------------------------------------------------------------------
# Resource endpoints
# --------------------------------------------------------------------------
class FilteredViewSet(viewsets.ModelViewSet):
    """
    A ModelViewSet with simple exact-match filtering.

    List any field names in ``filter_fields`` and clients can filter with
    query parameters, e.g. ``/api/tasks/?status=todo&priority=high``.
    Search (``?search=``) and ordering (``?ordering=``) come from the
    default filter backends configured in settings.
    """

    filter_fields = []

    def get_queryset(self):
        queryset = super().get_queryset()
        for field in self.filter_fields:
            value = self.request.query_params.get(field)
            if value not in (None, ""):
                queryset = queryset.filter(**{field: value})
        return queryset


class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer


class DepartmentViewSet(FilteredViewSet):
    queryset = Department.objects.select_related("head").all()
    serializer_class = DepartmentSerializer
    filter_fields = ["division"]
    search_fields = ["name", "code", "description"]
    ordering_fields = ["name", "division"]


class EmployeeViewSet(FilteredViewSet):
    queryset = Employee.objects.select_related("department").all()
    serializer_class = EmployeeSerializer
    filter_fields = ["department", "status", "employment_type", "department__division"]
    search_fields = ["first_name", "last_name", "email", "position", "phone"]
    ordering_fields = ["first_name", "last_name", "hire_date", "salary"]


class TaskViewSet(FilteredViewSet):
    queryset = Task.objects.select_related("assignee", "department").all()
    serializer_class = TaskSerializer
    filter_fields = ["status", "priority", "assignee", "department"]
    search_fields = ["title", "description"]
    ordering_fields = ["due_date", "priority", "created_at"]


class LeaveRequestViewSet(FilteredViewSet):
    queryset = LeaveRequest.objects.select_related("employee", "employee__department").all()
    serializer_class = LeaveRequestSerializer
    filter_fields = ["status", "leave_type", "employee"]
    search_fields = ["employee__first_name", "employee__last_name", "reason"]
    ordering_fields = ["start_date", "created_at"]

    def _set_status(self, request, new_status):
        leave = self.get_object()
        leave.status = new_status
        leave.save(update_fields=["status", "updated_at"])
        return Response(self.get_serializer(leave).data)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return self._set_status(request, LeaveRequest.Status.APPROVED)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        return self._set_status(request, LeaveRequest.Status.REJECTED)


class ChickenBatchViewSet(FilteredViewSet):
    queryset = ChickenBatch.objects.select_related("department").all()
    serializer_class = ChickenBatchSerializer
    filter_fields = ["purpose", "department"]
    search_fields = ["batch_code", "breed", "house"]


class FishPondViewSet(FilteredViewSet):
    queryset = FishPond.objects.select_related("department").all()
    serializer_class = FishPondSerializer
    filter_fields = ["species", "department"]
    search_fields = ["pond_name"]


class PigPenViewSet(FilteredViewSet):
    queryset = PigPen.objects.select_related("department").all()
    serializer_class = PigPenSerializer
    filter_fields = ["stage", "department"]
    search_fields = ["pen_name"]


class ConstructionProjectViewSet(FilteredViewSet):
    queryset = ConstructionProject.objects.select_related("department", "manager").all()
    serializer_class = ConstructionProjectSerializer
    filter_fields = ["status", "department", "manager"]
    search_fields = ["name", "client", "location"]
    ordering_fields = ["start_date", "end_date", "budget", "progress"]


class VehicleViewSet(FilteredViewSet):
    queryset = Vehicle.objects.select_related("department", "driver").all()
    serializer_class = VehicleSerializer
    filter_fields = ["vehicle_type", "status", "driver"]
    search_fields = ["plate_number", "make_model"]


class TripViewSet(FilteredViewSet):
    queryset = Trip.objects.select_related("vehicle", "driver").all()
    serializer_class = TripSerializer
    filter_fields = ["vehicle", "driver", "status"]
    search_fields = ["destination", "origin", "purpose", "vehicle__plate_number"]
    ordering_fields = ["trip_date", "revenue", "distance_km"]


class TransactionViewSet(FilteredViewSet):
    queryset = Transaction.objects.select_related("department").all()
    serializer_class = TransactionSerializer
    filter_fields = ["kind", "division", "category", "department"]
    search_fields = ["description", "category", "reference"]
    ordering_fields = ["date", "amount"]


# --------------------------------------------------------------------------
# Dashboard
# --------------------------------------------------------------------------
def _num(value):
    """Turn a Decimal/None aggregate into a JSON-friendly number."""
    if value is None:
        return 0
    if isinstance(value, Decimal):
        return float(value)
    return value


def _month_start(day, months_back=0):
    year, month = day.year, day.month - months_back
    while month <= 0:
        month += 12
        year -= 1
    return date(year, month, 1)


@api_view(["GET"])
def dashboard_view(request):
    today = date.today()
    month_start = _month_start(today)
    six_months_ago = _month_start(today, 5)

    company = Company.objects.first()

    # People and work
    employees = Employee.objects.exclude(status=Employee.Status.EXITED)
    open_tasks = Task.objects.exclude(status=Task.Status.DONE)
    people = {
        "employees": employees.count(),
        "on_leave": employees.filter(status=Employee.Status.ON_LEAVE).count(),
        "departments": Department.objects.count(),
        "open_tasks": open_tasks.count(),
        "overdue_tasks": open_tasks.filter(due_date__lt=today).count(),
        "pending_leave": LeaveRequest.objects.filter(status=LeaveRequest.Status.PENDING).count(),
        "monthly_payroll": _num(employees.aggregate(total=Sum("salary"))["total"]),
    }

    # Agriculture
    layers = ChickenBatch.objects.filter(purpose=ChickenBatch.Purpose.EGGS).aggregate(total=Sum("number"))["total"]
    broilers = ChickenBatch.objects.filter(purpose=ChickenBatch.Purpose.MEAT).aggregate(total=Sum("number"))["total"]
    agriculture = {
        "layers": _num(layers),
        "broilers": _num(broilers),
        "fish": _num(FishPond.objects.aggregate(total=Sum("fish_quantity"))["total"]),
        "ponds": FishPond.objects.count(),
        "pigs": _num(PigPen.objects.aggregate(total=Sum("number_of_pigs"))["total"]),
        "pens": PigPen.objects.count(),
        "next_harvest": FishPond.objects.filter(expected_harvest__gte=today)
        .order_by("expected_harvest")
        .values("pond_name", "expected_harvest")
        .first(),
    }

    # Construction
    live_projects = ConstructionProject.objects.exclude(status=ConstructionProject.Status.COMPLETED)
    project_totals = live_projects.aggregate(budget=Sum("budget"), spent=Sum("spent"), progress=Avg("progress"))
    construction = {
        "active_projects": live_projects.filter(status=ConstructionProject.Status.ACTIVE).count(),
        "open_projects": live_projects.count(),
        "completed_projects": ConstructionProject.objects.filter(status=ConstructionProject.Status.COMPLETED).count(),
        "budget": _num(project_totals["budget"]),
        "spent": _num(project_totals["spent"]),
        "avg_progress": round(_num(project_totals["progress"])),
    }

    # Transport
    fleet = Vehicle.objects.aggregate(
        total=Count("id"),
        available=Count("id", filter=Q(status=Vehicle.Status.AVAILABLE)),
        on_trip=Count("id", filter=Q(status=Vehicle.Status.ON_TRIP)),
        maintenance=Count("id", filter=Q(status=Vehicle.Status.MAINTENANCE)),
    )
    month_trips = Trip.objects.filter(trip_date__gte=month_start).exclude(status=Trip.Status.CANCELLED)
    trip_totals = month_trips.aggregate(revenue=Sum("revenue"), fuel=Sum("fuel_cost"), km=Sum("distance_km"))
    transport = {
        "vehicles": fleet["total"],
        "available": fleet["available"],
        "on_trip": fleet["on_trip"],
        "maintenance": fleet["maintenance"],
        "trips_this_month": month_trips.count(),
        "revenue_this_month": _num(trip_totals["revenue"]),
        "fuel_this_month": _num(trip_totals["fuel"]),
        "km_this_month": _num(trip_totals["km"]),
    }

    # Finance
    month_tx = Transaction.objects.filter(date__gte=month_start)
    income_month = _num(month_tx.filter(kind=Transaction.Kind.INCOME).aggregate(t=Sum("amount"))["t"])
    expense_month = _num(month_tx.filter(kind=Transaction.Kind.EXPENSE).aggregate(t=Sum("amount"))["t"])

    monthly_rows = (
        Transaction.objects.filter(date__gte=six_months_ago)
        .annotate(month=TruncMonth("date"))
        .order_by()
        .values("month")
        .annotate(
            income=Sum("amount", filter=Q(kind=Transaction.Kind.INCOME)),
            expense=Sum("amount", filter=Q(kind=Transaction.Kind.EXPENSE)),
        )
    )
    by_month = {row["month"].strftime("%Y-%m"): row for row in monthly_rows}
    monthly = []
    for back in range(5, -1, -1):
        key = _month_start(today, back).strftime("%Y-%m")
        row = by_month.get(key, {})
        monthly.append({"month": key, "income": _num(row.get("income")), "expense": _num(row.get("expense"))})

    division_rows = (
        Transaction.objects.filter(date__gte=six_months_ago)
        .order_by()
        .values("division")
        .annotate(
            income=Sum("amount", filter=Q(kind=Transaction.Kind.INCOME)),
            expense=Sum("amount", filter=Q(kind=Transaction.Kind.EXPENSE)),
        )
    )
    by_division = {row["division"]: row for row in division_rows}
    divisions = [
        {
            "division": value,
            "label": label,
            "income": _num(by_division.get(value, {}).get("income")),
            "expense": _num(by_division.get(value, {}).get("expense")),
        }
        for value, label in Division.choices
    ]

    finance = {
        "income_this_month": income_month,
        "expense_this_month": expense_month,
        "net_this_month": income_month - expense_month,
        "monthly": monthly,
        "by_division": divisions,
    }

    upcoming_tasks = TaskSerializer(open_tasks.select_related("assignee", "department").order_by("due_date")[:6], many=True).data
    recent_trips = TripSerializer(
        Trip.objects.filter(trip_date__lte=today).select_related("vehicle", "driver").order_by("-trip_date")[:5], many=True
    ).data
    pending_leave = LeaveRequestSerializer(
        LeaveRequest.objects.filter(status=LeaveRequest.Status.PENDING).select_related("employee")[:5], many=True
    ).data

    return Response(
        {
            "company": CompanySerializer(company).data if company else None,
            "generated_at": today.isoformat(),
            "people": people,
            "agriculture": agriculture,
            "construction": construction,
            "transport": transport,
            "finance": finance,
            "upcoming_tasks": upcoming_tasks,
            "recent_trips": recent_trips,
            "pending_leave": pending_leave,
        }
    )
