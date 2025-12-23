import asyncio
import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.utils.keyboard import InlineKeyboardBuilder # Инструмент для сборки кнопок
import database as db

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)

dp = Dispatcher()

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(f"Привет, {message.from_user.first_name}! Я твой список покупок.")

# Вспомогательная функция для формирования клавиатуры с покупками
async def get_shopping_list_keyboard(user_id):
    # 1. Получаем задачи из базы
    tasks = await db.get_tasks(user_id)
    
    # 2. Создаем строителя кнопок
    builder = InlineKeyboardBuilder()
    
    # 3. Проходимся по каждой задаче и создаем кнопку
    for task_id, item_text in tasks:
        # text - то, что видит пользователь
        # callback_data - то, что получит бот при нажатии (del_ID)
        builder.button(text=f"❌ {item_text}", callback_data=f"del_{task_id}")
    
    # 4. Выстраиваем кнопки в 1 столбец (adjust(1))
    builder.adjust(1)
    
    return builder.as_markup()

@dp.message()
async def add_item(message: types.Message):
    user_id = message.from_user.id
    text = message.text
    
    if not text or text.startswith('/'):
        return

    # 1. Разделяем текст на список строк
    # split('\n') превращает "Хлеб\nМасло" в ["Хлеб", "Масло"]
    items = text.split('\n')
    
    # 2. Проходимся по каждой строке и добавляем в базу
    for item in items:
        # .strip() удаляет лишние пробелы по краям (например "  Хлеб  " станет "Хлеб")
        clean_item = item.strip()
        
        # Проверяем, что строка не пустая (чтобы не добавлять пустые кнопки)
        if clean_item:
            await db.add_task(user_id, clean_item)
    
    # 3. Обновляем клавиатуру только один раз, когда всё добавили
    keyboard = await get_shopping_list_keyboard(user_id)
    
    await message.answer("Список обновлен!", reply_markup=keyboard)

# F - это магический фильтр Aiogram, мы его импортировали в начале
@dp.callback_query(F.data.startswith("del_"))
async def callbacks_del(callback: types.CallbackQuery):
    # 1. Получаем ID задачи из callback_data (строка вида "del_5")
    # split('_') разбивает строку на ["del", "5"], мы берем второй элемент [1]
    task_id = int(callback.data.split("_")[1])

    # 2. Удаляем из базы данных
    await db.delete_task(task_id)

    # 3. Чтобы обновить список, нам снова нужно сформировать клавиатуру
    user_id = callback.from_user.id
    keyboard = await get_shopping_list_keyboard(user_id)

    # 4. Редактируем сообщение, на котором была нажата кнопка
    # Мы не шлем новое сообщение, мы меняем старое! Это выглядит профессионально.
    try:
        await callback.message.edit_text("Ваш список:", reply_markup=keyboard)
    except Exception:
        # Если задач не осталось, можно написать "Список пуст"
        await callback.message.edit_text("Список пуст! Добавьте что-нибудь новое.")

    # 5. Обязательно отвечаем серверу Telegram, что мы обработали нажатие
    # Иначе кнопка будет продолжать "грузиться"
    await callback.answer("Удалено!")

async def main():
    await db.create_table()
    bot = Bot(token=TOKEN)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот выключен")
