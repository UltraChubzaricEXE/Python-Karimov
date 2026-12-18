from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Count, Avg, Q
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.views.generic import ListView

from .models import Client, Trainer, Subscription, Workout
from .forms import (ClientForm, SubscriptionForm, WorkoutForm,
                    WorkoutEnrollForm, SubscriptionSearchForm)


PAGE_SIZE = 10


def is_admin(user):
    return user.is_staff


def admin_required(view_func):
    @login_required
    def _wrapped(request, *args, **kwargs):
        if not is_admin(request.user):
            return HttpResponseForbidden("Р”РѕСЃС‚СѓРї С‚РѕР»СЊРєРѕ РґР»СЏ Р°РґРјРёРЅРёСЃС‚СЂР°С‚РѕСЂР°")
        return view_func(request, *args, **kwargs)
    return _wrapped


def index(request):
    context = {
        "workout_count": Workout.objects.count(),
        "client_count": Client.objects.count(),
        "trainer_count": Trainer.objects.count(),
        "active_subs": Subscription.objects.filter(status="active").count(),
    }
    return render(request, "main/index.html", context)


class ClientListView(ListView):
    model = Client
    template_name = "main/client_list.html"
    context_object_name = "clients"
    paginate_by = PAGE_SIZE
    ordering = ["name"]


@login_required
def client_detail(request, pk):
    client = get_object_or_404(Client, pk=pk)
    subscriptions = client.subscriptions.all()
    workouts = client.workouts.all()
    return render(request, "main/client_detail.html", {
        "client": client,
        "subscriptions": subscriptions,
        "workouts": workouts,
    })


@admin_required
def client_create(request):
    form = ClientForm(request.POST or None)
    if form.is_valid():
        client = form.save()
        return redirect("client_detail", pk=client.pk)
    return render(request, "main/client_form.html", {"form": form, "mode": "create"})


@admin_required
def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk)
    form = ClientForm(request.POST or None, instance=client)
    if form.is_valid():
        form.save()
        return redirect("client_detail", pk=client.pk)
    return render(request, "main/client_form.html", {
        "form": form, "mode": "update", "client": client,
    })


@admin_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == "POST":
        client.delete()
        return redirect("client_list")
    return render(request, "main/confirm_delete.html", {"object": client})


class SubscriptionListView(ListView):
    model = Subscription
    template_name = "main/subscription_list.html"
    context_object_name = "subscriptions"
    paginate_by = PAGE_SIZE

    def get_queryset(self):
        qs = Subscription.objects.select_related("client")
        form = SubscriptionSearchForm(self.request.GET)
        q = self.request.GET.get("q", "")
        status = self.request.GET.get("status", "")
        sort = self.request.GET.get("sort", "")
        if q:
            qs = qs.filter(client__name__icontains=q)
        if status:
            qs = qs.filter(status=status)
        if sort == "price":
            qs = qs.order_by("price")
        elif sort == "-price":
            qs = qs.order_by("-price")
        elif sort == "end_date":
            qs = qs.order_by("end_date")
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["form"] = SubscriptionSearchForm(self.request.GET)
        return ctx


@admin_required
def subscription_create(request):
    form = SubscriptionForm(request.POST or None)
    if form.is_valid():
        sub = form.save()
        return redirect("subscription_list")
    return render(request, "main/subscription_form.html", {"form": form, "mode": "create"})


@admin_required
def subscription_update(request, pk):
    sub = get_object_or_404(Subscription, pk=pk)
    form = SubscriptionForm(request.POST or None, instance=sub)
    if form.is_valid():
        form.save()
        return redirect("subscription_list")
    return render(request, "main/subscription_form.html", {
        "form": form, "mode": "update", "subscription": sub,
    })


@admin_required
def subscription_delete(request, pk):
    sub = get_object_or_404(Subscription, pk=pk)
    if request.method == "POST":
        sub.delete()
        return redirect("subscription_list")
    return render(request, "main/confirm_delete.html", {"object": sub})


class WorkoutListView(ListView):
    model = Workout
    template_name = "main/workout_list.html"
    context_object_name = "workouts"
    paginate_by = PAGE_SIZE
    ordering = ["date_time"]

    def get_queryset(self):
        qs = Workout.objects.select_related("trainer").prefetch_related("clients")
        trainer = self.request.GET.get("trainer")
        dt = self.request.GET.get("dt")
        if trainer and trainer.isdigit():
            qs = qs.filter(trainer_id=trainer)
        if dt:
            qs = qs.filter(dt=dt)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["trainers"] = Trainer.objects.all()
        return ctx


def workout_detail(request, pk):
    workout = get_object_or_404(
        Workout.objects.select_related("trainer").prefetch_related("clients"), pk=pk
    )
    return render(request, "main/workout_detail.html", {"workout": workout})


@admin_required
def workout_create(request):
    form = WorkoutForm(request.POST or None)
    if form.is_valid():
        workout = form.save()
        return redirect("workout_list")
    return render(request, "main/workout_form.html", {"form": form, "mode": "create"})


@admin_required
def workout_update(request, pk):
    workout = get_object_or_404(Workout, pk=pk)
    form = WorkoutForm(request.POST or None, instance=workout)
    if form.is_valid():
        form.save()
        return redirect("workout_detail", pk=workout.pk)
    return render(request, "main/workout_form.html", {
        "form": form, "mode": "update", "workout": workout,
    })


@admin_required
def workout_delete(request, pk):
    workout = get_object_or_404(Workout, pk=pk)
    if request.method == "POST":
        workout.delete()
        return redirect("workout_list")
    return render(request, "main/confirm_delete.html", {"object": workout})


@login_required
def workout_enroll(request, pk):
    workout = get_object_or_404(Workout, pk=pk)
    form = WorkoutEnrollForm(request.POST or None, instance=workout)
    if request.method == "POST":
        if form.is_valid():
            try:
                clients = form.cleaned_data["clients"]
                for c in clients:
                    workout.enroll(c)
            except ValueError as e:
                form.add_error("clients", str(e))
            else:
                return redirect("workout_detail", pk=workout.pk)
    return render(request, "main/workout_enroll.html", {
        "form": form, "workout": workout,
    })


def statistics(request):
    total = Workout.objects.count()
    active_subs = Subscription.objects.filter(status="active").count()
    frozen_subs = Subscription.objects.filter(status="frozen").count()
    avg_price = Subscription.objects.aggregate(avg=Avg("price"))
    popular_trainer = (
        Trainer.objects.annotate(cnt=Count("workouts"))
        .filter(cnt__gt=0)
        .order_by("-cnt")
        .first()
    )
    train_per_type = (
        Workout.objects.values("dt").annotate(cnt=Count("id")).order_by("-cnt")
    )
    return render(request, "main/statistics.html", {
        "total_workouts": total,
        "active_subs": active_subs,
        "frozen_subs": frozen_subs,
        "avg_price": avg_price["avg"],
        "popular_trainer": popular_trainer,
        "train_per_type": train_per_type,
    })