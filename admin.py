import asyncio
import sqlite3
from datetime import datetime
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from config import ADMIN_IDS, DB_NAME, PALACES, UZB_TZ
from database import get_user, update_user
from logger import LOG_FILE, clear_logs, game_log, get_recent_logs
from scheduler import resolve_palace_war

admin_router = Router()


class AdminStates(StatesGroup):
    broadcast_text = State()
    reward_user_id = State()
    promo_data = State()


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


def admin_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="📊 Statistika", callback_data="adm:stats")],
            [InlineKeyboardButton(text="💎 O'yinchiga Olmos/Kristall berish", callback_data="adm:give_res")],
            [InlineKeyboardButton(text="🎟 Promokod yaratish", callback_data="adm:create_promo")],
            [InlineKeyboardButton(text="📢 Hammaga xabar yuborish", callback_data="adm:broadcast")],
            [InlineKeyboardButton(text="⚔️ Saroylar Jangini hozir yakunlash", callback_data="adm:force_war")],
            [
                InlineKeyboardButton(text="📜 Barcha Loglar", callback_data="adm:logs_all"),
                InlineKeyboardButton(text="🚨 Xatolik Loglari", callback_data="adm:logs_err"),
            ],
            [
                InlineKeyboardButton(text="📥 Log faylni yuklash", callback_data="adm:logs_dl"),
                InlineKeyboardButton(text="🗑 Loglarni tozalash", callback_data="adm:logs_clear"),
            ],
        ]
    )


@admin_router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    game_log.info(f"ADMIN_OPEN | admin_id={message.from_user.id}")
    await state.clear()
    await message.answer(
        "🛡 <b>BOSHQARUV PANELI (/admin)</b>\n\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=admin_keyboard(),
    )


@admin_router.message(Command("logs"))
@admin_router.callback_query(F.data.in_({"adm:logs_all", "adm:logs_err"}))
async def admin_view_logs(event: Message | CallbackQuery):
    uid = event.from_user.id
    if not is_admin(uid):
        return

    is_err = isinstance(event, CallbackQuery) and event.data == "adm:logs_err"
    lvl = "ERROR" if is_err else None
    title = "🚨 OXIRGI XATOLIK LOGLARI" if is_err else "📜 OXIRGI 25 TA TIZIM LOGI"
    body = get_recent_logs(limit=25, level_filter=lvl)
    txt = f"<b>{title}:</b>\n\n<pre>{body}</pre>"

    if isinstance(event, CallbackQuery):
        await event.message.edit_text(txt, reply_markup=admin_keyboard())
    else:
        await event.answer(txt, reply_markup=admin_keyboard())


@admin_router.callback_query(F.data == "adm:logs_dl")
async def admin_download_logs(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    try:
        with open(LOG_FILE, "rb") as f:
            data = f.read()
        doc = BufferedInputFile(data, filename="bot_logs.log")
        await callback.message.answer_document(doc, caption="📄 To'liq tizim loglari fayli")
        await callback.answer()
    except FileNotFoundError:
        await callback.answer("📜 Log fayli topilmadi.", show_alert=True)


@admin_router.callback_query(F.data == "adm:logs_clear")
async def admin_clear_logs_cb(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    clear_logs()
    game_log.info(f"LOGS_CLEARED | admin_id={callback.from_user.id}")
    await callback.answer("🗑 Barcha loglar tozalandi!", show_alert=True)


@admin_router.callback_query(F.data == "adm:stats")
async def admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return

    with sqlite3.connect(DB_NAME) as conn:
        total_users = conn.execute("SELECT COUNT(*) FROM users WHERE name IS NOT NULL").fetchone()[0]
        total_guilds = conn.execute("SELECT COUNT(*) FROM guilds").fetchone()[0]
        top_player = conn.execute(
            "SELECT name, level, diamonds FROM users WHERE name IS NOT NULL ORDER BY level DESC, diamonds DESC LIMIT 1"
        ).fetchone()
        wars = conn.execute("SELECT palace_id, attack_power, defense_power FROM palace_wars").fetchall()

    war_lines = "\n".join(f"• {PALACES[p]}: 🪓 {a} | 🛡 {d}" for p, a, d in wars)
    top_str = f"{top_player[0]} (Lvl {top_player[1]}, {top_player[2]} 💎)" if top_player else "Hali yo'q"

    await callback.message.edit_text(
        f"📊 <b>LOYIHA STATISTIKASI</b>\n\n"
        f"👥 Jami sarkardalar: <b>{total_users} ta</b>\n"
        f"🕍 Gildiyalar soni: <b>{total_guilds} ta</b>\n"
        f"👑 Peshqadam: <b>{top_str}</b>\n\n"
        f"⚔️ <b>Joriy Saroylar Jangi holati:</b>\n{war_lines}",
        reply_markup=admin_keyboard(),
    )


@admin_router.callback_query(F.data == "adm:create_promo")
async def admin_promo_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.promo_data)
    await callback.message.answer(
        "🎟 Yangi promokodni quyidagi formatda yozing:\n"
        "<code>KOD OLMOS_SONI LIMIT</code>\n\n"
        "Masalan: <code>SAROY2026 50 100</code>:"
    )
    await callback.answer()


@admin_router.message(AdminStates.promo_data)
async def admin_promo_finish(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.strip().split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("⚠️ Noto'g'ri format! Masalan: <code>SAROY2026 50 100</code>")
        return

    code, dia, limit = parts[0].upper(), int(parts[1]), int(parts[2])
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO promocodes (code, diamonds, uses_left, used_by) VALUES (?, ?, ?, '[]')",
            (code, dia, limit),
        )
        conn.commit()

    game_log.info(f"ADMIN_PROMO_CREATE | admin={message.from_user.id} | code={code} | dia={dia} | limit={limit}")
    await state.clear()
    await message.answer(
        f"✅ Promokod yaratildi!\n🎟 Kod: <code>{code}</code> | 💎 <b>{dia} Olmos</b> | 👥 Limit: <b>{limit}</b>",
        reply_markup=admin_keyboard(),
    )


@admin_router.callback_query(F.data == "adm:give_res")
async def admin_give_res_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.reward_user_id)
    await callback.message.answer("✍️ Mukofot yuboriladigan o'yinchining <b>Telegram ID</b> raqamini kiriting:")
    await callback.answer()


@admin_router.message(AdminStates.reward_user_id)
async def admin_give_res_finish(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    if not message.text.strip().isdigit():
        await message.answer("⚠️ Faqat raqamlardan iborat Telegram ID kiriting:")
        return

    target_id = int(message.text.strip())
    with sqlite3.connect(DB_NAME) as conn:
        row = conn.execute("SELECT name FROM users WHERE user_id = ?", (target_id,)).fetchone()

    if not row or not row[0]:
        await message.answer("❌ Bunday ID raqamli o'yinchi topilmadi.")
        await state.clear()
        return

    u = get_user(target_id)
    update_user(target_id, diamonds=u["diamonds"] + 100, crystals=u["crystals"] + 50)
    game_log.info(f"ADMIN_REWARD | admin={message.from_user.id} | target={target_id} | +100dia +50crys")
    await state.clear()

    try:
        await message.bot.send_message(
            target_id,
            "🎁 <b>Oliy Kengashdan maxsus mukofot!</b>\nHisobingizga <b>+100 💎 Olmos</b> va <b>+50 🧊 Kristall</b> qo'shildi!",
        )
    except Exception:
        pass

    await message.answer(
        f"✅ <b>{row[0]}</b> (ID: <code>{target_id}</code>) hisobiga +100 💎 va +50 🧊 o'tkazildi!",
        reply_markup=admin_keyboard(),
    )


@admin_router.callback_query(F.data == "adm:broadcast")
async def admin_broadcast_start(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        return
    await state.set_state(AdminStates.broadcast_text)
    await callback.message.answer("📢 Barcha o'yinchilarga yuboriladigan e'lon matnini yozing:")
    await callback.answer()


@admin_router.message(AdminStates.broadcast_text)
async def admin_broadcast_send(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    text = message.text
    await state.clear()

    with sqlite3.connect(DB_NAME) as conn:
        users = conn.execute("SELECT user_id FROM users WHERE name IS NOT NULL").fetchall()

    sent, failed = 0, 0
    for (uid,) in users:
        try:
            await message.bot.send_message(uid, f"📣 <b>RASMIY E'LON:</b>\n\n{text}")
            sent += 1
            await asyncio.sleep(0.05)
        except Exception:
            failed += 1

    game_log.info(f"ADMIN_BROADCAST | admin={message.from_user.id} | sent={sent} | failed={failed}")
    await message.answer(
        f"✅ Xabar yuborish yakunlandi!\n📨 Yetib bordi: <b>{sent}</b> | ❌ Yetmadi: <b>{failed}</b>",
        reply_markup=admin_keyboard(),
    )


@admin_router.callback_query(F.data == "adm:force_war")
async def admin_force_war(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        return
    now_hour = datetime.now(UZB_TZ).hour
    game_log.info(f"ADMIN_FORCE_WAR | admin={callback.from_user.id} | hour={now_hour}")
    await resolve_palace_war(callback.bot, now_hour)
    await callback.answer("⚔️ Saroylar Jangi yakunlandi va natijalar barchaga yuborildi!", show_alert=True)
