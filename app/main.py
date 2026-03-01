import os
import time
import logging
import requests
import psycopg2
from psycopg2.extras import Json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    filename='/app/logs/errors.log',
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME', 'weatherdb')
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'postgres')
API_KEY = os.getenv('OWM_API_KEY')
CITY = os.getenv('CITY', 'London')
INTERVAL = int(os.getenv('INTERVAL_MINUTES', 5)) * 60

API_URL = f'http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric'

def get_db_connection():

    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )
        return conn
    except psycopg2.Error as e:
        logging.error(f"Database connection error: {e}")
        raise

def save_request(city):

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO requests (timestamp, city) VALUES (%s, %s) RETURNING id;",
        (datetime.now(), city)
    )
    request_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return request_id

def save_response(request_id, status_code, content):

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO responses (request_id, status_code, content, created_at) VALUES (%s, %s, %s, %s);",
        (request_id, status_code, Json(content), datetime.now())
    )
    conn.commit()
    cur.close()
    conn.close()

def fetch_weather():

    try:
        response = requests.get(API_URL, timeout=10)
        return response.status_code, response.json() if response.content else {}
    except requests.exceptions.RequestException as e:
        logging.error(f"API request failed: {e}")
        return None, None

def main():
    print(f"Запуск weather poller для города: {CITY}")
    while True:
        print(f"Опрос в {datetime.now()}")
        try:
            req_id = save_request(CITY)
            status_code, data = fetch_weather()
            if status_code is not None:
                save_response(req_id, status_code, data)
                print(f"Ответ сохранён, статус: {status_code}")
            else:
                print("Ошибка получения данных (залогировано)")
        except Exception as e:
            logging.error(f"Неожиданная ошибка в главном цикле: {e}")
            print(f"Ошибка: {e}, подробности в логах")
        time.sleep(INTERVAL)

if __name__ == '__main__':
    main()