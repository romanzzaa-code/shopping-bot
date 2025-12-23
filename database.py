import aiosqlite

# Имя файла базы данных
DB_NAME = 'shopping_list.db'

async def create_table():
    # Создаем соединение с базой данных
    async with aiosqlite.connect(DB_NAME) as db:
        # Создаем таблицу, если она еще не существует
        # id - уникальный номер задачи
        # user_id - ID пользователя в Telegram (чтобы у каждого был свой список)
        # item - текст покупки/задачи
        await db.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                item TEXT
            )
        ''')
        await db.commit()

async def add_task(user_id, item_text):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('INSERT INTO tasks (user_id, item) VALUES (?, ?)', (user_id, item_text))
        await db.commit()

async def get_tasks(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        # Выбираем все задачи конкретного пользователя
        async with db.execute('SELECT id, item FROM tasks WHERE user_id = ?', (user_id,)) as cursor:
            return await cursor.fetchall()

async def delete_task(task_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
        await db.commit()