from django.contrib import admin
from .models import Client, Trainer, Subscription, Workout


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "phone", "registered_at")
    search_fields = ("name", "email")
    list_filter = ("registered_at",)


@admin.register(Trainer)
class TrainerAdmin(admin.ModelAdmin):
    list_display = ("name", "specialty", "experience_years")
    search_fields = ("name", "specialty")


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ("client", "type", "price", "start_date", "end_date", "status")
    list_filter = ("status", "type")
    search_fields = ("client__name", "type")
    autocomplete_fields = ("client",)
    list_editable = ("status",)


@admin.register(Workout)
class WorkoutAdmin(admin.ModelAdmin):
    list_display = ("title", "trainer", "date_time", "duration_min", "places_left")
    list_filter = ("dt", "trainer", "date_time")
    search_fields = ("title", "trainer__name")
    filter_horizontal = ("clients",)