# Django Pizzeria — визуальное обновление 2.1.0

## Исправления

- Согласованный слой `static/css/polish.css` поверх существующего `style.css`: цвета, типографика, сетки, отступы, карточки, формы, таблицы, кабинеты, новости, контакты, вакансии, корзина, демонстрационные страницы.
- Нормальная мобильная навигация с кнопкой «Меню», атрибутами доступности `aria-expanded` и `aria-controls`, закрытием по Escape и ссылке.
- Три адаптивных режима: широкие экраны, планшет, телефон, поддержка уменьшенной анимации, тёмной темы.
- Сохранён исходный `style.css`, включая необходимые по ТЗ псевдоклассы, псевдоэлементы, селекторы, CSS Float/Clear, анимации и сертификат.
- Исправлен порядок `collectstatic` и Django-тестов в deploy-скрипте: больше нет ложного падения тестов из-за отсутствующего статического манифеста.
- Deploy-скрипт больше не выполняет `git restore` серверного `requirements.txt`.

## Границы проверки

Завершены статические проверки CSS, JS, путей и структуры ZIP. Новая версия не была запущена на живой базе PythonAnywhere и не проверялась всеми браузерными действиями. Предыдущие 43 теста проходили на v2.0.1, но не заменяют проверку v2.1.0.

## Обновление Windows и GitHub

В PowerShell распаковать STYLE_PATCH.zip поверх локальной папки `C:\Users\Asus\Documents\Учеба\django-pizzeria-practice-v15` (не на сервере), затем:

```
git status --short
git diff --check
git add static/css/polish.css static/js/site.js templates/base.html scripts/deploy-pythonanywhere.sh VERSION RELEASE_2_1_0.md QA_2_1_0.md CHANGELOG.md
git commit -m "Polish all pizzeria pages and mobile navigation v2.1.0"
git push origin main
```

## Обновление PythonAnywhere

В серверной Bash-консоли:

```
cd /home/savchenkoalexander99/django-pizzeria-practice-v15
git pull --ff-only origin main
bash scripts/deploy-pythonanywhere.sh
```

Если Git сообщает о конфликте серверных `settings.py`/`requirements.txt`, остановиться. Не делать reset/restore этих файлов. После успешного скрипта проверить сайт с телефона и ПК, формы, меню и пути `/`, `/news/`, `/faq/`, `/contacts/`, `/about/`, `/vacancies/`, `/reviews/`, `/promos/`, `/demo/`, `/cart/`.

Для сдачи также нужны результаты HTML-валидации и семантической проверки публичных страниц (сохранить отчёты для преподавателя).
