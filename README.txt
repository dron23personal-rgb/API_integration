# Описание
Сервис периодически запрашивает данные о погоде с OpenWeatherMap, сохраняет их в PostgreSQL и ведёт лог ошибок.

# Требования
- Docker и Docker Compose
- API-ключ OpenWeatherMap (можно получить на https://openweathermap.org/api)

#Запуск и тестирование

# После скачивания репозитория создать файл с переменными окружения из примера
cp .env.example .env

# Отредактировать .env, указать API-ключ OpenWeatherMap, при необходимости настроить другие параметры

# Запустить контейнеры
docker-compose up -d

# Проверить логи приложения
docker-compose logs -f app

# Подключиться к БД внутри контейнера
docker exec -it weather_db psql -U postgres -d weatherdb

# Выполнить SQL-запрос
SELECT
    r.id AS request_id,
    r.timestamp AS request_time,
    r.city,
    res.status_code,
    res.content->'main'->'temp' AS temperature,
    res.content->'weather'->0->'description' AS weather_description,
    res.created_at AS response_time
FROM requests r
LEFT JOIN responses res ON r.id = res.request_id
ORDER BY r.timestamp DESC;

# Для остановки сервиса
docker-compose down

# Все ошибки подключения к API, таймауты и проблемы с базой данных записываются в файл logs/errors.log на хосте (папка монтируется в контейнер)