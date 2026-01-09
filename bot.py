from telebot import TeleBot
from telebot.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton
from telebot.states import State, StatesGroup
from telebot.custom_filters import StateFilter
from telebot.storage import StateMemoryStorage
from buttons import phone, menu_button, cancel_button, confirm_buttons
from database import *

TOKEN = "8305266443:AAGSZ3k_amJ4J-n-xztBmVYv4ev9S6DF_vQ"
storage = StateMemoryStorage()
bot = TeleBot(TOKEN, state_storage=storage)
bot.add_custom_filter(StateFilter(bot))

class OrderState(StatesGroup):
    register_name = State()
    register_phone = State()
    select_food = State()
    enter_quantity = State()
    confirm_order = State()

@bot.message_handler(commands=['start'], chat_types=['private'])
def start(message: Message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if bot.set_state(chat_id, OrderState.register_name, user_id):
        bot.send_message(chat_id, "Assalomu aleykum! ☺️\nIsmingizni kiriting 👇🏻")

@bot.message_handler(state=OrderState.register_name)   
def register_name(message: Message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    with bot.retrieve_data(chat_id, user_id) as data:
        data['register_name'] = message.text
        
    bot.set_state(chat_id, OrderState.register_phone, user_id)
    bot.send_message(chat_id, "Telefon raqamingizni kiriting 📱", reply_markup=phone())

@bot.message_handler(state=OrderState.register_phone, content_types=['contact'])
def register_phone(message: Message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    
    with bot.retrieve_data(chat_id, user_id) as data:
        add_user(user_id, data['register_name'], message.contact.phone_number)
        
    bot.delete_state(user_id, chat_id)
    bot.send_message(chat_id, "Ro'yxatdan o'tdingiz! ✅", reply_markup=menu_button())

@bot.message_handler(func=lambda m: m.text == "📋 Menyu")
def show_menu(message: Message):
    foods = get_foods()
    text = "🍽 Bizning menyumiz:\n"
    for food in foods:
        text += f"{food[1]} - {food[2]} so'm\n"
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "🛒 Buyurtma berish")
def start_order(message: Message):
    foods = get_foods()
    markup = ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    
    for food in foods:
        markup.add(KeyboardButton(food[1]))
    markup.add(KeyboardButton("❌ Bekor qilish"))
    
    bot.set_state(message.chat.id, OrderState.select_food, message.from_user.id)
    bot.send_message(message.chat.id, "Taom tanlang 🍕:", reply_markup=markup)

@bot.message_handler(state=OrderState.select_food)
def select_food(message: Message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    if message.text == "❌ Bekor qilish":
        bot.delete_state(user_id, chat_id)
        bot.send_message(chat_id, "Bekor qilindi.", reply_markup=menu_button())
        return

    with bot.retrieve_data(chat_id, user_id) as data:
        data['select_food'] = message.text
        
    bot.set_state(chat_id, OrderState.enter_quantity, user_id)
    bot.send_message(chat_id, "Miqdorni kiriting 🔢:", reply_markup=cancel_button())

@bot.message_handler(state=OrderState.enter_quantity)
def enter_quantity(message: Message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if message.text == "❌ Bekor qilish":
        bot.delete_state(user_id, chat_id)
        bot.send_message(chat_id, "Bekor qilindi.", reply_markup=menu_button())
        return

    quantity = int(message.text)
    with bot.retrieve_data(chat_id, user_id) as data:
        data['enter_quantity'] = quantity
        food_name = data['select_food']
        foods = get_foods()
        food_id, food_price = 0, 0
        for i in foods:
            if i[1] == food_name:
                food_id, food_price = i[0], i[2]
                break
            
        data['food_id'] = food_id
        data['food_price'] = food_price
        total = food_price * quantity
        text = f"📝 Buyurtma:\n{food_name}\n{quantity} ta\n{food_price} so'm\n Jami: {total} so'm\n\nTasdiqlaysizmi?"
        
        bot.set_state(chat_id, OrderState.confirm_order, user_id)
        bot.send_message(chat_id, text,  reply_markup=confirm_buttons())

@bot.callback_query_handler(state=OrderState.confirm_order, func=lambda call: True)
def confirm_order(call: CallbackQuery):
    chat_id = call.message.chat.id
    user_id = call.from_user.id
    
    if call.data == "confirm":
        with bot.retrieve_data(user_id, chat_id) as data:
            add_order(user_id, data['food_id'], data['enter_quantity'], "pending")
        bot.edit_message_text("✅ Buyurtma qabul qilindi!", chat_id, call.message.message_id)
        bot.delete_state(user_id, chat_id)
        bot.send_message(chat_id, "Asosiy menyu:", reply_markup=menu_button())
        
    elif call.data == "cancel":
        bot.edit_message_text("❌ Bekor qilindi.", chat_id, call.message.message_id)
        bot.delete_state(user_id, chat_id)
        bot.send_message(chat_id, "Asosiy menyu:", reply_markup=menu_button())

@bot.message_handler(func=lambda m: m.text == "📦 Mening buyurtmalarim")
def my_orders(message: Message):
    orders = get_user_orders(message.from_user.id)
    
    text = "📦 Buyurtmalaringiz:\n\n"
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "❌ Buyurtmani bekor qilish")
def cancel_order_menu(message: Message):
    orders = get_active_orders(message.from_user.id)


@bot.message_handler(func=lambda m: m.text == "👤 Profil")
def profile(message: Message):
    info = get_user_info(message.from_user.id)
    if info:
        text = f"👤 Profil:\n📝 {info[0]}\n📱 {info[1]}\n📦 Buyurtmalar: {count_user_orders(message.from_user.id)}"
        bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda m: m.text == "ℹ️ Yordam")
def help_msg(message: Message):
    text = "ℹ️ Yordam:\n\n📋 Menyu - Taomlar\n🛒 Buyurtma - Yangi buyurtma\n📦 Buyurtmalar - Buyurtmalarim\n❌ Bekor - Buyurtmani bekor qilish\n👤 Profil - Ma'lumotlar\n"
    bot.send_message(message.chat.id, text)

if __name__ == "__main__":
    create_tables()
    bot.infinity_polling()