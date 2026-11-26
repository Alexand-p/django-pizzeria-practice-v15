# Матрица выполнения контрольной работы

Статус `ГОТОВО` означает, что пункт реализован в исходниках проекта. Для окончательного подтверждения хостинга требуется проверить развернутую версию после применения миграций.

| Раздел | Требование | Статус | Где проверять |
|---|---|---|---|
| Задание 1 | Главная: логотип, несколько баннеров, каталог, последняя статья, партнёры с логотипами и ссылками | ГОТОВО | `/` |
| Задание 1 | О компании: описание, логотип, история, реквизиты, сертификат, видео и аудио | ГОТОВО | `/about/` |
| Задание 1 | Новости: 7+ статей в БД, заголовок, краткое содержание, изображение, полная статья | ГОТОВО | `/news/` |
| Задание 1 | FAQ/словарь в БД с датой и раскрывающимся ответом | ГОТОВО | `/faq/` |
| Задание 1 | Контакты сотрудников в БД, изображения, обязанности, телефоны и email | ГОТОВО | `/contacts/`; `static/images/staff-*.png` |
| Дополнение v2.0.1 | Фотографии команды и шеф-поваров, переданные пользователем, включены в архив и используются на страницах | ГОТОВО | `/contacts/`, `/about/`; `static/images/*original.png` |
| Задание 1 | Политика конфиденциальности | ГОТОВО | `/privacy/` |
| Задание 1 | Вакансии из БД | ГОТОВО | `/vacancies/` |
| Задание 1 | Отзывы из БД, логин автора, оценка, дата, форма публикации | ГОТОВО | `/reviews/` |
| Задание 1 | Активные и архивные промокоды из БД | ГОТОВО | `/promos/` |
| Задание 1 | Микроданные, метаданные, favicon, семантическая структура и JSON-LD | ГОТОВО | `templates/base.html` |
| Задание 1 | Семантическое выделение, листинги, сокращения, определения, цитаты, даты, четверостишие | ГОТОВО | `/demo/` |
| Задание 1 | Ссылки, download, якоря, фигуры, списки, горизонтальная/вертикальная навигация | ГОТОВО | `/demo/`, `base.html` |
| Задание 1 | Таблица с заголовками, цифровыми/текстовыми данными, объединениями и `headers` | ГОТОВО | `/demo/#table-demo` |
| Задание 1 | Формы, разные input, select, controls, HTML5-валидация | ГОТОВО | `/demo/#forms-demo` |
| Задание 1 | iframe, изображения, video и audio | ГОТОВО | `/demo/`, `/about/` |
| Задание 1 | Базовый шаблон Django | ГОТОВО | `templates/base.html` |
| Задание 1 | Доп. задание: карточка товара, корзина, изменение количества, удаление и оформление | ГОТОВО | `/pizzas/`, `/cart/`, `/checkout/` |
| Задание 2 | CSS selectors: elements, attributes, classes, combinations | ГОТОВО | `static/css/style.css` |
| Задание 2 | Link states, focus, nth/first/last, form states, quotes | ГОТОВО | `static/css/style.css` |
| Задание 2 | Pseudo-elements, first-letter, before/after, Unicode list markers, selection | ГОТОВО | `static/css/style.css` |
| Задание 2 | Web font, локальный `@font-face`, fallback fonts, font family | ГОТОВО | `base.html`, `style.css`, `static/fonts/` |
| Задание 2 | Media queries for width and height | ГОТОВО | `static/css/style.css` |
| Задание 2 | Cursor states, spacing, transform text, indent, line-height, small caps, word/letter spacing, wrapping | ГОТОВО | `static/css/style.css` |
| Задание 2 | Background, Grid catalog, round partner logos, kerning, banner animation/transform | ГОТОВО | `/`, `style.css` |
| Задание 2 | Positioned latest article, sticky navigation | ГОТОВО | `/`, `base.html`, `style.css` |
| Задание 2 | Logo transform, certificate image border, background, gradient, z-index | ГОТОВО | `/about/`, `style.css` |
| Задание 2 | News summary overflow/ellipsis and multi-column article | ГОТОВО | `/news/`, article detail |
| Задание 2 | Flexbox staff cards; float/clear vacancies | ГОТОВО | `/contacts/`, `/vacancies/` |
| Задание 2 | Form typography and pseudo-classes; styled tables | ГОТОВО | `/reviews/`, `/demo/`, `style.css` |
| Задание 3 | Site interactivity | ГОТОВО | `static/js/site.js` |
| Задание 3 | Multiple linked banners, admin interval, pause without page focus | ГОТОВО | `/`, `site.js` |
| Задание 3 | Scroll animation for multiple images | ГОТОВО | `.reveal` elements |
| Задание 3 | Card volume/tilt hover effect | ГОТОВО | `.tilt-card`, `site.js` |
| Задание 3 | Text size, text/background colors controlled by form | ГОТОВО | `/demo/#appearance` |
| Задание 3 | Promo code validation and price calculation | ГОТОВО | `/promos/`, `/cart/` |
| Задание 3 | Birthday, age, weekday and underage alert | ГОТОВО | `/demo/` |
| Задание 3 *** | Persistent one-hour countdown | ГОТОВО | All pages |
| Задание 3 | Random square matrix and transpose | ГОТОВО | `/demo/#matrix-demo` |
| Задание 3 | Parity colouring on cell click | ГОТОВО | `/demo/#matrix-demo` |
| Задание 3 *** | Maximum selected cells, no horizontal neighbours, add row/column | ГОТОВО | `/demo/#matrix-demo` |
| Задание 3 | Prototype inheritance and class/extends, getters/setters, method decorator | ГОТОВО | `/demo/#oop-demo` |
| Задание 3 | Associative object and variant 15: latest date | ГОТОВО | `/demo/#variant-demo` |

## Validation evidence

Automated project checks are recorded in `VALIDATION_REPORT.md`. HTML conformance should additionally be checked against the W3C Nu HTML Checker using the deployed public URL; browser rendering and server-side validation are separate from static source checks.
