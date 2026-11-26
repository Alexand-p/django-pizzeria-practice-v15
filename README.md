# Django Pizzeria — вариант 15

Учебный проект пиццерии на Django. Реализованы каталог и карточки пицц, новости, FAQ, контакты сотрудников, отзывы, промокоды, вакансии, корзина и демонстрационное оформление заказа. Отдельная страница `/demo/` содержит учебные примеры HTML, CSS и JavaScript из контрольной работы.

## Технологии

- Python 3.10+
- Django 5.0.6
- SQLite локально; PostgreSQL при наличии `DATABASE_URL`
- WhiteNoise для статических файлов
- Собственные CSS и JavaScript без Bootstrap и CSS-фреймворков

## Локальный запуск

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

Откройте `http://127.0.0.1:8000/`.

## Проверка проекта

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test pizzeria
python manage.py collectstatic --noinput
```

## Размещение на PythonAnywhere

**Важно:** после `git push` с локального компьютера PythonAnywhere не получает файлы автоматически. Сначала на сервере нужно выполнить `git pull`; только после этого Bash-скрипт появится в каталоге `scripts/`.

Для полного обновления после получения коммита можно использовать подготовленный Bash-скрипт `scripts/deploy-pythonanywhere.sh`. Он сохраняет резервную копию базы и настроек, подтягивает `main`, устанавливает зависимости, проверяет Django, применяет миграции, запускает тесты, собирает статику и обновляет WSGI. Перед запуском проверьте значения путей в начале скрипта.

1. Сделайте резервную копию `db.sqlite3`, `pizza_project/settings.py` и `.env`, если он используется.
2. В Bash-консоли PythonAnywhere перейдите в каталог репозитория:

```bash
cd /home/savchenkoalexander99/django-pizzeria-practice-v15
```

3. Обновите код:

```bash
git fetch origin
git pull --ff-only origin main
ls -l scripts/deploy-pythonanywhere.sh
```

4. Запустите deploy-скрипт из корня репозитория:

```bash
bash scripts/deploy-pythonanywhere.sh
```

Если скрипт сообщает `No such file or directory`, значит сервер не получил коммит с `scripts/deploy-pythonanywhere.sh`: повторите `git pull --ff-only origin main` и проверьте `ls -l scripts/`.

5. Установите зависимости вручную только если вы не используете deploy-скрипт и примените миграции:

```bash
source venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py collectstatic --noinput
```

6. Вкладка **Web** в панели PythonAnywhere → **Reload**. Проверяйте сайт после перезагрузки.

Команда `seed_data` нужна для демонстрационного каталога, но не обязательна, если в базе уже есть записи. Новые страницы и контент контрольной работы добавляются миграцией `0004_site_completion`; миграция `0006_staff_photos` назначает добавленные фотографии сотрудникам.

## Демонстрационные маршруты

- `/` — главная и баннерная карусель
- `/pizzas/` — каталог
- `/news/` — 7+ статей из базы данных
- `/faq/` — вопросы и словарь из базы данных
- `/contacts/` — сотрудники и контакты из базы данных
- `/reviews/` — отзывы
- `/promos/` — активные и архивные промокоды
- `/vacancies/` — вакансии
- `/cart/` и `/checkout/` — корзина и демонстрационное оформление заказа
- `/about/` — история, видео, аудио и сертификат
- `/demo/` — HTML/CSS/JS демонстрации, матрица и вариант 15
- `/admin/` — управление контентом

## Важно

Это учебный сайт. Оплата не подключена, демонстрационные контакты используют домен `.example`, а данные сотрудников и партнёров не являются реальными. Не вводите настоящие платёжные реквизиты.
