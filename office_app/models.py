"""
Data model for the office management system.

The company runs three operating divisions (Agriculture, Construction and
Transport) supported by a head office. Every operational record belongs to a
department, and every department belongs to a division, which is what lets the
dashboard roll figures up per division.
"""
from decimal import Decimal

from django.conf import settings
from django.db import models


class Division(models.TextChoices):
    AGRICULTURE = "agriculture", "Agriculture"
    CONSTRUCTION = "construction", "Construction"
    TRANSPORT = "transport", "Transport"
    HEAD_OFFICE = "head_office", "Head office"


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


# --------------------------------------------------------------------------
# Organisation
# --------------------------------------------------------------------------
class Company(TimeStampedModel):
    name = models.CharField(max_length=100)
    tagline = models.CharField(max_length=200, blank=True)
    city = models.CharField(max_length=100, blank=True)
    currency = models.CharField(max_length=3, default="KES")

    class Meta:
        verbose_name_plural = "companies"

    def __str__(self):
        return self.name


class Department(TimeStampedModel):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, blank=True)
    description = models.TextField(blank=True)
    division = models.CharField(max_length=20, choices=Division.choices, default=Division.HEAD_OFFICE)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, null=True, blank=True, related_name="departments")
    head = models.ForeignKey(
        "Employee", on_delete=models.SET_NULL, null=True, blank=True, related_name="departments_led"
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Employee(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        ON_LEAVE = "on_leave", "On leave"
        EXITED = "exited", "Exited"

    class EmploymentType(models.TextChoices):
        PERMANENT = "permanent", "Permanent"
        CONTRACT = "contract", "Contract"
        CASUAL = "casual", "Casual"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="employee"
    )
    first_name = models.CharField(max_length=60)
    last_name = models.CharField(max_length=60)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    position = models.CharField(max_length=100)
    department = models.ForeignKey(
        Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="employees"
    )
    employment_type = models.CharField(
        max_length=20, choices=EmploymentType.choices, default=EmploymentType.PERMANENT
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    salary = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    hire_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["first_name", "last_name"]

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def __str__(self):
        return self.full_name


# --------------------------------------------------------------------------
# Work
# --------------------------------------------------------------------------
class Task(TimeStampedModel):
    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"

    class Status(models.TextChoices):
        TODO = "todo", "To do"
        IN_PROGRESS = "in_progress", "In progress"
        REVIEW = "review", "In review"
        DONE = "done", "Done"

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    assignee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="tasks")
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TODO)
    due_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["due_date", "-created_at"]

    def __str__(self):
        return self.title


class LeaveRequest(TimeStampedModel):
    class LeaveType(models.TextChoices):
        ANNUAL = "annual", "Annual"
        SICK = "sick", "Sick"
        COMPASSIONATE = "compassionate", "Compassionate"
        MATERNITY = "maternity", "Maternity / paternity"
        UNPAID = "unpaid", "Unpaid"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="leave_requests")
    leave_type = models.CharField(max_length=20, choices=LeaveType.choices, default=LeaveType.ANNUAL)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)

    class Meta:
        ordering = ["-start_date"]

    @property
    def days(self):
        if not self.start_date or not self.end_date:
            return 0
        return (self.end_date - self.start_date).days + 1

    def __str__(self):
        return f"{self.employee} – {self.get_leave_type_display()} ({self.start_date})"


# --------------------------------------------------------------------------
# Agriculture
# --------------------------------------------------------------------------
class ChickenBatch(TimeStampedModel):
    class Purpose(models.TextChoices):
        MEAT = "meat", "Meat (broilers)"
        EGGS = "eggs", "Eggs (layers)"

    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True, related_name="chicken_batches")
    batch_code = models.CharField(max_length=20, blank=True)
    breed = models.CharField(max_length=60, blank=True)
    house = models.CharField(max_length=60, blank=True)
    number = models.PositiveIntegerField()
    age_in_weeks = models.PositiveIntegerField()
    purpose = models.CharField(max_length=50, choices=Purpose.choices)
    mortality = models.PositiveIntegerField(default=0)
    date_acquired = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-date_acquired", "batch_code"]
        verbose_name_plural = "chicken batches"

    def __str__(self):
        return f"{self.batch_code or 'Batch'}: {self.number} birds for {self.purpose}"


class FishPond(TimeStampedModel):
    class Species(models.TextChoices):
        TILAPIA = "tilapia", "Tilapia"
        CATFISH = "catfish", "Catfish"
        TROUT = "trout", "Trout"

    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True, related_name="fish_ponds")
    pond_name = models.CharField(max_length=100)
    species = models.CharField(max_length=20, choices=Species.choices, default=Species.TILAPIA)
    fish_quantity = models.PositiveIntegerField()
    size_sqm = models.PositiveIntegerField(default=0)
    stocked_on = models.DateField(null=True, blank=True)
    expected_harvest = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["pond_name"]

    def __str__(self):
        return self.pond_name


class PigPen(TimeStampedModel):
    class Stage(models.TextChoices):
        WEANERS = "weaners", "Weaners"
        GROWERS = "growers", "Growers"
        FINISHERS = "finishers", "Finishers"
        BREEDERS = "breeders", "Breeding sows"

    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True, related_name="pig_pens")
    pen_name = models.CharField(max_length=60, blank=True)
    stage = models.CharField(max_length=20, choices=Stage.choices, default=Stage.GROWERS)
    number_of_pigs = models.PositiveIntegerField()
    avg_weight_kg = models.DecimalField(max_digits=6, decimal_places=1, default=Decimal("0"))

    class Meta:
        ordering = ["pen_name"]

    def __str__(self):
        return f"{self.pen_name or 'Pen'}: {self.number_of_pigs} pigs"


# --------------------------------------------------------------------------
# Construction
# --------------------------------------------------------------------------
class ConstructionProject(TimeStampedModel):
    class Status(models.TextChoices):
        PLANNING = "planning", "Planning"
        ACTIVE = "active", "In progress"
        ON_HOLD = "on_hold", "On hold"
        COMPLETED = "completed", "Completed"

    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True, related_name="projects")
    name = models.CharField(max_length=100)
    client = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=100)
    manager = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="projects_managed")
    budget = models.DecimalField(max_digits=14, decimal_places=2)
    spent = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0"))
    progress = models.PositiveSmallIntegerField(default=0, help_text="Percent complete, 0–100")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PLANNING)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-start_date", "name"]

    def __str__(self):
        return self.name


# --------------------------------------------------------------------------
# Transport
# --------------------------------------------------------------------------
class Vehicle(TimeStampedModel):
    VEHICLE_TYPE_CHOICES = [
        ("taxi", "Taxi"),
        ("lorry", "Lorry"),
        ("van", "Van"),
        ("pickup", "Pickup"),
    ]

    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        ON_TRIP = "on_trip", "On a trip"
        MAINTENANCE = "maintenance", "In maintenance"

    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True, related_name="vehicles")
    vehicle_type = models.CharField(max_length=10, choices=VEHICLE_TYPE_CHOICES)
    plate_number = models.CharField(max_length=20, unique=True)
    make_model = models.CharField(max_length=60, blank=True)
    capacity = models.CharField(max_length=40, blank=True, help_text="e.g. 4 seats or 10 tonnes")
    driver = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="vehicles")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    mileage_km = models.PositiveIntegerField(default=0)
    next_service_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["plate_number"]

    def __str__(self):
        return f"{self.vehicle_type.upper()} - {self.plate_number}"


class Trip(TimeStampedModel):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="trips")
    driver = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, related_name="trips")
    origin = models.CharField(max_length=100, blank=True)
    destination = models.CharField(max_length=100)
    purpose = models.TextField(blank=True)
    trip_date = models.DateField()
    distance_km = models.PositiveIntegerField(default=0)
    revenue = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    fuel_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0"))
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)

    class Meta:
        ordering = ["-trip_date"]

    def __str__(self):
        return f"{self.vehicle} to {self.destination}"


# --------------------------------------------------------------------------
# Finance
# --------------------------------------------------------------------------
class Transaction(TimeStampedModel):
    class Kind(models.TextChoices):
        INCOME = "income", "Income"
        EXPENSE = "expense", "Expense"

    date = models.DateField()
    description = models.CharField(max_length=200)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    category = models.CharField(max_length=60, blank=True)
    division = models.CharField(max_length=20, choices=Division.choices, default=Division.HEAD_OFFICE)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, related_name="transactions")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    reference = models.CharField(max_length=40, blank=True)

    class Meta:
        ordering = ["-date", "-id"]

    def __str__(self):
        return f"{self.date} {self.kind} {self.amount}"
