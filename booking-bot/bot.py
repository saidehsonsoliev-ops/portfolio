"""Демо-бот записи клиентов для малого бизнеса (aiogram 3).
Запуск: BOT_TOKEN=... OWNER_ID=<id владельца> py bot.py
Настройка под клиента — только блок CONFIG."""
import asyncio, os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (Message, ReplyKeyboardMarkup, KeyboardButton,
                           ReplyKeyboardRemove)

CONFIG = {
    "name": "Студия «Лотос»",
    "hello": "Здравствуйте! Я помогу записаться и отвечу на вопросы.",
    "services": ["Маникюр — 1 500 ₽", "Педикюр — 2 000 ₽", "Окрашивание — от 3 500 ₽"],
    "address": "Санкт-Петербург, Невский пр., 100. Ежедневно 10:00–21:00.",
    "faq": {
        "Цены": "Маникюр — 1 500 ₽, педикюр — 2 000 ₽, окрашивание — от 3 500 ₽.",
        "Адрес": "Санкт-Петербург, Невский пр., 100. Ежедневно 10:00–21:00.",
        "Как отменить запись": "Напишите нам за 3 часа до визита, и мы перенесём запись.",
    },
}

class Book(StatesGroup):
    service = State()
    when = State()
    contact = State()

def kb(rows):
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=t) for t in r] for r in rows],
                               resize_keyboard=True)

MAIN = kb([["Записаться"], *[[k] for k in CONFIG["faq"]]])
dp = Dispatcher(storage=MemoryStorage())

@dp.message(CommandStart())
async def start(m: Message, state: FSMContext):
    await state.clear()
    await m.answer(f"{CONFIG['name']}\n{CONFIG['hello']}", reply_markup=MAIN)

@dp.message(F.text == "Записаться")
async def book(m: Message, state: FSMContext):
    await state.set_state(Book.service)
    await m.answer("Выберите услугу:", reply_markup=kb([[s] for s in CONFIG["services"]]))

@dp.message(Book.service)
async def b_service(m: Message, state: FSMContext):
    await state.update_data(service=m.text)
    await state.set_state(Book.when)
    await m.answer("Напишите удобные дату и время, например: завтра 15:00.",
                   reply_markup=ReplyKeyboardRemove())

@dp.message(Book.when)
async def b_when(m: Message, state: FSMContext):
    await state.update_data(when=m.text)
    await state.set_state(Book.contact)
    await m.answer("Как к вам обращаться и какой телефон?")

@dp.message(Book.contact)
async def b_contact(m: Message, state: FSMContext, bot: Bot):
    d = await state.get_data()
    await state.clear()
    text = (f"Новая запись\nУслуга: {d['service']}\nКогда: {d['when']}\n"
            f"Клиент: {m.text}\nTelegram: @{m.from_user.username or m.from_user.id}")
    owner = os.environ.get("OWNER_ID")
    if owner:
        await bot.send_message(int(owner), text)
    await m.answer("Спасибо! Заявка принята, мы свяжемся с вами для подтверждения.",
                   reply_markup=MAIN)

@dp.message(F.text.in_(list(CONFIG["faq"])))
async def faq(m: Message):
    await m.answer(CONFIG["faq"][m.text])

@dp.message()
async def fallback(m: Message):
    await m.answer("Выберите пункт в меню или нажмите «Записаться».", reply_markup=MAIN)

async def main():
    await dp.start_polling(Bot(os.environ["BOT_TOKEN"]))

if __name__ == "__main__":
    asyncio.run(main())
