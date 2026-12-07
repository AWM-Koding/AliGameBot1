import json
import sqlite3
import time
from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from config import AVATARS, DB_NAME, DESERT_MAP, PALACES, ROYAL_RANKS, TITLES
from content_1000 import GEAR_CATALOG, QUESTS_500
from database import calc_combat_stats, get_user, update_user
from keyboards import lord_menu, main_menu
from logger import game_log

user_router = Router()


class RegStates(StatesGroup):
    name = State()
    palace = State()
    gender = State()
    avatar = State()
    rename = State()


# ================= RO'YXATDAN O'TISH =================
@user_router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    u = get_user(message.from_user.id)
    game_log.info(f"CMD_START | user_id={message.from_user.id} | name={u['name']}")
    if u["name"] and u["palace"] and u["gender"]:
        await message.answer(
            f"Salom Sarkarda ⚔️ <b>{u['name']}</b>!\n"
            f"Saroylar Jangi olamiga xush kelibsiz! Bonus olish uchun /bonus buyrug'ini yuboring.",
            reply_markup=main_menu,
        )
        return

    await state.set_state(RegStates.name)
    await message.answer(
        "1) ⚔️ <b>Salom! Saroylar Jangi o'yiniga hush kelibsiz!</b>\n\n"
        "📜 Iltimos <b>Sarkarda nomini</b> kiriting:"
    )


@user_router.message(RegStates.name)
async def reg_step_name(message: Message, state: FSMContext):
    name = message.text.strip()[:20]
    update_user(message.from_user.id, name=name)
    await state.set_state(RegStates.palace)

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=pname, callback_data=f"reg_palace:{pid}")]
            for pid, pname in PALACES.items()
        ]
    )
    await message.answer(f"2) 🎖 <b>Lord - {name}</b>, qaysi saroy uchun kurashmoqchisiz?", reply_markup=kb)


@user_router.callback_query(RegStates.palace, F.data.startswith("reg_palace:"))
async def reg_step_palace(callback: CallbackQuery, state: FSMContext):
    pid = callback.data.split(":")[1]
    update_user(callback.from_user.id, palace=pid)
    await state.set_state(RegStates.gender)

    kb = InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="👨 Erkak", callback_data="reg_gender:Erkak"),
            InlineKeyboardButton(text="👩 Ayol", callback_data="reg_gender:Ayol"),
        ]]
    )
    await callback.message.edit_text(f"3) 🏰 <b>{PALACES[pid]}</b>ga hush kelibsiz!\n\n📜 Jinsingizni ko'rsating:", reply_markup=kb)


@user_router.callback_query(RegStates.gender, F.data.startswith("reg_gender:"))
async def reg_step_gender(callback: CallbackQuery, state: FSMContext):
    gender = callback.data.split(":")[1]
    update_user(callback.from_user.id, gender=gender)
    await state.set_state(RegStates.avatar)

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=aname, callback_data=f"reg_avatar:{aid}")]
            for aid, aname in AVATARS.items()
        ]
    )
    await callback.message.edit_text("4) 🖼 Profilingiz uchun Sarkarda avatarini tanlang:", reply_markup=kb)


@user_router.callback_query(RegStates.avatar, F.data.startswith("reg_avatar:"))
async def reg_step_avatar(callback: CallbackQuery, state: FSMContext):
    aid = callback.data.split(":")[1]
    update_user(callback.from_user.id, avatar=aid)
    u = get_user(callback.from_user.id)
    game_log.info(f"REG_COMPLETE | user_id={u['user_id']} | name={u['name']} | palace={u['palace']}")
    await state.clear()
    await callback.message.delete()
    await callback.message.answer(
        f"✅ Ro'yxatdan o'tish yakunlandi!\n"
        f"<b>Salom Sarkarda ⚔️ {u['name']}!</b>\n\n"
        f"🎁 Olmos olish uchun <b>/bonus</b> buyrug'ini yuboring!",
        reply_markup=main_menu,
    )


# ================= MAXSUS BUYRUQLAR =================
@user_router.message(Command("bonus"))
async def cmd_bonus(message: Message):
    u = get_user(message.from_user.id)
    now = int(time.time())
    if now - u["last_bonus"] < 86400:
        rem = 86400 - (now - u["last_bonus"])
        await message.answer(f"⏳ Keyingi bonusgacha <b>{rem // 3600} soat {(rem % 3600) // 60} daqiqa</b> qoldi.")
        return

    update_user(
        message.from_user.id,
        diamonds=u["diamonds"] + 25,
        crystals=u["crystals"] + 10,
        will=u["max_will"],
        chakra=u["max_chakra"],
        last_bonus=now,
    )
    game_log.info(f"DAILY_BONUS | user_id={u['user_id']}")
    await message.answer("💎 <b>Kunlik bonus olindi!</b>\n+25 Olmos 💎, +10 Kristall 🧊, Iroda va Chakra to'ldi!")


@user_router.message(Command("promo"))
async def cmd_promo(message: Message):
    parts = message.text.strip().split()
    if len(parts) < 2:
        await message.answer("🎟 Promokod kiritish tartibi: <code>/promo KOD</code>")
        return

    code = parts[1].upper()
    uid = message.from_user.id

    with sqlite3.connect(DB_NAME) as conn:
        row = conn.execute("SELECT diamonds, uses_left, used_by FROM promocodes WHERE code = ?", (code,)).fetchone()
        if not row:
            await message.answer("❌ Bunday promokod mavjud emas.")
            return
        dia, uses_left, used_by_raw = row
        used_by = json.loads(used_by_raw)

        if uid in used_by:
            await message.answer("⚠️ Siz bu promokoddan avval foydalangansiz!")
            return
        if uses_left <= 0:
            await message.answer("⏳ Bu promokodning foydalanish limiti tugagan.")
            return

        used_by.append(uid)
        conn.execute(
            "UPDATE promocodes SET uses_left = ?, used_by = ? WHERE code = ?",
            (uses_left - 1, json.dumps(used_by), code),
        )
        conn.commit()

    u = get_user(uid)
    update_user(uid, diamonds=u["diamonds"] + dia)
    game_log.info(f"PROMO_USED | user_id={uid} | code={code} | +{dia}dia")
    await message.answer(f"🎉 <b>Promokod faollashtirildi!</b>\nHisobingizga <b>+{dia} 💎 Olmos</b> qo'shildi!")


@user_router.message(Command("sahro"))
async def cmd_sahro_map(message: Message):
    lines = ["🗾 <b>SAHRO XARITASI (1–60 hududlar):</b>\n"]
    for stage, (title, _, _) in list(DESERT_MAP.items())[:25]:
        lines.append(f"{stage}) {title}")
    lines.append("...\n40) Taqdir Chorrahasi 🔀 | 50) FORS QAL'ASI 🏰 | 57) QORA IMPERATOR 👑 | 60) URAN CHO'QQISI 🦅")
    await message.answer("\n".join(lines))


@user_router.message(Command("tiplar"))
async def cmd_tiplar(message: Message):
    u = get_user(message.from_user.id)
    tp = u["types"]
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"🗡 Hujum ({tp['attack']}/25) — 10 💎", callback_data="up_type:attack")],
            [InlineKeyboardButton(text=f"🛡 Himoya ({tp['defense']}/25) — 10 💎", callback_data="up_type:defense")],
            [InlineKeyboardButton(text=f"📿 Afsun ({tp['spell']}/25) — 10 💎", callback_data="up_type:spell")],
            [InlineKeyboardButton(text=f"⛏ Izlash ({tp['search']}/25) — 10 💎", callback_data="up_type:search")],
            [InlineKeyboardButton(text=f"⚔️ Qonxo'r ({tp['bloodlust']}/10) — 10 💎", callback_data="up_type:bloodlust")],
            [InlineKeyboardButton(text=f"🌱 Sabr ({tp['patience']}/20) — 10 💎", callback_data="up_type:patience")],
        ]
    )
    await message.answer(f"📚 <b>Qobiliyatlar (/tiplar)</b>\nOlmoslaringiz: <b>{u['diamonds']} 💎</b>:", reply_markup=kb)


@user_router.callback_query(F.data.startswith("up_type:"))
async def upgrade_type(callback: CallbackQuery):
    key = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    if u["diamonds"] < 10:
        await callback.answer("❌ Olmos yetarli emas (10 💎 kerak)!", show_alert=True)
        return
    tp = u["types"]
    tp[key] += 1
    extra_will = 1 if key == "patience" else 0
    extra_chakra = 1 if key == "spell" else 0
    update_user(
        callback.from_user.id,
        diamonds=u["diamonds"] - 10,
        types=tp,
        max_will=u["max_will"] + extra_will,
        will=u["will"] + extra_will,
        max_chakra=u["max_chakra"] + extra_chakra,
        chakra=u["chakra"] + extra_chakra,
    )
    game_log.info(f"TYPE_UP | user_id={u['user_id']} | type={key}")
    await callback.answer("✅ Qobiliyat oshirildi!", show_alert=True)
    await callback.message.delete()


# ================= 500 TA KVESTLAR BO'LIMI 📜 =================
@user_router.message(F.text == "Kvestlar📜")
async def quests_menu(message: Message):
    u = get_user(message.from_user.id)
    claimed = set(u["claimed_quests"])
    available = [q for q in QUESTS_500 if q["id"] not in claimed][:5]

    if not available:
        await message.answer("🏆 Tabriklaymiz! Siz barcha <b>500 ta</b> topshiriqni bajardingiz!")
        return

    lines = [f"📜 <b>TOPSHIRIQLAR (Bajarilgan: {len(claimed)}/500)</b>\n"]
    buttons = []
    for q in available:
        cur_val = u.get(q["stat"], 0)
        done = cur_val >= q["target"]
        status = "✅ Tayyor!" if done else f"⏳ {cur_val}/{q['target']}"
        lines.append(f"• <b>{q['title']}</b>: {q['desc']} [{status}] ➔ +{q['dia']}💎 +{q['crys']}🧊")
        if done:
            buttons.append([InlineKeyboardButton(text=f"🎁 Mukofotni olish: #{q['id']}", callback_data=f"q_claim:{q['id']}")])

    await message.answer("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons) if buttons else None)


@user_router.callback_query(F.data.startswith("q_claim:"))
async def claim_quest(callback: CallbackQuery):
    qid = int(callback.data.split(":")[1])
    u = get_user(callback.from_user.id)
    q = next((x for x in QUESTS_500 if x["id"] == qid), None)
    if not q or qid in u["claimed_quests"]:
        await callback.answer("⚠️ Bu topshiriq allaqachon olingan.", show_alert=True)
        return
    if u.get(q["stat"], 0) < q["target"]:
        await callback.answer("❌ Topshiriq hali bajarilmagan!", show_alert=True)
        return

    claimed = u["claimed_quests"]
    claimed.append(qid)
    update_user(
        callback.from_user.id,
        claimed_quests=claimed,
        diamonds=u["diamonds"] + q["dia"],
        crystals=u["crystals"] + q["crys"],
    )
    game_log.info(f"QUEST_CLAIM | user_id={u['user_id']} | qid={qid}")
    await callback.answer(f"🎉 +{q['dia']} 💎 va +{q['crys']} 🧊 mukofot olindi!", show_alert=True)
    await callback.message.delete()


# ================= MENING LORDIM 🧝‍♂ =================
@user_router.message(F.text == "Mening Lordim🧝‍♂")
async def open_lord_menu(message: Message):
    await message.answer("🧝‍♂ <b>Mening Lordim</b>:", reply_markup=lord_menu)


@user_router.message(F.text == "🔙 Asosiy menyu")
async def back_to_main(message: Message):
    await message.answer("🏰 Asosiy menyu:", reply_markup=main_menu)


@user_router.message(F.text == "Qo'mondon🤺")
async def lord_commander(message: Message):
    u = get_user(message.from_user.id)
    st = calc_combat_stats(u)
    t_info = TITLES.get(u["title"], TITLES["none"])
    rank_name = ROYAL_RANKS[u["royal_rank"]]["name"]

    await message.answer(
        f"⚔️ <b>{u['name']}</b> ({AVATARS.get(u['avatar'], '⚔️')}) | Lvl {u['level']} 🏅\n"
        f"🏰 Saroy: {PALACES.get(u['palace'], 'Yo‘q')} ({rank_name})\n"
        f"🎖 Unvon: <b>{t_info['name']}</b> | 🏺 Artefaktlar: <b>{len(u['artifacts'])}/250</b>\n\n"
        f"🩸 Kuch: <b>{st['str']}</b> | 💧 Jon: <b>{u['hp']}/{st['max_hp']}</b>\n"
        f"🧘🏻‍♂ Chakra: <b>{u['chakra']}/{u['max_chakra']}</b> | 🔋 Iroda: <b>{u['will']}/{u['max_will']}</b>\n"
        f"🛡 Himoya: {st['def']} | ⚡️ Chetlashish: ~{st['dodge']}% | 🎯 Kritik: ~{st['crit']}%"
    )


@user_router.message(F.text == "Artefaktlar🏺")
async def lord_artifacts(message: Message):
    u = get_user(message.from_user.id)
    arts = u["artifacts"]
    if not arts:
        await message.answer("🏺 Sizda hali noyob artefaktlar yo'q. Sahro, Portal va Sarguzashtlardan topishingiz mumkin!")
        return
    bonus = len(arts) // 5
    sample = "\n".join(f"• {a}" for a in arts[-15:])
    await message.answer(
        f"🏺 <b>NOYOB ARTEFAKTLAR KOLLEKSIYASI ({len(arts)}/250)</b>\n"
        f"✨ Jami kolleksiya bonusi: <b>+{bonus} 🩸 Kuch, +{bonus} 💧 Jon</b>\n\n"
        f"Oxirgi topilganlar:\n{sample}"
    )


@user_router.message(F.text == "Qurol-aslaha🎽")
async def lord_gear(message: Message):
    u = get_user(message.from_user.id)
    eq = u["equipped"]
    slot_icons = {"weapon": "🗡", "shield": "🛡", "helmet": "⛑", "armor": "🦺", "boots": "🥾", "ring": "💍", "amulet": "📿"}
    equipped_lines = [f"{ic} {GEAR_CATALOG[eq[s]]['name'] if eq[s] else '(bo‘sh)'}" for s, ic in slot_icons.items()]

    buttons = [
        [InlineKeyboardButton(
            text=f"{'✅ Yechish:' if eq[GEAR_CATALOG[g]['slot']] == g else '🎽 Kiyish:'} {GEAR_CATALOG[g]['name']}",
            callback_data=f"gear_toggle:{g}",
        )]
        for g in u["bag"][-12:] if g in GEAR_CATALOG
    ]
    await message.answer(
        "🦺 <b>Amaldagi qurol-aslahalar:</b>\n" + "\n".join(equipped_lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons) if buttons else None,
    )


@user_router.callback_query(F.data.startswith("gear_toggle:"))
async def toggle_gear(callback: CallbackQuery):
    gid = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    eq = u["equipped"]
    slot = GEAR_CATALOG[gid]["slot"]
    eq[slot] = None if eq[slot] == gid else gid
    update_user(callback.from_user.id, equipped=eq)
    await callback.answer("🔄 Yangilandi!", show_alert=True)
    await callback.message.delete()


@user_router.message(F.text == "Qobiliyatlar📚")
async def lord_abilities(message: Message):
    u = get_user(message.from_user.id)
    tp = u["types"]
    await message.answer(
        "📚 <b>Qobiliyatlar (/tiplar):</b>\n"
        f"• Hujum 🗡: {tp['attack']}/25 | Himoya 🛡: {tp['defense']}/25\n"
        f"• Afsun 📿: {tp['spell']}/25 | Izlash ⛏: {tp['search']}/25\n"
        f"• Qonxo'r ⚔️: {tp['bloodlust']}/10 | Sabr 🌱: {tp['patience']}/20"
    )


@user_router.message(F.text == "Ko'nikmalar🌟")
async def lord_skills(message: Message):
    u = get_user(message.from_user.id)
    sk = u["skills"]
    names = {
        "strike": "🤺 Zarba", "endurance": "🏋🏻‍♂️ Chidamlilik", "agility": "🤸🏻‍♂ Epchillik",
        "sense": "👁‍🗨 Sezgirlik", "find": "🧗🏻‍♂️ Topuvchanlik", "tough": "🤼‍♂️ Chiniqqanlik",
        "heal": "💗 Tuzalish", "mastery": "🤾🏻‍♂️ Ustalik",
    }
    buttons = [
        [InlineKeyboardButton(text=f"{lbl}: {sk[k]} ({(sk[k]+1)*5} 🧊)", callback_data=f"sk_up:{k}")]
        for k, lbl in names.items()
    ]
    await message.answer(f"🌟 <b>Ko'nikmalar</b> (Kristall: {u['crystals']} 🧊):", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


@user_router.callback_query(F.data.startswith("sk_up:"))
async def upgrade_skill(callback: CallbackQuery):
    k = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    sk = u["skills"]
    cost = (sk[k] + 1) * 5
    if u["crystals"] < cost:
        await callback.answer("❌ Kristall yetarli emas!", show_alert=True)
        return
    sk[k] += 1
    update_user(callback.from_user.id, crystals=u["crystals"] - cost, skills=sk)
    await callback.answer("⬆️ Ko'nikma oshirildi!", show_alert=True)
    await callback.message.delete()


@user_router.message(F.text == "Avatar🪞")
async def lord_avatar_menu(message: Message):
    buttons = [[InlineKeyboardButton(text=f"🖼 {n}", callback_data=f"set_av:{i}")] for i, n in AVATARS.items()]
    for tid, tdata in TITLES.items():
        if tid != "none":
            buttons.append([InlineKeyboardButton(text=f"💫 {tdata['name']}", callback_data=f"set_ti:{tid}")])
    await message.answer("🪞 <b>Avatarlar va Unvonlar:</b>", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


@user_router.callback_query(F.data.startswith("set_av:"))
async def change_avatar(callback: CallbackQuery):
    update_user(callback.from_user.id, avatar=callback.data.split(":")[1])
    await callback.answer("✅ Avatar o'zgartirildi!", show_alert=True)


@user_router.callback_query(F.data.startswith("set_ti:"))
async def change_title(callback: CallbackQuery):
    update_user(callback.from_user.id, title=callback.data.split(":")[1])
    await callback.answer("💫 Unvon o'rnatildi!", show_alert=True)


@user_router.message(F.text == "Qayta nomlash📝")
async def lord_rename_start(message: Message, state: FSMContext):
    await state.set_state(RegStates.rename)
    await message.answer("📝 Sarkardaning yangi ismini kiriting:")


@user_router.message(RegStates.rename)
async def lord_rename_finish(message: Message, state: FSMContext):
    update_user(message.from_user.id, name=message.text.strip()[:20])
    await state.clear()
    await message.answer("✅ Ism o'zgartirildi!", reply_markup=lord_menu)
