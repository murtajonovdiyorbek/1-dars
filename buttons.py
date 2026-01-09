from telebot.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton


def phone():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    button = KeyboardButton("📱 Telefon raqamni yuborish", request_contact=True)
    markup.add(button)
    return markup


def menu_button():
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    
    btn1 = KeyboardButton("📋 Menyu")
    btn2 = KeyboardButton("🛒 Buyurtma berish")
    btn3 = KeyboardButton("📦 Mening buyurtmalarim")
    btn4 = KeyboardButton("❌ Buyurtmani bekor qilish")
    btn5 = KeyboardButton("👤 Profil")
    btn6 = KeyboardButton("ℹ️ Yordam")
    
    markup.add(btn1, btn2)
    markup.add(btn3, btn4)
    markup.add(btn5, btn6)
    
    return markup


def cancel_button():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    button = KeyboardButton("❌ Bekor qilish")
    markup.add(button)
    return markup


def confirm_buttons():
    markup = InlineKeyboardMarkup(row_width=2)
    
    btn_confirm = InlineKeyboardButton("✅ Tasdiqlash", callback_data="confirm")
    btn_cancel = InlineKeyboardButton("❌ Bekor qilish", callback_data="cancel")
    
    markup.add(btn_confirm, btn_cancel)
    
    return markup


def cancel_order_buttons(orders):
    markup = InlineKeyboardMarkup(row_width=1)
    
    for order in orders:
        order_id, food_name, quantity, food_price = order
        total = quantity * food_price
        
        button_text = f"#{order_id} - {food_name} x{quantity} ({total:,} so'm)"
        button = InlineKeyboardButton(button_text, callback_data=f"cancel_order_{order_id}")
        markup.add(button)
    
    return markup