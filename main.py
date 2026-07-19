import json
import os
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, InlineQueryResultArticle, InputTextMessageContent
import asyncio

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
OWNER_ID = 8942983035

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

DB_FILE = "db.json"

def load_db():
    if not os.path.exists(DB_FILE):
        return {"allowed": [OWNER_ID], "msg": None}
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f)

def is_allowed(user_id):
    db = load_db()
    return user_id in db["allowed"]

user_sessions = {}

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    await message.answer(".")

@dp.message(F.text.regexp(r'^/yes\d+$'))
async def cmd_yes(message: types.Message):
    if message.from_user.id != OWNER_ID:
        return
    uid = int(message.text[4:])
    db = load_db()
    if uid not in db["allowed"]:
        db["allowed"].append(uid)
        save_db(db)
    await message.answer(".")

@dp.message(F.text.regexp(r'^/no\d+$'))
async def cmd_no(message: types.Message):
    if message.from_user.id != OWNER_ID:
        return
    uid = int(message.text[3:])
    db = load_db()
    if uid in db["allowed"] and uid != OWNER_ID:
        db["allowed"].remove(uid)
        save_db(db)
    await message.answer(".")

@dp.message(Command("s"))
async def cmd_s(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    user_sessions[message.from_user.id] = {
        "ids": [],
        "type": "alert",
        "text": None,
        "fignya": "ㅤ",
        "soo": "ㅤ",
        "inline": "ㅤ",
    }
    await message.answer(".")

@dp.message(Command("id"))
async def cmd_id(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    uid = message.from_user.id
    if uid not in user_sessions:
        await message.answer(".")
        return
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.answer(".")
        return
    try:
        target_id = int(parts[1].strip())
        user_sessions[uid]["ids"].append(target_id)
        await message.answer(".")
    except:
        await message.answer(".")

@dp.message(Command("eid"))
async def cmd_eid(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    await message.answer(".")

@dp.message(Command("t1"))
async def cmd_t1(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    uid = message.from_user.id
    if uid not in user_sessions:
        await message.answer(".")
        return
    user_sessions[uid]["type"] = "alert"
    await message.answer(".")

@dp.message(Command("t2"))
async def cmd_t2(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    uid = message.from_user.id
    if uid not in user_sessions:
        await message.answer(".")
        return
    user_sessions[uid]["type"] = "toast"
    await message.answer(".")

@dp.message(Command("text"))
async def cmd_text(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    uid = message.from_user.id
    if uid not in user_sessions:
        await message.answer(".")
        return
    parts = message.text.split(" ", 1)
    if len(parts) < 2:
        await message.answer(".")
        return
    user_sessions[uid]["text"] = parts[1]
    await message.answer(".")

@dp.message(Command("fignya"))
async def cmd_fignya(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    uid = message.from_user.id
    if uid not in user_sessions:
        await message.answer(".")
        return
    parts = message.text.split(" ", 1)
    if len(parts) >= 2:
        user_sessions[uid]["fignya"] = parts[1]
    await message.answer(".")

@dp.message(Command("soo"))
async def cmd_soo(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    uid = message.from_user.id
    if uid not in user_sessions:
        await message.answer(".")
        return
    parts = message.text.split(" ", 1)
    if len(parts) >= 2:
        user_sessions[uid]["soo"] = parts[1]
    await message.answer(".")

@dp.message(Command("inline"))
async def cmd_inline(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    uid = message.from_user.id
    if uid not in user_sessions:
        await message.answer(".")
        return
    parts = message.text.split(" ", 1)
    if len(parts) >= 2:
        user_sessions[uid]["inline"] = parts[1]
    await message.answer(".")

@dp.message(Command("end"))
async def cmd_end(message: types.Message):
    if not is_allowed(message.from_user.id):
        return
    uid = message.from_user.id
    if uid not in user_sessions:
        await message.answer(".")
        return
    sess = user_sessions[uid]
    if not sess.get("text"):
        await message.answer(".")
        return
    if uid not in sess["ids"]:
        sess["ids"].append(uid)
    db = load_db()
    db["msg"] = {
        "owner": uid,
        "ids": sess["ids"],
        "type": sess["type"],
        "text": sess["text"],
        "fignya": sess["fignya"],
        "soo": sess["soo"],
        "inline": sess["inline"],
    }
    save_db(db)
    del user_sessions[uid]
    await message.answer(".")

@dp.inline_query()
async def inline_handler(query: types.InlineQuery):
    if not is_allowed(query.from_user.id):
        await query.answer([], cache_time=1)
        return
    db = load_db()
    msg = db.get("msg")
    if not msg:
        await query.answer([], cache_time=1)
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=msg["inline"], callback_data="priv")
    ]])
    result = InlineQueryResultArticle(
        id="1",
        title=".",
        input_message_content=InputTextMessageContent(message_text=msg["soo"]),
        reply_markup=kb,
    )
    await query.answer([result], cache_time=1, is_personal=True)

@dp.callback_query(F.data == "priv")
async def callback_handler(call: types.CallbackQuery):
    db = load_db()
    msg = db.get("msg")
    if not msg:
        await call.answer("ㅤ", show_alert=False)
        return
    show_alert = (msg["type"] == "alert")
    if call.from_user.id in msg["ids"]:
        await call.answer(msg["text"], show_alert=show_alert)
    else:
        await call.answer(msg["fignya"], show_alert=show_alert)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
