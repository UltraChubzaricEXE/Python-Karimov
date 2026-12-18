const os = require("os");
const path = require("path");
const CFG = process.env.XDG_CONFIG_HOME || path.join(os.homedir(), ".config");
const SKILL = path.join(CFG, "gigatool", "skills", "word");
const H = require(path.join(SKILL, "helpers", "index.cjs"));
const GITHUB = "https://github.com/UltraChubzaricEXE/puthon-labs";

(async () => {
  const doc = H.createDoc({ title: "Лабораторная работа №16" });

  doc.heading("Лабораторная работа №16", 1);
  doc.heading("Разработка веб-приложения на Python с использованием Django", 2);
  doc.paragraph("Вариант 8. Фитнес-центр. Разработано полноценное Django-веб-приложение для управления клиентами, "
    + "тренерами, абонементами и тренировками. Реализованы Django ORM, миграции, CRUD, HTML-шаблоны, формы с валидацией, "
    + "административная панель, поиск, фильтрация, сортировка, пагинация, аутентификация и разграничение доступа, "
    + "а также автоматические тесты.");

  doc.heading("1. Цель работы", 2);
  doc.paragraph("Получить практические навыки разработки веб-приложений на Python с использованием фреймворка Django: "
    + "изучить архитектуру Django, создать project и app, описать модели данных и связи, использовать Django ORM и "
    + "QuerySet, выполнять миграции, настроить Django Admin, создавать представления (Function-Based и Class-Based Views), "
    + "шаблоны и формы, реализовать CRUD, защиту CSRF, поиск/фильтрацию/сортировку/пагинацию, аутентификацию и "
    + "разграничение доступа, а также написать автоматические тесты.");

  doc.heading("2. Постановка индивидуального задания", 2);
  doc.paragraph("Вариант 8 «Фитнес-центр». Предметная область — спортивный клуб. Минимальная модель данных:");
  doc.bullets([
    "Client — клиент (имя, email, телефон, дата регистрации);",
    "Trainer — тренер (имя, специализация, стаж);",
    "Subscription — абонемент (связь Many-to-One с Client: клиент, тип, цена, даты, статус active/frozen/expired);",
    "Workout — тренировка (связь Many-to-One с Trainer и Many-to-Many с Client: название, тип, дата, длительность, максимум клиентов).",
  ]);
  doc.paragraph("Требования: минимум 3 модели, 2 типа связей (ForeignKey и ManyToManyField), не менее 20 тестовых записей, "
    + "CRUD для абонементов и клиентов, поиск, два фильтра, две сортировки, пагинация по 10, статистика, аутентификация "
    + "с ролями «пользователь» (просмотр) и «администратор» (создание/изменение/удаление), минимум 15 автоматических тестов.");

  doc.heading("3. Краткие теоретические сведения", 2);
  doc.paragraph("Django — высокоуровневый Python web framework («batteries included»): встроенные ORM, миграции, шаблоны, "
    + "формы, аутентификация, административная панель, middleware и защита от CSRF. Структура строится из Project "
    + "(конфигурация, settings.py, urls.py) и App (отдельные функциональные компоненты: models, views, tests). "
    + "Архитектурный подход Django — MTV (Model — Template — View), аналог классического MVC. Модель описывается классом "
    + "наследником models.Model и превращается в таблицу БД после миграций (makemigrations + migrate). QuerySet — "
    + "ленивый набор объектов, поддерживающий all(), filter(), exclude(), get(), order_by(), count(), exists(), "
    + "aggregate(), annotate(), а также select_related()/prefetch_related() для борьбы с проблемой N+1.");

  doc.heading("4. Архитектура приложения", 2);
  doc.paragraph("Взаимодействие в приложении строится по схеме Browser → URL → View → ORM → Database:");
  doc.bullets([
    "config/ — конфигурация проекта (settings.py, urls.py, asgi.py, wsgi.py);",
    "main/models.py — модели Client, Trainer, Subscription, Workout со связями;",
    "main/forms.py — ModelForm для CRUD и форма поиска/фильтрации/сортировки;",
    "main/views.py — Function-Based Views (CRUD) и Class-Based Views (ListView для списков);",
    "main/urls.py — маршрутизация;",
    "main/admin.py — настройка административной панели;",
    "main/templates/main/ — base.html и страницы;",
    "main/management/commands/seed_data.py — заполнение тестовыми данными;",
    "main/tests.py — 26 автоматических тестов.",
  ]);

  doc.heading("5. Проектирование базы данных", 2);
  doc.paragraph("Связи сущностей: Client 1:N Subscription (ForeignKey), Trainer 1:N Workout (ForeignKey), "
    + "Client N:M Workout (ManyToManyField).");
  doc.table([
    ["Модель", "Ключевые поля", "Связи"],
    ["Client", "name, email, phone, registered_at", "—"],
    ["Trainer", "name, specialty, experience_years", "—"],
    ["Subscription", "type, price, start_date, end_date, status", "FK → Client"],
    ["Workout", "title, dt, date_time, duration_min, max_clients", "FK → Trainer, M2M → Client"],
  ], { widths: [0.22, 0.48, 0.30] });

  doc.heading("6. Django ORM — обязательные запросы", 2);
  doc.paragraph("В проекте продемонстрированы all(), filter(), exclude(), get(), order_by(), count(), exists(), "
    + "aggregate() (средняя цена абонемента), annotate() (число тренировок у тренера) и работа со связанными объектами. "
    + "Для устранения проблемы N+1 при выводе списков используются select_related('client') и select_related('trainer')"
    + ".prefetch_related('clients').");

  doc.heading("7. Web-интерфейс", 2);
  doc.bullets([
    "/ — главная страница (количество объектов, ссылки, текущий пользователь);",
    "/clients/ — список клиентов с детальной страницей;",
    "/subscriptions/ — список абонементов с поиском (q), фильтрацией по статусу и сортировкой по цене/дате;",
    "/workouts/ — список тренировок с фильтрацией по тренеру и типу;",
    "/workouts/<id>/enroll/ — запись клиента на тренировку с проверкой свободных мест и дублей;",
    "/statistics/ — статистика: всего тренировок, активных/замороженных абонементов, средняя цена, тренер-лидер, тип тренировок.",
  ]);
  doc.paragraph("Создание, изменение и удаление доступны только администратору (HttpResponseForbidden для обычного "
    + "пользователя); просмотр и поиск доступны зарегистрированным пользователям. Все формы используют {% csrf_token %}.");

  doc.heading("8. Административная панель", 2);
  doc.paragraph("Основные модели зарегистрированы в Django Admin. Настроены list_display, search_fields, list_filter, "
    + "сортировка; для Subscription — автодополнение клиента и редактируемый статус, для Workout — filter_horizontal "
    + "по клиентам.");

  doc.heading("9. Тестирование", 2);
  doc.paragraph("Написаны 26 автоматических тестов (Django TestCase): модели (создание клиента, запись на тренировку, "
    + "проверка свободных мест, заморозка/продление абонемента), QuerySet (filter, exclude, order_by, aggregate), "
    + "связи и страницы (главная, списки, детальная, права анонима/пользователя/администратора, поиск, запись на "
    + "тренировку, статистика). Тесты выполняются через python manage.py test — все проходят (26 passed).");

  doc.heading("10. Исходный код", 2);
  doc.paragraph("Полный исходный код проекта размещён в репозитории GitHub в папке «код 16» (папки «источник 16» и "
    + "«отчет» внутри папки «лаба 16»):");
  doc.paragraph(GITHUB);
  doc.paragraph("Запуск: python manage.py migrate, python manage.py seed_data, python manage.py runserver.");

  doc.heading("11. Вывод", 2);
  doc.paragraph("В ходе работы создано полноценное Django-веб-приложение «Фитнес-центр» с четырьмя моделями, связями "
    + "ForeignKey и ManyToMany, CRUD, поиском, фильтрацией, сортировкой, пагинацией, формами с валидацией, "
    + "административной панелью, аутентификацией и разграничением доступа. Освоены Django ORM и QuerySet, работа с "
    + "миграциями, Function-Based и Class-Based Views, шаблоны и защита CSRF. Сравнение с FastAPI и Flask показывает, "
    + "что Django предоставляет наибольший набор готовых механизмов («batteries included») и удобен для комплексных "
    + "веб-приложений с богатым управлением данными, тогда как FastAPI ориентирован на API, а Flask — на минимализм. "
    + "Приложение покрыто 26 автоматическими тестами.");

  await doc.save(path.join(__dirname, "Отчет_ЛР16_Python_вариант8.docx"));
  console.log("saved");
})();