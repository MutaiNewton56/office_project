from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register(r"company", views.CompanyViewSet)
router.register(r"departments", views.DepartmentViewSet)
router.register(r"employees", views.EmployeeViewSet)
router.register(r"tasks", views.TaskViewSet)
router.register(r"leave-requests", views.LeaveRequestViewSet)
router.register(r"chickens", views.ChickenBatchViewSet)
router.register(r"fish-ponds", views.FishPondViewSet)
router.register(r"pig-pens", views.PigPenViewSet)
router.register(r"projects", views.ConstructionProjectViewSet)
router.register(r"vehicles", views.VehicleViewSet)
router.register(r"trips", views.TripViewSet)
router.register(r"transactions", views.TransactionViewSet)

urlpatterns = [
    path("auth/login/", views.login_view, name="login"),
    path("auth/logout/", views.logout_view, name="logout"),
    path("auth/me/", views.me_view, name="me"),
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path("", include(router.urls)),
]
