import asyncio
from datetime import datetime, date
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove
)

# ---- save_data stub to avoid error ----
def save_data():
    pass


TOKEN = "8411642554:AAGLgohqi9SrVAq6o1S5YJcP0d_eZ6gdF4o"


ADMIN_IDS = {8388942604}  # initial super-admin
BOT_SETTINGS = {
    "force_subscribe": False,
    "channels": {}  # {channel_id: channel_title}
}

bot = Bot(token=TOKEN)
dp = Dispatcher()

user_data = {}
USERS = set()

start_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="🚀 Boshlash")]],
    resize_keyboard=True
)

report_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📊 Hisobot")]],
    resize_keyboard=True
)

# =========================
# USER PANEL KEYBOARD
# =========================
user_panel_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎯 Maqsadlarim")],
        [KeyboardButton(text="➕ Yangi maqsad")],
        [KeyboardButton(text="📝 Bloknot")],
        [KeyboardButton(text="📊 Bugungi holat")],
        [KeyboardButton(text="📝 Shikoyat va takliflar")],
    ],
    resize_keyboard=True
)

admin_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="👥 Foydalanuvchilar")],
        [KeyboardButton(text="🎯 Barcha maqsadlar")],
        [KeyboardButton(text="📊 Bugungi statistika")],
        [KeyboardButton(text="📢 E’lon yuborish")],
        [KeyboardButton(text="🔒 Majburiy obuna")],
        [KeyboardButton(text="🧑‍💼 Adminlar")],
    ],
    resize_keyboard=True
)

# Subscription management keyboard
sub_manage_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Kanal qo‘shish")],
        [KeyboardButton(text="➖ Kanalni o‘chirish")],
        [KeyboardButton(text="⬅️ Orqaga")],
    ],
    resize_keyboard=True
)

check_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="✅ Obunani tekshirish")]],
    resize_keyboard=True
)

async def check_subscription(user_id: int) -> bool:
    if not BOT_SETTINGS["channels"]:
        return True

    for channel_id in BOT_SETTINGS["channels"]:
        try:
            member = await bot.get_chat_member(channel_id, user_id)
            if member.status not in ("member", "administrator", "creator"):
                return False
        except:
            return False
    return True

# ----------------------
# START
# ----------------------
@dp.message(Command("admin"))
async def admin_panel(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ Siz admin emassiz.")
        return

    await message.answer(
        "🛠 FlowNote Admin Panel\n\n"
        "Kerakli bo‘limni tanlang 👇",
        reply_markup=admin_keyboard
    )

def format_channels_list() -> str:
    if not BOT_SETTINGS["channels"]:
        return "Kanal topilmadi."

    lines = []
    for cid, title in BOT_SETTINGS["channels"].items():
        # For private channels (id starts with -100), use https://t.me/c/<id>
        if str(cid).startswith("-100"):
            public_id = str(cid)[4:]
            link = f"https://t.me/c/{public_id}"
        else:
            link = title
        lines.append(f"👉 <a href='{link}'>{title}</a>")
    return "\n".join(lines)

# ----------------------
# START
# ----------------------
@dp.message(Command("start"))
async def start_handler(message: Message):
    uid = message.from_user.id
    USERS.add(uid)
    if BOT_SETTINGS["force_subscribe"]:
        if not await check_subscription(uid):
            channels_list = format_channels_list()
            await message.answer(
                "🚫 Botdan foydalanish uchun kanalga obuna bo‘lish majburiy.\n\n"
                f"{channels_list}",
                reply_markup=check_keyboard,
                parse_mode="HTML"
            )
            return
    if uid not in user_data:
        user_data[uid] = {}
    # Initialize goals and notes structure
    user_data[uid].setdefault("goals", [])
    user_data[uid].setdefault("notes", [])
    await message.answer(
        "👋 Salom, FlowNote’ga xush kelibsan!\n\n"
        "Bu bot rejangni har kuni avtomatik qayta hisoblaydi.\n\n"
        "Boshlash uchun tugmani bos 👇",
        reply_markup=start_keyboard
    )

# =========================
# /panel COMMAND
# =========================

@dp.message(Command("panel"))
async def user_panel(message: Message):
    uid = message.from_user.id
    if uid not in user_data:
        await message.answer("❗ Avval /start bosing.")
        return

    user_data[uid]["step"] = "ready"
    await message.answer(
        "👤 Mening panelim\n\n"
        "Kerakli bo‘limni tanlang 👇",
        reply_markup=user_panel_keyboard
    )

# =========================
# USER PANEL HANDLERS (FIX)
# =========================
@dp.message(lambda m: m.text == "🎯 Maqsadlarim")
async def panel_goals(message: Message):
    uid = message.from_user.id
    if uid not in user_data:
        await message.answer("❗ Avval /start bosing.")
        return
    await message.answer(
        "🎯 Maqsadlar paneli\n\n"
        "Yangi maqsad qo‘shish uchun ➕ Yangi maqsad tugmasidan foydalaning.\n"
        "Kunlik holatni ko‘rish uchun 📊 Bugungi holat ni bosing.",
        reply_markup=user_panel_keyboard
    )

# =========================
# UNIVERSAL GOAL ADD FLOW
# =========================
@dp.message(lambda m: m.text == "➕ Yangi maqsad")
async def add_goal_start(message: Message):
    uid = message.from_user.id
    user_data.setdefault(uid, {})
    user_data[uid]["step"] = "goal_free_text"
    await message.answer(
        "🎯 Maqsadingni qisqacha yoz.\n\n"
        "Masalan:\n"
        "• IELTS 7.5 olish\n"
        "• Dasturlash o‘rganish\n"
        "• Uyqu rejimini to‘g‘rilash",
        reply_markup=ReplyKeyboardRemove()
    )

@dp.message(lambda m: m.text == "📊 Bugungi holat")
async def panel_today_status(message: Message):
    uid = message.from_user.id
    data = user_data.get(uid, {})
    if "daily_save" not in data or "daily_limit" not in data:
        await message.answer(
            "ℹ️ Hozircha moliyaviy reja yo‘q.\n"
            "🚀 Boshlash orqali moliyaviy reja tuzing yoki ➕ Yangi maqsad qo‘shing.",
            reply_markup=user_panel_keyboard
        )
        return
    await message.answer(
        "📊 Bugungi holating\n\n"
        f"📌 Kunlik yig‘im: {int(data['daily_save']):,} so‘m\n"
        f"📌 Kunlik limit: {int(data['daily_limit']):,} so‘m\n\n"
        "Kechqurun 📊 Hisobot berishni unutmang!",
        reply_markup=report_keyboard
    )

@dp.message(lambda m: m.text == "✅ Obunani tekshirish")
async def recheck_subscription(message: Message):
    uid = message.from_user.id
    if not await check_subscription(uid):
        channels_list = format_channels_list()
        await message.answer(
            "❌ Siz hali kanalga obuna bo‘lmagansiz.\n\n"
            f"{channels_list}",
            parse_mode="HTML"
        )
        return
    if uid not in user_data:
        user_data[uid] = {}
    await message.answer(
        "✅ Obuna tasdiqlandi!\n\n"
        "Endi botdan foydalanishingiz mumkin 👇",
        reply_markup=start_keyboard
    )

@dp.message(lambda m: m.text == "🚀 Boshlash")
async def begin_handler(message: Message):
    uid = message.from_user.id
    user_data.setdefault(uid, {})
    user_data[uid]["step"] = "goal"
    await message.answer("🎯 Maqsading nima?", reply_markup=ReplyKeyboardRemove())

# ----------------------
# HISOBOT (HAR DOIM)
# ----------------------
@dp.message(Command("hisobot"))
@dp.message(lambda m: m.text == "📊 Hisobot")
async def report_start(message: Message):
    uid = message.from_user.id
    if uid not in user_data or "plan" not in user_data[uid]:
        await message.answer("❗ Avval reja tuzib olaylik.")
        return

    user_data[uid]["step"] = "report_saved"
    await message.answer("💰 Bugun qancha pul yig‘ding?")

@dp.message(lambda m: m.from_user.id in user_data and user_data[m.from_user.id].get("step") == "report_saved")
async def report_saved(message: Message):
    uid = message.from_user.id
    if not message.text.isdigit():
        await message.answer("❗ Faqat raqam yoz")
        return

    user_data[uid]["today_saved"] = int(message.text)
    user_data[uid]["step"] = "report_expense"
    await message.answer("💸 Bugun qancha xarajat qilding?")

@dp.message(lambda m: m.from_user.id in user_data and user_data[m.from_user.id].get("step") == "report_expense")
async def report_expense(message: Message):
    uid = message.from_user.id
    if not message.text.isdigit():
        await message.answer("❗ Faqat raqam yoz")
        return

    today_expense = int(message.text)
    data = user_data[uid]

    data["spent_total"] += today_expense
    data["saved_total"] += data["today_saved"]
    data["days_passed"] += 1

    remaining_days = data["total_days"] - data["days_passed"]
    remaining_target = max(data["target"] - data["saved_total"], 0)

    if remaining_days > 0:
        data["daily_save"] = remaining_target / remaining_days
        data["daily_limit"] = max((data["income"] * data["months"] - data["spent_total"]) / remaining_days, 0)

    data["step"] = "ready"

    await message.answer(
        "📊 **Bugungi hisobot qabul qilindi**\n\n"
        f"💰 Bugun yig‘ildi: {data['today_saved']:,} so‘m\n"
        f"💸 Bugun xarajat: {today_expense:,} so‘m\n\n"
        "🔄 **Reja avtomatik yangilandi**\n\n"
        f"📌 Endi kuniga yig‘ish: {int(data['daily_save']):,} so‘m\n"
        f"📌 Yangi kunlik limit: {int(data['daily_limit']):,} so‘m\n\n"
        "Ertaga shu rejaga amal qilamiz 💪",
        reply_markup=report_keyboard
    )

# ----------------------
# ASOSIY REJA
# ----------------------
@dp.message(lambda m: (
    m.from_user.id not in ADMIN_IDS
    and m.from_user.id in user_data
    and user_data[m.from_user.id].get("step") in {
        "goal", "months", "income", "expense", "target"
    }
))
async def flow_handler(message: Message):
    uid = message.from_user.id

    # ⛔️ ADMIN MESSAGES MUST NOT BE HANDLED HERE
    if message.from_user.id in ADMIN_IDS:
        return

    if uid not in user_data:
        return

    step = user_data[uid].get("step")
    text = message.text

    if step == "goal":
        user_data[uid]["goal"] = text
        user_data[uid]["step"] = "months"
        await message.answer("⏳ Necha oyda erishmoqchisan?")

    elif step == "months":
        if not text.isdigit():
            await message.answer("❗ Raqam yoz")
            return
        months = int(text)
        user_data[uid]["months"] = months
        user_data[uid]["total_days"] = months * 30
        user_data[uid]["days_passed"] = 0
        user_data[uid]["step"] = "income"
        await message.answer("💰 Oylik daromading qancha?")

    elif step == "income":
        if not text.isdigit():
            await message.answer("❗ Raqam yoz")
            return
        user_data[uid]["income"] = int(text)
        user_data[uid]["step"] = "expense"
        await message.answer("💸 Oylik xarajating qancha?")

    elif step == "expense":
        if not text.isdigit():
            await message.answer("❗ Raqam yoz")
            return
        user_data[uid]["expense"] = int(text)
        user_data[uid]["step"] = "target"
        await message.answer("🎯 Maqsad uchun qancha pul kerak?")

    elif step == "target":
        if not text.isdigit():
            await message.answer("❗ Raqam yoz")
            return

        target = int(text)
        months = user_data[uid]["months"]
        total_days = user_data[uid]["total_days"]

        user_data[uid].update({
            "target": target,
            "saved_total": 0,
            "spent_total": 0,
            "daily_save": target / total_days,
            "daily_limit": (user_data[uid]["income"] * months) / total_days,
            "plan": True,
            "step": "ready"
        })

        await message.answer(
            "📊 **Boshlang‘ich reja tayyor**\n\n"
            f"📌 Kuniga yig‘ish: {int(user_data[uid]['daily_save']):,} so‘m\n"
            f"📌 Kunlik limit: {int(user_data[uid]['daily_limit']):,} so‘m\n\n"
            "Har kuni 📊 Hisobot bering — reja o‘zi moslashadi.",
            reply_markup=report_keyboard
        )

# =========================
# FREE-TEXT GOAL INPUT HANDLER
# =========================
@dp.message(lambda m: m.from_user.id in user_data and user_data[m.from_user.id].get("step") == "goal_free_text")
async def goal_free_text(message: Message):
    uid = message.from_user.id
    text = message.text.strip()

    goal = {
        "text": text,
        "created": datetime.now().isoformat(),
        "status": "active",
        "plan": [
            "Bugun 30 daqiqa reja tuz",
            "Asosiy resurslarni top",
            "Kichik qadam bilan boshlash"
        ]
    }

    user_data[uid].setdefault("goals", []).append(goal)
    user_data[uid]["step"] = "ready"

    await message.answer(
        "✅ Maqsad qo‘shildi!\n\n"
        f"🎯 {text}\n\n"
        "Bot bu maqsadni hisobga olib eslatmalar beradi.",
        reply_markup=user_panel_keyboard
    )

    # Save data (if persistent save system exists)
    try:
        save_data()
    except Exception:
        pass


@dp.message(lambda m: m.text in ("👥 Foydalanuvchilar", "Foydalanuvchilar"))
async def admin_users(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    if not USERS:
        await message.answer("👥 Hozircha foydalanuvchilar yo‘q.")
        return

    lines = []
    for uid in USERS:
        data = user_data.get(uid, {})
        goals_count = len(data.get("goals", []))
        step = data.get("step", "—")
        lines.append(f"👤 ID: {uid} | 🎯 Maqsadlar: {goals_count} | ⚙️ Holat: {step}")

    text = "👥 Foydalanuvchilar ro‘yxati:\n\n" + "\n".join(lines[:30])
    if len(lines) > 30:
        text += "\n\n… (yana mavjud)"

    await message.answer(text)


# =========================
# ADMIN: LIST ALL GOALS FROM ALL USERS
# =========================
@dp.message(lambda m: m.text == "🎯 Barcha maqsadlar")
async def admin_all_goals(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    rows = []
    for uid, data in user_data.items():
        for g in data.get("goals", []):
            rows.append(
                f"👤 ID: {uid}\n"
                f"🎯 Maqsad: {g.get('text')}\n"
                f"📅 Sana: {g.get('created', '-')}\n"
                f"📌 Holat: {g.get('status', '-')}\n"
                "────────────"
            )

    if not rows:
        await message.answer("🎯 Hozircha hech qanday maqsad yo‘q.")
        return

    text = "🎯 Barcha foydalanuvchi maqsadlari:\n\n" + "\n".join(rows[:20])
    if len(rows) > 20:
        text += "\n… (yana mavjud)"

    await message.answer(text)

@dp.message(lambda m: m.text in ("📊 Bugungi statistika", "Bugungi statistika"))
async def admin_stats(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    total = len(USERS)
    ready = sum(
        1 for uid in USERS
        if user_data.get(uid, {}).get("step") == "ready"
    )
    await message.answer(
        "📊 Bugungi statistika\n\n"
        f"👥 Jami foydalanuvchi: {total}\n"
        f"✅ Rejasi tayyorlar: {ready}\n"
    )

@dp.message(lambda m: m.text in ("📢 E’lon yuborish", "E’lon yuborish"))
async def admin_broadcast_start(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    user_data["_broadcast"] = {"step": "wait_text"}
    await message.answer("✍️ Yuboriladigan e’lon matnini yozing:")

@dp.message(lambda m: user_data.get("_broadcast", {}).get("step") == "wait_text")
async def admin_broadcast_send(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    text = message.text
    sent = 0
    for uid in USERS:
        try:
            await bot.send_message(uid, f"📢 E’lon:\n\n{text}")
            sent += 1
        except:
            pass

    user_data.pop("_broadcast", None)
    await message.answer(f"✅ E’lon {sent} ta foydalanuvchiga yuborildi.")

# ----------------------
# DAILY REMINDER
# ----------------------
# ----------------------
# DAILY REMINDER
# ----------------------
@dp.message(lambda m: m.text == "🔒 Majburiy obuna")
async def admin_force_subscribe(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    BOT_SETTINGS["force_subscribe"] = not BOT_SETTINGS["force_subscribe"]
    status = "YOQILDI 🔒" if BOT_SETTINGS["force_subscribe"] else "O‘CHIRILDI 🔓"

    await message.answer(
        f"🔒 Majburiy obuna holati: {status}\n\n"
        "Quyidan amal tanlang 👇",
        reply_markup=sub_manage_keyboard
    )

    user_data[message.from_user.id] = {"step": "sub_manage"}

# Subscription management: Add channel
@dp.message(lambda m: m.text == "➕ Kanal qo‘shish")
async def add_channel_start(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    user_data[message.from_user.id] = {"step": "wait_channel_forward"}
    await message.answer(
        "📩 Iltimos, kanaldan istalgan xabarni FORWARD qiling."
    )

@dp.message(lambda m: m.from_user.id in user_data and user_data[m.from_user.id].get("step") == "wait_channel_forward")
async def add_channel_forward(message: Message):
    if not message.forward_from_chat or message.forward_from_chat.type != "channel":
        await message.answer("❗ Bu kanal xabari emas. Kanaldan forward qiling.")
        return

    chat = message.forward_from_chat
    BOT_SETTINGS["channels"][chat.id] = chat.title

    user_data.pop(message.from_user.id, None)
    await message.answer(
        f"✅ Kanal qo‘shildi:\n📢 {chat.title}"
    )

# Subscription management: Remove channel
@dp.message(lambda m: m.text == "➖ Kanalni o‘chirish")
async def remove_channel_list(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    if not BOT_SETTINGS["channels"]:
        await message.answer("📭 Hozircha kanallar yo‘q.")
        return

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=title)] for title in BOT_SETTINGS["channels"].values()],
        resize_keyboard=True
    )

    user_data[message.from_user.id] = {"step": "remove_channel"}
    await message.answer("🗑 O‘chiriladigan kanalni tanlang:", reply_markup=kb)

@dp.message(lambda m: m.from_user.id in user_data and user_data[m.from_user.id].get("step") == "remove_channel")
async def remove_channel_confirm(message: Message):
    if message.text not in BOT_SETTINGS["channels"].values():
        return

    channel_id = next(cid for cid, title in BOT_SETTINGS["channels"].items() if title == message.text)
    BOT_SETTINGS["channels"].pop(channel_id)

    user_data.pop(message.from_user.id, None)
    await message.answer(
        f"🗑 Kanal o‘chirildi:\n📢 {message.text}",
        reply_markup=admin_keyboard
    )

# Subscription management: Back button
@dp.message(lambda m: m.text == "⬅️ Orqaga")
async def sub_back(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return
    await message.answer("🔙 Admin panel", reply_markup=admin_keyboard)

@dp.message(lambda m: m.text == "🧑‍💼 Adminlar")
async def admin_manage(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    admins = ", ".join(str(a) for a in ADMIN_IDS)
    await message.answer(
        "🧑‍💼 Adminlarni boshqarish\n\n"
        f"Joriy adminlar:\n{admins}\n\n"
        "➕ Admin qo‘shish: /add_admin USER_ID\n"
        "➖ Admin o‘chirish: /remove_admin USER_ID"
    )

@dp.message(Command("add_admin"))
async def add_admin(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("❗ Foydalanish: /add_admin USER_ID")
        return

    ADMIN_IDS.add(int(parts[1]))
    await message.answer("✅ Admin qo‘shildi.")

@dp.message(Command("remove_admin"))
async def remove_admin(message: Message):
    if message.from_user.id not in ADMIN_IDS:
        return

    parts = message.text.split()
    if len(parts) != 2 or not parts[1].isdigit():
        await message.answer("❗ Foydalanish: /remove_admin USER_ID")
        return

    ADMIN_IDS.discard(int(parts[1]))
    await message.answer("🗑 Admin olib tashlandi.")



# --- Correct feedback handler ---
@dp.message(lambda m: m.text == "📝 Shikoyat va takliflar")
async def feedback_start(message: Message):
    uid = message.from_user.id
    user_data.setdefault(uid, {})
    user_data[uid]["step"] = "feedback"
    await message.answer(
        "✍️ Shikoyat yoki taklifingizni yozing.\n\n"
        "Bu xabar faqat adminlarga yuboriladi.",
        reply_markup=ReplyKeyboardRemove()
    )

@dp.message(lambda m: m.text == "📝 Bloknot")
async def notes_menu(message: Message):
    uid = message.from_user.id
    user_data.setdefault(uid, {})
    user_data[uid]["step"] = "ready"
    user_data[uid].setdefault("notes", [])
    await message.answer("📝 Bloknot", reply_markup=notes_keyboard)

# =========================
# BLOKNOT (NOTES) MENU
# =========================
notes_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="➕ Yangi yozuv")],
        [KeyboardButton(text="📋 Yozuvlarim")],
        [KeyboardButton(text="⬅️ Orqaga")],
    ],
    resize_keyboard=True
)


# -------------------------
# NOTE CREATE FLOW
# -------------------------
@dp.message(lambda m: m.text == "➕ Yangi yozuv")
async def note_add_start(message: Message):
    uid = message.from_user.id
    user_data[uid]["step"] = "note_add"
    await message.answer("✍️ Yozuvingni yoz:", reply_markup=ReplyKeyboardRemove())

@dp.message(lambda m: m.from_user.id in user_data and user_data[m.from_user.id].get("step") == "note_add")
async def note_add_save(message: Message):
    uid = message.from_user.id
    note = {
        "text": message.text,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    user_data[uid].setdefault("notes", []).append(note)
    user_data[uid]["step"] = "ready"
    await message.answer("✅ Saqlandi", reply_markup=user_panel_keyboard)
    try:
        save_data()
    except Exception:
        pass

# -------------------------
# LIST NOTES
# -------------------------
@dp.message(lambda m: m.text == "📋 Yozuvlarim")
async def notes_list(message: Message):
    uid = message.from_user.id
    notes = user_data.get(uid, {}).get("notes", [])

    if not notes:
        await message.answer("📭 Yozuvlar yo‘q", reply_markup=notes_keyboard)
        return

    text = "📝 Yozuvlaring:\n\n"
    for i, n in enumerate(notes, 1):
        text += f"{i}) {n['text']} ({n['date']})\n"

    await message.answer(text, reply_markup=notes_keyboard)

# =========================
# HANDLE FEEDBACK MESSAGE
# =========================
@dp.message(lambda m: m.from_user.id in user_data and user_data[m.from_user.id].get("step") == "feedback")
async def feedback_send(message: Message):
    uid = message.from_user.id
    user = message.from_user

    text = message.text
    user_data[uid]["step"] = "ready"

    admin_text = (
        "📩 Yangi shikoyat / taklif\n\n"
        f"👤 Foydalanuvchi: {user.full_name}\n"
        f"🆔 ID: {uid}\n"
        f"🔗 Username: @{user.username if user.username else 'yo‘q'}\n\n"
        f"💬 Xabar:\n{text}"
    )

    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, admin_text)
        except:
            pass

    await message.answer(
        "✅ Rahmat! Xabaringiz adminlarga yuborildi.",
        reply_markup=user_panel_keyboard
    )

async def daily_reminder():
    while True:
        now = datetime.now().strftime("%H:%M")
        if now == "09:00":
            for uid, data in user_data.items():
                if data.get("step") == "ready" and "daily_save" in data and "daily_limit" in data:
                    await bot.send_message(
                        uid,
                        "⏰ FlowNote eslatma\n\n"
                        f"📌 Bugun {int(data['daily_save']):,} so‘m yig‘ing\n"
                        f"📌 Limit: {int(data['daily_limit']):,} so‘m\n\n"
                        "Kechqurun 📊 Hisobotni unutmang!"
                    )
            await asyncio.sleep(60)
        await asyncio.sleep(30)

async def main():
    asyncio.create_task(daily_reminder())
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())