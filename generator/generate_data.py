import mysql.connector          
import time
import random
from datetime import datetime, timedelta

def connect_to_database():
    DB_CONFIG = {
        'host': 'fitness_mysql',
        'user': 'fitness_user',
        'password': 'fitness_password',
        'database': 'fitness_db',
        'autocommit': True
    }
    
    try:
        print("Connecting to database")
        connection = mysql.connector.connect(**DB_CONFIG)
        print("Connected to database")
        return connection
    except mysql.connector.Error as e:
        print(f"Error connecting to database: {e}")
        return None
    except Exception as e:
        print(f"Unknown Error: {e}")
        return None

def insert_fitness_data(connection, username, steps, heartbeat, calories, record_date, record_hour):
    try:
        cursor = connection.cursor()
        query = "INSERT INTO fitness_data (username, steps, heartbeat, calories, record_date, record_hour) VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.execute(query, (username, steps, heartbeat, calories, record_date, record_hour))
        cursor.close()
        
        print(f"[{record_date.strftime('%Y-%m-%d')} {record_hour:02d}:00] 📊 {username} | шаги: {steps} | пульс: {heartbeat} | калории: {calories}")
        return True
        
    except mysql.connector.Error as e:
        print(f"Inserting values error: {e}")
        return False
    except Exception as e:
        print(f"Unknown error while inserting: {e}")
        return False

def generate_realistic_fitness_values(current_hour, is_weekend):
    """Генерация реалистичных значений фитнеса"""
    
    # Определяем тип активности в зависимости от времени суток и дня недели
    if is_weekend:
        # Выходные - минимальная активность
        if 9 <= current_hour <= 11:  # Утро в выходные
            activity_type = "weekend_morning"
        elif 12 <= current_hour <= 18:  # День в выходные
            activity_type = "weekend_day"
        elif 19 <= current_hour <= 22:  # Вечер в выходные
            activity_type = "weekend_evening"
        else:  # Ночь
            activity_type = "night"
    else:
        # Будни - разная активность в разное время
        if 6 <= current_hour <= 9:  # Утренний поход на работу
            activity_type = "commute_morning"
        elif 10 <= current_hour <= 17:  # Рабочее время
            activity_type = "work_time"
        elif 18 <= current_hour <= 20:  # Вечерний поход с работы
            activity_type = "commute_evening"
        else:  # Ночь
            activity_type = "night"
    
    # Генерация шагов
    if activity_type == "night":
        steps = 0  # Ночью шагов нет
    elif activity_type == "weekend_day":
        steps = random.randint(50, 300)
    elif activity_type == "weekend_morning" or activity_type == "weekend_evening":
        steps = random.randint(100, 500)
    elif activity_type == "commute_morning" or activity_type == "commute_evening":
        steps = random.randint(1000, 2500)
    elif activity_type == "work_time":
        steps = random.randint(500, 1200)
    else:
        steps = 0
    
    # Генерация пульса
    if activity_type == "night":
        heartbeat = random.randint(45, 65)
    elif activity_type == "weekend_day":
        heartbeat = random.randint(55, 75)
    elif activity_type == "commute_morning" or activity_type == "commute_evening":
        heartbeat = random.randint(90, 130)
    elif activity_type == "work_time":
        heartbeat = random.randint(70, 100)
    else:
        heartbeat = random.randint(60, 80)
    
    # Генерация калорий
    calories_from_steps = steps * 0.05
    calories_from_heartbeat = (heartbeat - 60) * 1.2
    
    if activity_type == "night":
        calories = int(calories_from_steps * 0.1 + calories_from_heartbeat * 0.1)
    elif activity_type == "weekend_day":
        calories = int(calories_from_steps * 0.4 + calories_from_heartbeat * 0.4)
    elif activity_type == "commute_morning" or activity_type == "commute_evening":
        calories = int(calories_from_steps * 1.2 + calories_from_heartbeat * 1.2)
    elif activity_type == "work_time":
        calories = int(calories_from_steps * 0.8 + calories_from_heartbeat * 0.8)
    else:
        calories = int(calories_from_steps * 0.5 + calories_from_heartbeat * 0.5)
    
    calories = max(0, calories)
    
    return steps, heartbeat, calories

def main():
    print("Starting SEQUENTIAL generator from 2026-01-01")
    print("Press Ctrl + C for exit")
    print("-" * 50)
    
    print("Waiting 30 seconds for MySQL to be fully ready...")
    time.sleep(30)
    
    connection = connect_to_database()
    if not connection:
        print("No connection to database, ending process")
        return False
    
    USERS = ['Kirill', 'Gru', 'Eric', 'Daniel', 'Denis']
    START_DATE = datetime(2026, 1, 1)  # Начальная дата
    END_DATE = datetime(2026, 12, 31)   # Конечная дата
    
    try:
        print("Generation started - SEQUENTIAL DATA GENERATION!")
        print("-" * 50)
        
        current_date = START_DATE
        user_index = 0
        
        while current_date <= END_DATE:
            # Для текущего пользователя генерируем данные для всех 24 часов дня
            username = USERS[user_index]
            
            print(f"\nGenerating data for {username} on {current_date.strftime('%Y-%m-%d')}")
            
            for hour in range(24):
                # Определяем тип дня (будни/выходные)
                is_weekend = current_date.weekday() in [5, 6]
                
                steps, heartbeat, calories = generate_realistic_fitness_values(hour, is_weekend)
                
                if not insert_fitness_data(connection, username, steps, heartbeat, calories, current_date.date(), hour):
                    print(f"Failed to insert data for {username} at hour {hour}")
                
                # Ждем 1 секунду между вставками
                time.sleep(1)
            
            # Переходим к следующему пользователю
            user_index = (user_index + 1) % len(USERS)
            
            # Переходим к следующей дате
            current_date += timedelta(days=1)
            
    except KeyboardInterrupt:
        print("\nGeneration stopped by user")
        return True
    except Exception as e:
        print(f"Error in code: {e}")
        return False
    finally:
        if connection and connection.is_connected():
            connection.close()
            print("Database connection is closed")

if __name__ == "__main__":
    main()