# Gym Membership Monitoring

Веб-приложение для мониторинга абонементов спортивного зала, учета
посещений и работы с личными кабинетами клиентов.

## Возможности

- регистрация, вход и выход пользователей;
- автоматическое создание профиля пользователя;
- редактирование имени, фамилии, электронной почты и телефона;
- загрузка изображения профиля с проверкой формата и размера;
- личный кабинет с данными активного абонемента;
- учет срока действия и остатка посещений;
- история посещений клиента;
- уведомления о скором окончании абонемента и малом остатке посещений;
- фильтрация абонементов по статусам `active`, `expired` и `frozen`;
- административный CRUD для типов абонементов, абонементов и посещений;
- автоматическое уменьшение остатка посещений после регистрации визита;
- разграничение доступа между клиентом и администратором;
- стандартная административная панель Django.

## Технологии

- Python 3.14;
- Django 6;
- PostgreSQL;
- Django ORM;
- Django Templates;
- Bootstrap 5;
- WhiteNoise;
- Gunicorn.

Для быстрого локального запуска без `DATABASE_URL` автоматически используется
SQLite. Основной СУБД проекта остается PostgreSQL.

## Структура

```text
webapp/
├── accounts/       # пользователи, профили, регистрация и личный кабинет
├── memberships/    # типы абонементов и выданные абонементы
├── visits/         # регистрация и история посещений
├── notifications/  # уведомления пользователей
├── config/         # настройки и маршрутизация Django
├── media/          # загруженные пользователями файлы
├── static/         # CSS и статические файлы
├── templates/      # общие шаблоны
├── manage.py
└── requirements.txt
```

## Локальный запуск

Команды выполняются из каталога `webapp`.

### 1. Виртуальное окружение

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux и macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Установка зависимостей

```powershell
python -m pip install -r requirements.txt
```

### 3. Переменные окружения

Создайте `.env` на основе `.env.example`:

```dotenv
SECRET_KEY=replace-with-a-long-random-secret-key
DEBUG=True
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/gym_monitoring
ALLOWED_HOSTS=127.0.0.1,localhost
```

Для запуска с SQLite строку `DATABASE_URL` можно удалить или оставить пустой.

### 4. Подготовка базы данных

```powershell
python manage.py makemigrations
python manage.py migrate
```

### 5. Создание администратора

```powershell
python manage.py createsuperuser
```

Суперпользователь имеет доступ ко всем административным страницам приложения.
Обычному пользователю административную роль также можно назначить через поле
`role` его профиля.

### 5.1. Учетные данные

В текущей локальной базе SQLite есть пользователь:

| Логин | Роль | Пароль |
|---|---|---|
| `Cheh0nte` | `client` | пароль был задан при регистрации; в базе Django хранится только хеш |

Пароль пользователя нельзя посмотреть в открытом виде. Если нужно войти под этим
пользователем, пароль можно сбросить из каталога `webapp`:

```powershell
python manage.py changepassword Cheh0nte
```

В автотестах дополнительно создаются временные пользователи:

| Логин | Пароль | Назначение |
|---|---|---|
| `client` | `strong-pass-123` | проверка клиентского доступа |
| `administrator` | `strong-pass-123` | проверка административных действий |
| `new-client` | `Safe-password-891` | проверка регистрации |

Эти пользователи создаются только в тестовой базе во время команды
`python manage.py test` и не появляются автоматически в рабочей базе.

### 6. Запуск

```powershell
python manage.py runserver
```

Приложение будет доступно по адресу
[http://127.0.0.1:8000/](http://127.0.0.1:8000/).

## Основные маршруты

| Адрес | Назначение |
|---|---|
| `/` | Главная страница |
| `/register/` | Регистрация |
| `/login/` | Вход |
| `/dashboard/` | Личный кабинет |
| `/profile/edit/` | Редактирование профиля и загрузка аватара |
| `/memberships/` | Абонементы пользователя или общий список для администратора |
| `/memberships/types/` | Управление типами абонементов |
| `/visits/` | История посещений |
| `/visits/new/` | Регистрация посещения администратором |
| `/notifications/` | Уведомления пользователя |
| `/admin/` | Django Admin |

## Роли и доступ

- `client` видит только собственные абонементы, посещения и уведомления;
- `trainer` является отдельной ролью профиля без административных прав;
- `admin` управляет типами абонементов, абонементами и посещениями;
- пользователь с флагом Django `is_staff` также считается администратором
  приложения.

При регистрации посещения система проверяет, что абонемент активен, его срок
не истек и остаток посещений больше нуля. После визита остаток уменьшается на
единицу. При нулевом остатке абонемент получает статус `expired`.

## Уведомления

Система создает непрочитанное уведомление, когда:

- до окончания активного абонемента осталось не более трех дней;
- у пользователя осталось не более двух посещений.

Повторное одинаковое непрочитанное уведомление не создается. На странице
уведомлений его можно отметить как прочитанное.

## Изображение профиля

Авторизованный пользователь может загрузить аватар на странице
`/profile/edit/`. Поддерживаются изображения JPEG, PNG, WebP и GIF размером
не более 5 МБ. Загруженные файлы сохраняются в `media/avatars/`.

При запуске через Docker каталог media подключен к постоянному volume
`media_data`, поэтому изображения сохраняются при пересоздании контейнера.

## Тесты

```powershell
python manage.py test
```

Тесты проверяют создание профиля, изоляцию клиентских данных, регистрацию
посещений, уменьшение остатка, завершение абонемента и создание уведомлений.

## Запуск через Docker

Docker Compose запускает Django и PostgreSQL 16 в отдельных контейнерах.
Миграции применяются автоматически перед запуском сервера.

Сборка и запуск:

```powershell
docker compose up --build
```

Создание суперпользователя:

```powershell
docker compose exec web python manage.py createsuperuser
```

Запуск тестов:

```powershell
docker compose exec web python manage.py test
```

После запуска доступны:

- приложение: [http://127.0.0.1:8000/](http://127.0.0.1:8000/);
- Django Admin: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/).

Остановить контейнеры:

```powershell
docker compose down
```

Данные PostgreSQL сохраняются в Docker volume `postgres_data`. Для удаления
контейнеров вместе с данными базы используется `docker compose down -v`.

## Развертывание на Render

1. Создайте PostgreSQL Database в Render.
2. Создайте Web Service и укажите каталог `webapp` как `Root Directory`.
3. Добавьте переменные `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL` и
   `ALLOWED_HOSTS`.
4. Используйте команду сборки:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
```

5. Используйте команду запуска:

```bash
gunicorn config.wsgi:application
```

## Deployment on Render

The Django entry point is located in the `webapp` directory:

- `manage.py`: `webapp/manage.py`;
- WSGI module: `config.wsgi:application`;
- dependencies: `webapp/requirements.txt`.

Render setup:

1. Create a PostgreSQL database on Render.
2. Create a Web Service from the GitHub repository:
   `https://github.com/Avar1tia/gym-membership-monitoring`.
3. Use the repository root as the service root directory.
4. Set the Build Command:

```bash
./build.sh
```

5. Set the Start Command:

```bash
cd webapp && gunicorn config.wsgi:application
```

Environment variables:

```env
SECRET_KEY=replace-with-a-long-random-production-secret-key
DEBUG=False
DATABASE_URL=postgresql://...
ALLOWED_HOSTS=your-service-name.onrender.com
CSRF_TRUSTED_ORIGINS=https://your-service-name.onrender.com
```

`DATABASE_URL` should be copied from the Render PostgreSQL database connection
settings. The build script installs dependencies, collects static files and
applies migrations automatically.
