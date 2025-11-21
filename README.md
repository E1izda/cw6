

Проект — простое REST API блога (тестовое задание).

Функционал:
- Модели: Post, Comment (связь с User)
- Аутентификация: token-auth (DRF Token)
- Эндпоинты: GET/POST/PUT/DELETE для постов, комментарии под постом
- Swagger документация (/swagger/)

Как запустить (локально):

1) Создайте и активируйте виртуальное окружение, установите зависимости:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2) Примените миграции и создайте суперпользователя:

```bash
python manage.py migrate
python manage.py createsuperuser
```

3) Запустите сервер:

```bash
python manage.py runserver
```

4) Документация API доступна по:

- http://127.0.0.1:8000/swagger/

Токен для доступа API можно получить через endpoint:

- POST /api/v1-token-auth/ с полями `username` и `password` — в ответе вернётся `token`.

Примеры эндпоинтов:

- GET /api/v1/posts/ — список постов (пагинация)
- POST /api/v1/posts/ — создать пост (только авторизованные пользователи)
- GET /api/v1/posts/{id}/ — детальная информация
- PUT/DELETE /api/v1/posts/{id}/ — только автор поста
- GET /api/v1/posts/{id}/comments/ — список комментариев
- POST /api/v1/posts/{id}/comments/ — добавить комментарий (только авторизованные пользователи)


Примечания:
- В проекте используется SQLite по умолчанию. Для Postgres замените DATABASES в `deadinside/settings.py`.
- Миграции для приложения `deadhistory` добавлены в `deadhistory/migrations/0001_initial.py`.
