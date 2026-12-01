import asyncio
import logging
import os
import random
import sqlite3
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = {int(x) for x in os.getenv("ADMIN_IDS", "1581076393").split(",") if x.strip()}
ADMIN_START_CREDITS = int(os.getenv("ADMIN_START_CREDITS", "100"))
DB_PATH = os.getenv("DB_PATH", "ton_empire.db")

if not TOKEN:
    raise RuntimeError("Set BOT_TOKEN in the hosting environment.")

logging.basicConfig(level=logging.INFO)
bot = Bot(TOKEN)
dp = Dispatcher()

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY, balance INTEGER NOT NULL DEFAULT 0
    )""")
    return conn

def ensure_user(user_id: int):
    with db() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO users(user_id, balance) VALUES (?, ?)",
            (user_id, ADMIN_START_CREDITS if user_id in ADMIN_IDS else 0)
        )

def balance(user_id: int) -> int:
    ensure_user(user_id)
    with db() as conn:
        row = conn.execute("SELECT balance FROM users WHERE user_id=?", (user_id,)).fetchone()
        return int(row[0]) if row else 0

def change_balance(user_id: int, amount: int):
    ensure_user(user_id)
    with db() as conn:
        conn.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (amount, user_id))

def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎁 Кейсы", callback_data="cases")],
        [InlineKeyboardButton(text="💰 Баланс", callback_data="balance"),
         InlineKeyboardButton(text="👤 Профиль", callback_data="profile")],
        [InlineKeyboardButton(text="ℹ️ Правила", callback_data="rules")]
    ])

@dp.message(Command("start"))
async def start(message: Message):
    ensure_user(message.from_user.id)
    await message.answer(
        "👑 TON EMPIRE\n\nДобро пожаловать!\n"
        "Это демо-версия с виртуальными кредитами. Реальные TON не принимаются и не выплачиваются.",
        reply_markup=menu()
    )

@dp.message(Command("balance"))
async def cmd_balance(message: Message):
    await message.answer(f"💰 Твой демо-баланс: {balance(message.from_user.id)} кредитов.")

@dp.message(Command("credit"))
async def credit(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return await message.answer("Команда доступна только администратору.")
    parts = (message.text or "").split()
    if len(parts) != 3:
        return await message.answer("Формат: /credit USER_ID AMOUNT")
    try:
        uid, amount = int(parts[1]), int(parts[2])
        if amount <= 0:
            raise ValueError
    except ValueError:
        return await message.answer("Укажи корректные ID и положительное число.")
    change_balance(uid, amount)
    await message.answer(f"Начислено {amount} демо-кредитов пользователю {uid}.")

@dp.callback_query(F.data == "balance")
async def cb_balance(call):
    await call.message.answer(f"💰 Демо-баланс: {balance(call.from_user.id)} кредитов.")
    await call.answer()

@dp.callback_query(F.data == "profile")
async def cb_profile(call):
    await call.message.answer(f"👤 ID: {call.from_user.id}\nБаланс: {balance(call.from_user.id)} демо-кредитов.")
    await call.answer()

@dp.callback_query(F.data == "rules")
async def cb_rules(call):
    await call.message.answer(
        "📜 Правила демо-версии:\n"
        "• Используются только виртуальные кредиты.\n"
        "• У кредитов нет денежной стоимости.\n"
        "• Пополнение TON и вывод средств отключены."
    )
    await call.answer()

@dp.callback_query(F.data == "cases")
async def cb_cases(call):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🥉 Bronze — 10", callback_data="open:bronze:10")],
        [InlineKeyboardButton(text="🥇 Gold — 25", callback_data="open:gold:25")],
        [InlineKeyboardButton(text="💎 Diamond — 50", callback_data="open:diamond:50")]
    ])
    await call.message.answer("Выбери демо-кейс:", reply_markup=kb)
    await call.answer()

@dp.callback_query(F.data.startswith("open:"))
async def open_case(call):
    _, case_name, cost_text = call.data.split(":")
    cost = int(cost_text)
    uid = call.from_user.id
    current = balance(uid)
    if current < cost:
        await call.answer("Недостаточно демо-кредитов.", show_alert=True)
        return
    change_balance(uid, -cost)
    prize = random.choice([0, cost // 2, cost, cost * 2, cost * 3])
    change_balance(uid, prize)
    await call.message.answer(
        f"🎁 Кейс {case_name.title()} открыт!\n"
        f"Результат: +{prize} демо-кредитов.\n"
        f"Новый баланс: {balance(uid)}"
    )
    await call.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
