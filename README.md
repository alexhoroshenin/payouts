# Payouts API

REST-сервис для управления заявками на выплату средств.

## Требования
- Python 3.12+
- PostgreSQL
- Redis
- Docker


# Оптимальный вариант деплоя с помощью gitlab-ci и docker
В gitlab-ci настроены этапы: сборка образа, запуск тестов, деплой и запуск миграций
Настроен запуск контейнеров gunicorn, celery примерно так
docker rm -f pauyouts_backend
docker run -d
--name pauyouts_backend
--network host
--restart always
$IMAGE_NAME
gunicorn config.wsgi:application -b 0.0.0.0:8000 --workers 4


# Быстрый старт локально с помощью docker-compose
Установите docker
Выполните команду docker-compose up -d

## Остановка локально запущенного приложения
docker-compose down