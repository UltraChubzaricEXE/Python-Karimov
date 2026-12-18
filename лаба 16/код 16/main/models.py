from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class Client(models.Model):
    """Клиент фитнес-центра."""
    name = models.CharField("Имя", max_length=120)
    email = models.EmailField("Email", unique=True)
    phone = models.CharField("Телефон", max_length=20, blank=True)
    registered_at = models.DateTimeField("Дата регистрации", default=timezone.now)

    class Meta:
        ordering = ["name"]
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self):
        return self.name


class Trainer(models.Model):
    """Тренер."""
    name = models.CharField("Имя", max_length=120)
    specialty = models.CharField("Специализация", max_length=120, blank=True)
    experience_years = models.PositiveIntegerField(
        "Опыт (лет)", default=0,
        validators=[MinValueValidator(0)]
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Тренер"
        verbose_name_plural = "Тренеры"

    def __str__(self):
        return self.name


class Subscription(models.Model):
    """Абонемент клиента. Один клиент может иметь несколько абонементов."""
    STATUS_CHOICES = [
        ("active", "Активен"),
        ("frozen", "Заморожен"),
        ("expired", "Истёк"),
    ]
    client = models.ForeignKey(
        Client, on_delete=models.CASCADE, related_name="subscriptions",
        verbose_name="Клиент"
    )
    type = models.CharField("Тип", max_length=60)
    price = models.DecimalField("Цена", max_digits=10, decimal_places=2,
                                default=0)
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания")
    status = models.CharField("Статус", max_length=20, choices=STATUS_CHOICES,
                              default="active")

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "Абонемент"
        verbose_name_plural = "Абонементы"

    def __str__(self):
        return f"{self.client} — {self.type} ({self.status})"

    @property
    def is_valid(self):
        return self.status == "active" and self.end_date >= timezone.now().date()

    def freeze(self):
        if self.status != "active":
            raise ValueError("Заморозить можно только активный абонемент")
        self.status = "frozen"
        self.save()

    def renew(self, end_date):
        if end_date < timezone.now().date():
            raise ValueError("Дата окончания не может быть в прошлом")
        self.end_date = end_date
        self.status = "active"
        self.save()


class Workout(models.Model):
    """Тренировка клиента у тренера."""
    DTYPE_CHOICES = [
        ("individual", "Индивидуальная"),
        ("group", "Групповая"),
    ]
    trainer = models.ForeignKey(
        Trainer, on_delete=models.CASCADE, related_name="workouts",
        verbose_name="Тренер"
    )
    title = models.CharField("Название", max_length=120)
    dt = models.CharField("Тип", max_length=20, choices=DTYPE_CHOICES,
                          default="group")
    date_time = models.DateTimeField("Дата и время")
    duration_min = models.PositiveIntegerField("Длительность (мин)", default=60)
    max_clients = models.PositiveIntegerField("Максимум клиентов", default=4)
    clients = models.ManyToManyField(
        Client, related_name="workouts", blank=True, verbose_name="Клиенты"
    )

    class Meta:
        ordering = ["date_time"]
        verbose_name = "Тренировка"
        verbose_name_plural = "Тренировки"

    def __str__(self):
        return self.title

    @property
    def places_left(self):
        return self.max_clients - self.clients.count()

    def enroll(self, client):
        if client in self.clients.all():
            raise ValueError("Клиент уже записан на тренировку")
        if self.places_left <= 0:
            raise ValueError("Нет свободных мест")
        self.clients.add(client)