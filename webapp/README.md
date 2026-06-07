# Gym Membership Monitoring

Django-приложение для учета клиентов спортивного зала, абонементов,
посещений и уведомлений.

## Стек

- Python 3.14
- Django 6
- PostgreSQL
- Django Templates
- Bootstrap 5
- Django Admin

## Локальный запуск

Команды выполняются из каталога `webapp`.

### 1. Создание виртуального окружения

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Для Linux и macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Установка зависимостей

```powershell
python -m pip install -r requirements.txt
```

### 3. Настройка окружения

Создайте `.env` на основе `.env.example` и укажите подключение к PostgreSQL:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret-key
DEBUG=True
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/gym_monitoring
ALLOWED_HOSTS=127.0.0.1,localhost
```

Если `DATABASE_URL` не задан, для первого локального запуска используется
SQLite. Рабочая и производственная конфигурации рассчитаны на PostgreSQL.

### 4. Создание и применение миграций

```powershell
python manage.py makemigrations
python manage.py migrate
```

### 5. Создание администратора

```powershell
python manage.py createsuperuser
```

После запуска административная панель доступна по адресу
`http://127.0.0.1:8000/admin/`.

### 6. Запуск сервера

```powershell
python manage.py runserver
```

Приложение будет доступно по адресу `http://127.0.0.1:8000/`.

## Основные маршруты

- `/` — главная страница;
- `/register/` — регистрация;
- `/login/` — вход;
- `/dashboard/` — личный кабинет;
- `/memberships/` — абонементы;
- `/visits/` — история посещений;
- `/notifications/` — уведомления;
- `/admin/` — Django Admin.

## Развертывание на Render

Для Render задаются переменные `SECRET_KEY`, `DEBUG=False`,
`DATABASE_URL` и `ALLOWED_HOSTS`. Команда сборки:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

Команда запуска:

```bash
gunicorn config.wsgi:application
```
