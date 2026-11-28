from django.contrib import admin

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

admin.site.site_header = "Office management – admin"
admin.site.site_title = "Office admin"


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "currency")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "division", "head")
    list_filter = ("division",)
    search_fields = ("name", "code")


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "position", "department", "employment_type", "status", "hire_date")
    list_filter = ("status", "employment_type", "department")
    search_fields = ("first_name", "last_name", "email", "phone")


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "assignee", "priority", "status", "due_date")
    list_filter = ("status", "priority", "department")
    search_fields = ("title",)


@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ("employee", "leave_type", "start_date", "end_date", "status")
    list_filter = ("status", "leave_type")
    actions = ["approve", "reject"]

    @admin.action(description="Approve selected requests")
    def approve(self, request, queryset):
        queryset.update(status=LeaveRequest.Status.APPROVED)

    @admin.action(description="Reject selected requests")
    def reject(self, request, queryset):
        queryset.update(status=LeaveRequest.Status.REJECTED)


@admin.register(ChickenBatch)
class ChickenBatchAdmin(admin.ModelAdmin):
    list_display = ("batch_code", "purpose", "breed", "number", "age_in_weeks", "house")
    list_filter = ("purpose",)


@admin.register(FishPond)
class FishPondAdmin(admin.ModelAdmin):
    list_display = ("pond_name", "species", "fish_quantity", "expected_harvest")
    list_filter = ("species",)


@admin.register(PigPen)
class PigPenAdmin(admin.ModelAdmin):
    list_display = ("pen_name", "stage", "number_of_pigs", "avg_weight_kg")
    list_filter = ("stage",)


@admin.register(ConstructionProject)
class ConstructionProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "client", "location", "status", "progress", "budget", "spent")
    list_filter = ("status",)
    search_fields = ("name", "client", "location")


class TripInline(admin.TabularInline):
    model = Trip
    extra = 0
    fields = ("trip_date", "destination", "driver", "distance_km", "revenue", "status")


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("plate_number", "vehicle_type", "make_model", "driver", "status", "next_service_date")
    list_filter = ("vehicle_type", "status")
    search_fields = ("plate_number", "make_model")
    inlines = [TripInline]


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ("trip_date", "vehicle", "destination", "driver", "revenue", "status")
    list_filter = ("status", "vehicle__vehicle_type")
    date_hierarchy = "trip_date"


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("date", "description", "kind", "division", "category", "amount")
    list_filter = ("kind", "division", "category")
    search_fields = ("description", "reference")
    date_hierarchy = "date"
