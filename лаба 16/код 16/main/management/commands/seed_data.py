from datetime import date, timedelta
from django.utils import timezone
from django.core.management.base import BaseCommand

from main.models import Client, Trainer, Subscription, Workout

FIRST_NAMES = [
    "Анна", "Иван", "Мария", "Пётр", "Ольга", "Дмитрий", "Елена", "Сергей",
    "Наталья", "Алексей", "Татьяна", "Николай", "Ирина", "Владимир", "Екатерина",
    "Андрей", "Светлана", "Михаил", "Юлия", "Павел", "Виктория", "Артём",
    "Ксения", "Роман", "Алина", "Григорий", "Вероника", "Игорь", "Полина", "Максим",
]
TRAINERS = [
    ("Олег Смирнов", "Силовые тренировки", 8),
    ("Марина Ковалёва", "Пилатес и растяжка", 6),
    ("Денис Волков", "Кроссфит", 5),
    ("Анна Морозова", "Йога", 7),
    ("Виктор Лебедев", "Кардио и ММА", 10),
]


class Command(BaseCommand):
    help = "Заполняет базу тестовыми данными (клиенты, тренеры, абонементы, тренировки)"

    def handle(self, *args, **options):
        # Тренеры
        for name, spec, exp in TRAINERS:
            Trainer.objects.get_or_create(name=name, defaults={
                "specialty": spec, "experience_years": exp,
            })
        # Клиенты + абонементы
        clients = []
        for i, name in enumerate(FIRST_NAMES, start=1):
            email = f"client{i}@mail.ru"
            client, _ = Client.objects.get_or_create(email=email, defaults={
                "name": name, "phone": f"+7 900 000-{i:02d}-{i:02d}",
            })
            clients.append(client)
            status = "active" if i % 3 else "frozen"
            if i % 5 == 0:
                status = "expired"
            Subscription.objects.get_or_create(
                client=client, type="Годовой" if i % 2 else "Месячный",
                defaults={
                    "price": 30000 if i % 2 else 3500,
                    "start_date": date.today() - timedelta(days=i * 5),
                    "end_date": date.today() + timedelta(days=180 if i % 2 else 20),
                    "status": status,
                },
            )
        # Тренеры ссылки
        trainers = list(Trainer.objects.all())
        # Тренировки (минимум 12) на ближайшие дни
        Workout.objects.all().delete()  # чтобы сид был идемпотентным по тренировкам
        base = timezone.now() + timedelta(hours=1)
        titles_ind = ["Персональная тренировка", "Индивидуальный курс", "Личный план", "Разбор техники"]
        titles_gr = ["Групповая кардио", "Кроссфит", "Пилатес", "Функциональный тренинг"]
        created_w = 0
        for t in trainers:
            for d in range(8):
                for slot, dur in [(9, 60), (11, 60), (15, 90)]:
                    if created_w >= 16:
                        break
                    num = t.workouts.count() + 1
                    is_ind = slot == 11
                    title = (titles_ind + titles_gr)[created_w % 8]
                    dt_choice = "individual" if is_ind else "group"
                    workout = Workout.objects.create(
                        trainer=t,
                        title=title,
                        dt=dt_choice,
                        date_time=base + timedelta(days=d, hours=slot - base.hour),
                        duration_min=dur,
                        max_clients=1 if is_ind else 6,
                    )
                    # записываем 1-2 клиентов
                    for c in clients[:2]:
                        if workout.clients.count() < workout.max_clients:
                            try:
                                workout.clients.add(c)
                            except ValueError:
                                pass
                    created_w += 1
        self.stdout.write(self.style.SUCCESS(
            f"Готово: клиентов={Client.objects.count()}, тренеров={Trainer.objects.count()}, "
            f"абонементов={Subscription.objects.count()}, тренировок={Workout.objects.count()}"))