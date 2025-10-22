#!/usr/bin/env python3
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import random
import string
import sys

def generate_promo_code(length=8):
    """Генерирует случайный промокод"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=length))

def add_promo_code(code, discount_percent, duration_days):
    """Добавляет промокод в Google Sheets"""
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name('/home/sasha/sheo_bot/credentials.json', scope)
    client = gspread.authorize(creds)
    
    sheet = client.open('Шэо-подписчики').worksheet('Промокоды')
    
    # Добавляем строку: Код | Скидка% | Дней | Действует до | Макс использований | Текущие использования
    sheet.append_row([code, discount_percent, duration_days, "", "", 0])
    
    print(f"✅ Промокод {code} добавлен!")
    print(f"   Скидка: {discount_percent}%")
    print(f"   Длительность: {duration_days} дней")

if __name__ == '__main__':
    if len(sys.argv) == 3:
        # Использование: python3 promo_generator.py 10 45
        discount = int(sys.argv[1])
        days = int(sys.argv[2])
        code = generate_promo_code()
        add_promo_code(code, discount, days)
    elif len(sys.argv) == 4:
        # Использование: python3 promo_generator.py MYCODE 10 45
        code = sys.argv[1].upper()
        discount = int(sys.argv[2])
        days = int(sys.argv[3])
        add_promo_code(code, discount, days)
    else:
        print("Использование:")
        print("  python3 promo_generator.py <скидка%> <дней>")
        print("  python3 promo_generator.py <код> <скидка%> <дней>")
        print("\nПримеры:")
        print("  python3 promo_generator.py 10 45       # Случайный код, 10% скидка, 45 дней")
        print("  python3 promo_generator.py SALE20 20 60  # Код SALE20, 20% скидка, 60 дней")
