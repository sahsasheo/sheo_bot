#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

from yookassa import Configuration, Payment
import uuid

# Настройки YooKassa
Configuration.account_id = '1180105'
Configuration.secret_key = 'твой_live_ключ'


# Токен бота
TOKEN = "6406233333:AAETIOsWeglIhSV2EaKCDsNZPHIkRN5cKzI"

# Ссылки на оплату (замени на реальные после создания в YooKassa)
PAYMENT_MONTHLY = "https://yookassa.ru/payment/monthly_link"  # Замени!
PAYMENT_YEARLY = "https://yookassa.ru/payment/yearly_link"    # Замени!

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Приветственное сообщение"""
    keyboard = [
        [InlineKeyboardButton("🔥 Купить", callback_data='buy')],
        [InlineKeyboardButton("ℹ️ О подписке", callback_data='about'),
         InlineKeyboardButton("💬 Поддержка", callback_data='support')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = (
        "👋 *Добро пожаловать!*\n\n"
        "*Шэо-праздники* — эксклюзивная подписка на современные материалы "
        "о развитии отношений и личности.\n\n"
        "📚 *Что вы получите:*\n"
        "• Полные тексты постов из серии \"Шэо-праздники\"\n"
        "• Доступ в закрытую группу для обсуждений\n"
        "• Прямая связь с автором Сашей Ивановым\n\n"
        "💎 *Тарифы:*\n"
	"🟢 Месячная подписка — 1,690₽\n"
	"🟢 Годовая подписка — 16,900₽ _(экономия 3,380₽)_"

    )
    
    await update.message.reply_text(
        text,
        parse_mode='Markdown',
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    
    if query.data == 'buy':
        keyboard = [
            [InlineKeyboardButton("💳 Оплатить 1,690₽ (месяц)", url=PAYMENT_MONTHLY)],
            [InlineKeyboardButton("💳 Оплатить 16,900₽ (год)", url=PAYMENT_YEARLY)],
            [InlineKeyboardButton("⬅️ Назад", callback_data='back')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = (
            "💳 *Выберите тариф:*\n\n"

	    "1️⃣ *Месячная подписка — 1,690₽*\n"
            "   → Доступ на 30 дней\n\n"
            "2️⃣ *Годовая подписка — 15,6,900₽*\n"
            "   → Доступ на 365 дней\n"
            "   → Экономия 3,380₽\n\n"
            "После оплаты вы получите ссылку для входа в закрытую группу на email."
        )
        
        await query.edit_message_text(
            text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    
    elif query.data == 'about':
        keyboard = [[InlineKeyboardButton("⬅️ Назад", callback_data='back')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = (
            "📖 *Подробнее о подписке \"Шэо-праздники\"*\n\n"
            "Шэо (Школа экологии отношений) — современный подход к построению "
            "здоровых и свободных отношений.\n\n"
            "✅ *Что входит в подписку:*\n"
            "• Эксклюзивные тексты о развитии отношений\n"
            "• Закрытая группа для обсуждений\n"
            "• Поддержка от создателя школы\n"
            "• Архив всех материалов\n\n"
            "*Автор:* Саша Иванов\n"
            "*Telegram:* @sasheo\n"
            "*Канал:* @sasheo"
        )
        
        await query.edit_message_text(
            text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    
    elif query.data == 'support':
        keyboard = [[InlineKeyboardButton("⬅️ Назад", callback_data='back')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = (
            "💬 *Техподдержка*\n\n"
            "Если у вас возникли вопросы:\n"
            "📧 Email: proero@gmail.com\n"
            "💬 Telegram: @sasheo\n\n"
            "Или напишите прямо сюда — мы ответим в течение 24 часов."
        )
        
        await query.edit_message_text(
            text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )
    
    elif query.data == 'back':
        keyboard = [
            [InlineKeyboardButton("🔥 Купить", callback_data='buy')],
            [InlineKeyboardButton("ℹ️ О подписке", callback_data='about'),
             InlineKeyboardButton("💬 Поддержка", callback_data='support')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        text = (
            "👋 *Добро пожаловать!*\n\n"
            "*Шэо-праздники* — эксклюзивная подписка на современные материалы "
            "о развитии отношений и личности.\n\n"
            "📚 *Что вы получите:*\n"
            "• Полные тексты постов из серии \"Шэо-праздники\"\n"
            "• Доступ в закрытую группу для обсуждений\n"
            "• Прямая связь с автором Сашей Ивановым\n\n"
            "💎 *Тарифы:*\n"
            "🟢 Месячная подписка — 1,690₽\n"
            "🟢 Годовая подписка — 16,900₽ _(экономия 3,000₽)_"
        )
        
        await query.edit_message_text(
            text,
            parse_mode='Markdown',
            reply_markup=reply_markup
        )

def main():
    """Запуск бота"""
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    print("Бот запущен!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


@app.route('/create-payment')
def create_payment():
    # Создаём платёж
    payment = Payment.create({
        "amount": {
            "value": "100.00",
            "currency": "RUB"
        },
        "confirmation": {
            "type": "redirect",
            "return_url": "http://твой-домен.com/payment-success"
        },
        "capture": True,
        "description": "Курс ШЭО",
        "receipt": {
            "customer": {
                "email": "client@example.com"
            },
            "items": [{
                "description": "Курс ШЭО",
                "quantity": "1.00",
                "amount": {
                    "value": "100.00",
                    "currency": "RUB"
                },
                "vat_code": 1,
                "payment_subject": "service",
                "payment_mode": "full_payment"
            }]
        }
    }, uuid.uuid4())
    
    # Перенаправляем на оплату
    return redirect(payment.confirmation.confirmation_url)

@app.route('/payment-success')
def payment_success():
    return "<h1>Спасибо за оплату!</h1><p>Скоро с вами свяжемся</p>"

if __name__ == '__main__':
    main()
