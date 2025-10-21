from flask import Flask, redirect, request, render_template, url_for, render_template_string
from yookassa import Configuration, Payment
import stripe
import uuid
import requests
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

app = Flask(__name__)
app.config['DEBUG'] = True

# Настройки YooKassa
Configuration.account_id = os.getenv('YOOKASSA_SHOP_ID')
Configuration.secret_key = os.getenv('YOOKASSA_SECRET_KEY')

# Настройки Stripe
stripe.api_key = os.getenv('STRIPE_SECRET_KEY')

BASE_URL = 'https://sheo.ru'

def check_promo_code(promo_code, payment_type):
    """Проверяет промокод через Google Sheets"""
    if not promo_code or promo_code.strip() == "":
        return {
            "valid": False,
            "discount_percent": 0,
            "duration_days": 30 if payment_type == "month" else 365,
            "promo_code": ""
        }

    try:
        # Подключаемся к Google Sheets
        import gspread
        from oauth2client.service_account import ServiceAccountCredentials

        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name('/home/sasha/sheo_bot/credentials.json', scope)
        client = gspread.authorize(creds)

        # Открываем таблицу с промокодами
        sheet = client.open('Шэо-подписчики').worksheet('Промокоды')

        # Ищем промокод
        promo_code_upper = promo_code.strip().upper()
        cell = sheet.find(promo_code_upper)

        if cell:
            row = sheet.row_values(cell.row)
            # A=Promo Code, B=Discount%, C=Duration Days, D=Valid Until, E=Max Uses, F=Current Uses

            discount = int(row[1]) if len(row) > 1 else 0
            duration = int(row[2]) if len(row) > 2 else 30

            return {
                "valid": True,
                "discount_percent": discount,
                "duration_days": duration,
                "promo_code": promo_code_upper
            }
        else:
            # Промокод не найден
            return {
                "valid": False,
                "discount_percent": 0,
                "duration_days": 30 if payment_type == "month" else 365,
                "promo_code": ""
            }

    except Exception as e:
        print(f"Error checking promo code: {e}")
        return {
            "valid": False,
            "discount_percent": 0,
            "duration_days": 30 if payment_type == "month" else 365,
            "promo_code": ""
        }

@app.route('/')
def index():
    return "Шэо-праздники API работает! 🎉"

# YooKassa - месяц
@app.route('/checkout/month')
def checkout_month():
    return render_template('checkout_month.html')

@app.route('/payment/yookassa/month', methods=['POST'])
def payment_yookassa_month():
    email = request.form.get('email')
    promo_code = request.form.get('promo_code', '').strip()

    # Проверяем промокод
    promo_result = check_promo_code(promo_code, 'month')

    # Цена всегда одинаковая
    price = 1690

    # Создаем платеж в ЮKassa
    payment = Payment.create({
        "amount": {
            "value": str(price),
            "currency": "RUB"
        },
        "confirmation": {
            "type": "redirect",
            "return_url": "https://sheo.ru/sheoholidays/"
        },
        "capture": True,
        "description": "Месячная подписка Шэо-праздники",
        "receipt": {
            "customer": {
                "email": email
            },
            "items": [{
                "description": "Подписка Шэо-праздники",
                "quantity": "1.00",
                "amount": {
                    "value": str(price),
                    "currency": "RUB"
                },
                "vat_code": 1,
                "payment_subject": "service",
                "payment_mode": "full_payment"
            }]
        },
        "metadata": {
            "email": email,
            "promo_code": promo_result['promo_code'],
            "duration_days": promo_result['duration_days']
        }
    }, uuid.uuid4())

    return redirect(payment.confirmation.confirmation_url)

# YooKassa - год
@app.route('/checkout/year')
def checkout_year():
    return render_template('checkout_year.html')

@app.route('/payment/yookassa/year', methods=['POST'])
def payment_yookassa_year():
    email = request.form.get('email')
    promo_code = request.form.get('promo_code', '').strip()

    # Проверяем промокод
    promo_result = check_promo_code(promo_code, 'year')

    # Цена всегда одинаковая
    price = 16900

    # Создаем платеж в ЮKassa
    payment = Payment.create({
        "amount": {
            "value": str(price),
            "currency": "RUB"
        },
        "confirmation": {
            "type": "redirect",
            "return_url": "https://sheo.ru/sheoholidays/"
        },
        "capture": True,
        "description": "Годовая подписка Шэо-праздники",
        "receipt": {
            "customer": {
                "email": email
            },
            "items": [{
                "description": "Подписка Шэо-праздники (год)",
                "quantity": "1.00",
                "amount": {
                    "value": str(price),
                    "currency": "RUB"
                },
                "vat_code": 1,
                "payment_subject": "service",
                "payment_mode": "full_payment"
            }]
        },
        "metadata": {
            "email": email,
            "promo_code": promo_result['promo_code'],
            "duration_days": promo_result['duration_days']
        }
    }, uuid.uuid4())

    return redirect(payment.confirmation.confirmation_url)

# Stripe - месяц
@app.route('/payment/stripe/month')
def payment_stripe_month():
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'usd',
                'product_data': {'name': 'Шэо-праздники (1 месяц)'},
                'unit_amount': 1990,
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url=f"{BASE_URL}/payment-success",
        cancel_url=f"{BASE_URL}/sheoholidays",
    )
    return redirect(session.url)

# Stripe - год
@app.route('/payment/stripe/year')
def payment_stripe_year():
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'usd',
                'product_data': {'name': 'Шэо-праздники (1 год)'},
                'unit_amount': 19900,
            },
            'quantity': 1,
        }],
        mode='payment',
        success_url=f"{BASE_URL}/payment-success",
        cancel_url=f"{BASE_URL}/sheoholidays",
    )
    return redirect(session.url)

@app.route('/payment-success')
def payment_success():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Спасибо!</title>
        <style>
            body { font-family: Arial; text-align: center; padding: 50px; background: #f5f5f5; }
            .container { background: white; padding: 40px; border-radius: 10px; max-width: 600px; margin: 0 auto; }
            h1 { color: #4CAF50; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>✅ Спасибо за оплату!</h1>
            <p>Ссылка на закрытую группу придёт на email.</p>
            <p><a href="https://sheo.ru">← Вернуться на главную</a></p>
        </div>
    </body>
    </html>
    """
    return render_template_string(html)

# ТЕСТОВЫЙ платёж 100₽
@app.route('/checkout/test')
def checkout_test():
    return render_template('checkout_test.html')

@app.route('/payment/test', methods=['POST'])
def payment_test():
    email = request.form.get('email')
    promo_code = request.form.get('promo_code', '').strip()

    # Проверяем промокод
    promo_result = check_promo_code(promo_code, 'month')

    # Цена всегда одинаковая
    amount = "100.00"

    # URL для возврата после оплаты
    return_url = url_for('payment_success', _external=True)

    # Длительность подписки
    duration_days = promo_result['duration_days']

    # Создаем платеж в ЮKassa
    payment = Payment.create({
        "amount": {
            "value": amount,
            "currency": "RUB"
        },
        "capture": True,
        "confirmation": {
            "type": "redirect",
            "return_url": return_url
        },
        "description": f"Оплата подписки на {duration_days} дней",
        "receipt": {
            "customer": {
                "email": email
            },
            "items": [{
                "description": f"Подписка Шэо-праздники на {duration_days} дней",
                "quantity": "1",
                "amount": {
                    "value": amount,
                    "currency": "RUB"
                },
                "vat_code": 1,
                "payment_subject": "service",
                "payment_mode": "full_payment"
            }]
        },
        "metadata": {
            "email": email,
            "duration_days": promo_result['duration_days'],
            "promo_code": promo_result['promo_code'] if promo_result['promo_code'] else "",
            "test_payment": True
        }
    }, uuid.uuid4())

    return redirect(payment.confirmation.confirmation_url)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081, debug=True)
