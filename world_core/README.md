# Запуск проекта с помощью Докер

## 1. Клонировать репозиторий
git clone https://github.com/zerg959/practice_light_world.git<br>
cd /practice_light_world/world_core

## 2. Создать файл .env на основе шаблона
cp .env.example .env
# Отредактировать .env при необходимости (пароли, SECRET_KEY)

## 3. Собрать и запустить контейнеры
docker-compose up --build

## 4. Применить миграции (если не применились автоматически)
docker-compose exec backend python manage.py migrate

## 5. Создать суперпользователя для админки
docker-compose exec backend python manage.py createsuperuser

## 6. Открыть в браузере
- Админка: http://localhost:8000/admin/
- API документация: http://localhost:8000/api/docs/