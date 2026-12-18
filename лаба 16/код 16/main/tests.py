from datetime import date, timedelta

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Client, Trainer, Subscription, Workout


def make_client(name="Иван", email="ivan@mail.ru"):
    return Client.objects.create(name=name, email=email)


def make_trainer(name="Олег"):
    return Trainer.objects.create(name=name, specialty="Силовая", experience_years=5)


def make_workout(trainer, title="Тренировка", dt="group", max_clients=2):
    return Workout.objects.create(
        trainer=trainer, title=title, dt=dt,
        date_time=timezone.now() + timedelta(days=1), max_clients=max_clients,
    )


def make_subs(client, status="active"):
    return Subscription.objects.create(
        client=client, type="Годовой", price=30000,
        start_date=date.today() - timedelta(days=10),
        end_date=date.today() + timedelta(days=100),
        status=status,
    )


class ClientModelTest(TestCase):
    def test_create_client(self):
        c = make_client()
        self.assertEqual(Client.objects.count(), 1)
        self.assertEqual(c.name, "Иван")

    def test_client_str(self):
        c = make_client()
        self.assertEqual(str(c), "Иван")


class WorkoutModelTest(TestCase):
    def setUp(self):
        self.t = make_trainer()
        self.w = make_workout(self.t)

    def test_enroll_client(self):
        c = make_client()
        self.w.enroll(c)
        self.assertIn(c, self.w.clients.all())

    def test_enroll_existing_client_raises(self):
        c = make_client()
        self.w.enroll(c)
        with self.assertRaises(ValueError):
            self.w.enroll(c)

    def test_enroll_no_places(self):
        c1 = make_client("A", "a@a.ru")
        c2 = make_client("B", "b@b.ru")
        c3 = make_client("C", "c@c.ru")
        self.w.enroll(c1)
        self.w.enroll(c2)
        with self.assertRaises(ValueError):
            self.w.enroll(c3)

    def test_places_left(self):
        self.w.enroll(make_client())
        self.assertEqual(self.w.places_left, 1)


class SubscriptionModelTest(TestCase):
    def setUp(self):
        self.c = make_client()
        self.s = make_subs(self.c)

    def test_is_valid_active(self):
        self.assertTrue(self.s.is_valid)

    def test_freeze(self):
        self.s.freeze()
        self.assertEqual(self.s.status, "frozen")
        self.assertFalse(self.s.is_valid)

    def test_freeze_non_active_raises(self):
        s = make_subs(self.c, status="expired")
        with self.assertRaises(ValueError):
            s.freeze()

    def test_renew_past_date_raises(self):
        with self.assertRaises(ValueError):
            self.s.renew(date.today() - timedelta(days=1))


class QuerySetTest(TestCase):
    def setUp(self):
        self.c1 = make_client("Анна", "anna@mail.ru")
        self.c2 = make_client("Иван", "ivan@mail.ru")
        make_subs(self.c1)
        make_subs(self.c2, status="frozen")

    def test_filter_and_count(self):
        self.assertEqual(Subscription.objects.count(), 2)
        self.assertEqual(Subscription.objects.filter(status="active").count(), 1)
        self.assertEqual(Subscription.objects.filter(status="expired").count(), 0)

    def test_exclude(self):
        qs = Subscription.objects.exclude(status="active")
        self.assertEqual(qs.count(), 1)

    def test_order_by(self):
        ids = Subscription.objects.order_by("-price").values_list("id", flat=True)
        self.assertEqual(list(ids), [s.id for s in Subscription.objects.order_by("-price")])

    def test_aggregate_avg(self):
        from django.db.models import Avg
        avg = Subscription.objects.aggregate(a=Avg("price"))
        self.assertEqual(avg["a"], 30000)


class WorkoutRelationTest(TestCase):
    def setUp(self):
        self.t = make_trainer()
        self.w = make_workout(self.t)

    def test_related_manager(self):
        self.w.enroll(make_client(name="К", email="k@k.ru"))
        self.assertEqual(self.t.workouts.first(), self.w)


class PageTest(TestCase):
    def setUp(self):
        self.t = make_trainer()
        self.w = make_workout(self.t)
        self.c = make_client()
        self.w.enroll(self.c)
        self.user = User.objects.create_user("vanya", password="secret123")
        self.admin = User.objects.create_superuser("admin", "admin@a.ru", "admin123")

    def test_index_page(self):
        resp = self.client.get(reverse("index"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Фитнес-центр")

    def test_workout_list_page(self):
        resp = self.client.get(reverse("workout_list"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.w.title)

    def test_workout_detail_no_login(self):
        resp = self.client.get(reverse("workout_detail", args=[self.w.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_client_detail_requires_login(self):
        resp = self.client.get(reverse("client_detail", args=[self.c.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login/", resp.url)

    def test_client_detail_login_user(self):
        self.client.login(username="vanya", password="secret123")
        resp = self.client.get(reverse("client_detail", args=[self.c.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_create_requires_admin_anonymous(self):
        resp = self.client.get(reverse("client_create"))
        self.assertEqual(resp.status_code, 302)

    def test_create_forbidden_for_user(self):
        self.client.login(username="vanya", password="secret123")
        resp = self.client.get(reverse("client_create"))
        self.assertEqual(resp.status_code, 403)

    def test_admin_can_create_client(self):
        self.client.login(username="admin", password="admin123")
        resp = self.client.get(reverse("client_create"))
        self.assertEqual(resp.status_code, 200)

    def test_search_subscription(self):
        resp = self.client.get(reverse("subscription_list"), {"q": "Иван"})
        self.assertEqual(resp.status_code, 200)

    def test_checkout_enroll_dup(self):
        self.client.login(username="admin", password="admin123")
        before = self.w.clients.count()
        self.w.clients.remove(self.c)
        resp = self.client.post(
            reverse("workout_enroll", args=[self.w.pk]),
            {"clients": [self.c.pk]},
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.w.clients.count(), before)

    def test_statistics_page(self):
        resp = self.client.get(reverse("statistics"))
        self.assertEqual(resp.status_code, 200)