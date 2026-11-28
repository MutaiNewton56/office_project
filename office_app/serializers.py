from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import (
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


def related_name(source):
    """A read-only label for a related object, e.g. department -> department_name."""
    return serializers.CharField(source=source, read_only=True, allow_null=True, default=None)


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()
    position = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ["id", "username", "email", "first_name", "last_name", "full_name", "position", "is_staff"]

    def get_full_name(self, obj):
        return obj.get_full_name() or obj.username

    def get_position(self, obj):
        employee = getattr(obj, "employee", None)
        return employee.position if employee else ("Administrator" if obj.is_staff else "")


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = "__all__"


class DepartmentSerializer(serializers.ModelSerializer):
    head_name = related_name("head.full_name")
    division_display = serializers.CharField(source="get_division_display", read_only=True)
    employee_count = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = "__all__"

    def get_employee_count(self, obj):
        return obj.employees.exclude(status=Employee.Status.EXITED).count()


class EmployeeSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(read_only=True)
    department_name = related_name("department.name")
    division = related_name("department.division")

    class Meta:
        model = Employee
        fields = "__all__"
        read_only_fields = ["user"]


class TaskSerializer(serializers.ModelSerializer):
    assignee_name = related_name("assignee.full_name")
    department_name = related_name("department.name")

    class Meta:
        model = Task
        fields = "__all__"


class LeaveRequestSerializer(serializers.ModelSerializer):
    employee_name = related_name("employee.full_name")
    department_name = related_name("employee.department.name")
    days = serializers.IntegerField(read_only=True)

    class Meta:
        model = LeaveRequest
        fields = "__all__"

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None))
        if start and end and end < start:
            raise serializers.ValidationError({"end_date": "The end date must be on or after the start date."})
        return attrs


class ChickenBatchSerializer(serializers.ModelSerializer):
    department_name = related_name("department.name")

    class Meta:
        model = ChickenBatch
        fields = "__all__"


class FishPondSerializer(serializers.ModelSerializer):
    department_name = related_name("department.name")

    class Meta:
        model = FishPond
        fields = "__all__"


class PigPenSerializer(serializers.ModelSerializer):
    department_name = related_name("department.name")

    class Meta:
        model = PigPen
        fields = "__all__"


class ConstructionProjectSerializer(serializers.ModelSerializer):
    department_name = related_name("department.name")
    manager_name = related_name("manager.full_name")

    class Meta:
        model = ConstructionProject
        fields = "__all__"

    def validate_progress(self, value):
        if value > 100:
            raise serializers.ValidationError("Progress is a percentage between 0 and 100.")
        return value


class VehicleSerializer(serializers.ModelSerializer):
    department_name = related_name("department.name")
    driver_name = related_name("driver.full_name")

    class Meta:
        model = Vehicle
        fields = "__all__"


class TripSerializer(serializers.ModelSerializer):
    vehicle_plate = related_name("vehicle.plate_number")
    vehicle_type = related_name("vehicle.vehicle_type")
    driver_name = related_name("driver.full_name")

    class Meta:
        model = Trip
        fields = "__all__"


class TransactionSerializer(serializers.ModelSerializer):
    department_name = related_name("department.name")

    class Meta:
        model = Transaction
        fields = "__all__"
