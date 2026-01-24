import mysql.connector          
import time
import random
from datetime import datetime, timedelta
from collections import defaultdict

# Хранилище для отслеживания уже использованных комбинаций
used_combinations = defaultdict(set)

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

def load_existing_combinations(connection):
    #крч загружаем существующие комбинации
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT username, record_date, record_hour FROM fitness_data")
        rows = cursor.fetchall()
        cursor.close()
        
        for username, record_date, record_hour in rows:
            used_combinations[username].add((record_date, record_hour))
        
        total_combinations = sum(len(combos) for combos in used_combinations.values())
        print(f"Loaded {total_combinations} existing combinations from database")
        return True
    except Exception as e:
        print(f"Error loading existing combinations: {e}")
        return False
    
def generate_random_datetime():
    #Генерируем дату и час
    current_year = datetime.now().year
    
    # Генерируем случайную дату в текущем году
    random_month = random.randint(1, 12)
    random_day = random.randint(1, 28)  # Чтобы избежать проблем с февраля
    record_date = datetime(current_year, random_month, random_day).date()
    record_hour = random.randint(0, 23)  # Час от 0 до 23
    
    return record_date, record_hour

def is_combination_used(username, record_date, record_hour):#проверяем использовалась ли комбинация
    return (record_date, record_hour) in used_combinations[username]

def mark_combination_as_used(username, record_date, record_hour):#помечаем комбинацию как использованную
    used_combinations[username].add((record_date, record_hour))

def generate_realistic_fitness_values(record_hour, is_weekend):#генерируем шаги, сердецебииение и калории
    
    # Определяем тип активности в зависимости от времени суток и дня недели
    if is_weekend:
        # Выходные - минимальная активность
        if 9 <= record_hour <= 11:  # Утро в выходные
            activity_type = "weekend_morning"
        elif 12 <= record_hour <= 18:  # День в выходные
            activity_type = "weekend_day"
        elif 19 <= record_hour <= 22:  # Вечер в выходные
            activity_type = "weekend_evening"
        else:  # Ночь
            activity_type = "night"
    else:
        # Будни - разная активность в разное время
        if 6 <= record_hour <= 9:  # Утренний поход на работу
            activity_type = "commute_morning"
        elif 10 <= record_hour <= 17:  # Рабочее время
            activity_type = "work_time"
        elif 18 <= record_hour <= 20:  # Вечерний поход с работы
            activity_type = "commute_evening"
        else:  # Ночь
            activity_type = "night"
    
    # Генерация шагов
    if activity_type == "night":
        steps = 0 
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

def generate_unique_combination():
    #Генерим уникальные комбинации [пользователь,дата,час]
    USERS = ['Kirill', 'Gru', 'Eric', 'Daniel', 'Denis']
    
    max_attempts = 1000
    for _ in range(max_attempts):
        username = random.choice(USERS)
        record_date, record_hour = generate_random_datetime()
        
        # Проверяем, выходной ли это день
        is_weekend = record_date.weekday() in [5, 6]
        
        if not is_combination_used(username, record_date, record_hour):
            mark_combination_as_used(username, record_date, record_hour)
            return username, record_date, record_hour, is_weekend
    
    print("Сould not genereate unique combination after a lot of attepts")
    return None, None, None, None

def main():
    print("Starting generator")
    print("Press Ctrl + C for exit")
    print("-" * 50)
    
    print("Waiting 30 seconds for MySQL to be fully ready...")
    time.sleep(30)
    
    connection = connect_to_database()
    if not connection:
        print("No connection to database, ending process")
        return False
    
    # Загружаем существующие комбинации
    load_existing_combinations(connection)
    
    try:
        print("Generation started")
        print("-" * 50)
        
        #Бесконечный цикл генерации данных
        while True:
            username, record_date, record_hour, is_weekend = generate_unique_combination()# Функция генерирует уникальную комбинацию [дата, час]

            if username is None: # Происходит если не удалось создать уникальную комбинацию
                print("Could not generate unique combination, waiting...")
                time.sleep(5)
                continue
            
            steps, heartbeat, calories = generate_realistic_fitness_values(record_hour, is_weekend)#генерим шаги, сердцебиение и каллории
            
            #Вставляем данные в бд
            if not insert_fitness_data(connection, username, steps, heartbeat, calories, record_date, record_hour):
                print(f"Failed to insert data for {username}")
            
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nGeneration stopped by user")
        return True
    except Exception as e:
        print(f"Error in code: {e}")
        return False
    finally:
        if connection and connection.is_connected(): #закрываем соединение с бд при завершении работы
            connection.close()
            print("Database connection is closed")

if __name__ == "__main__":
    main()