from django.urls import path
from django.contrib.auth import views as auth_views

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("statistics/", views.statistics, name="statistics"),

    # Клиенты
    path("clients/", views.ClientListView.as_view(), name="client_list"),
    path("clients/create/", views.client_create, name="client_create"),
    path("clients/<int:pk>/", views.client_detail, name="client_detail"),
    path("clients/<int:pk>/edit/", views.client_update, name="client_update"),
    path("clients/<int:pk>/delete/", views.client_delete, name="client_delete"),

    # Абонементы
    path("subscriptions/", views.SubscriptionListView.as_view(), name="subscription_list"),
    path("subscriptions/create/", views.subscription_create, name="subscription_create"),
    path("subscriptions/<int:pk>/edit/", views.subscription_update, name="subscription_update"),
    path("subscriptions/<int:pk>/delete/", views.subscription_delete, name="subscription_delete"),

    # Тренировки
    path("workouts/", views.WorkoutListView.as_view(), name="workout_list"),
    path("workouts/create/", views.workout_create, name="workout_create"),
    path("workouts/<int:pk>/", views.workout_detail, name="workout_detail"),
    path("workouts/<int:pk>/edit/", views.workout_update, name="workout_update"),
    path("workouts/<int:pk>/delete/", views.workout_delete, name="workout_delete"),
    path("workouts/<int:pk>/enroll/", views.workout_enroll, name="workout_enroll"),

    # Аутентификация
    path("login/", auth_views.LoginView.as_view(template_name="main/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]