from django import forms
from .models import Client, Subscription, Workout


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ["name", "email", "phone"]


class SubscriptionForm(forms.ModelForm):
    class Meta:
        model = Subscription
        fields = ["client", "type", "price", "start_date", "end_date", "status"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")
        if start and end and end < start:
            raise forms.ValidationError("Дата окончания раньше даты начала")
        return cleaned


class WorkoutForm(forms.ModelForm):
    class Meta:
        model = Workout
        fields = ["trainer", "title", "dt", "date_time", "duration_min", "max_clients"]
        widgets = {
            "date_time": forms.DateTimeInput(attrs={"type": "datetime-local"}),
        }


class WorkoutEnrollForm(forms.ModelForm):
    """Форма записи клиента на тренировку."""
    class Meta:
        model = Workout
        fields = ["clients"]


class SubscriptionSearchForm(forms.Form):
    q = forms.CharField(required=False, label="Поиск по клиенту")
    status = forms.ChoiceField(
        required=False,
        choices=[("", "Все статусы")] + Subscription.STATUS_CHOICES,
        label="Статус",
    )
    sort = forms.ChoiceField(
        required=False,
        choices=[
            ("", "По умолчанию"),
            ("price", "Цена ↑"),
            ("-price", "Цена ↓"),
            ("end_date", "Окончание ↑"),
        ],
        label="Сортировка",
    )