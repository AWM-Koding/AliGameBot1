import random
import sqlite3
import time
from datetime import datetime
from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from config import DB_NAME, DESERT_MAP, PALACES, ROYAL_RANKS, UZB_TZ
from content_1000 import ADVENTURE_ZONES, ARTIFACTS_250, EVENTS_150, GEAR_CATALOG
from database import calc_combat_stats, get_user, update_user
from keyboards import main_menu
from logger import game_log

world_router = Router()


class GuildCreateState(StatesGroup):
    guild_name = State()


# ================= 1) SAROYLAR JANGI 🛕 =================
@world_router.message(F.text == "Saroylar Jangi🛕")
async def palace_war_menu(message: Message):
    u = get_user(message.from_user.id)
    now_uz = datetime.now(UZB_TZ)
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute("SELECT palace_id, attack_power, defense_power FROM palace_wars").fetchall()

    board = "\n".join(f"• {PALACES[r[0]]}: 🪓 {r[1]} | 🛡 {r[2]}" for r in rows)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🛡 Himoya qilish", callback_data="war:defend"),
                InlineKeyboardButton(text="🪓 Hujum qilish", callback_data="war:attack"),
            ],
            [
                InlineKeyboardButton(text="⚔️ Shimoliy front", callback_data="front:Shimoliy"),
                InlineKeyboardButton(text="⚔️ Janubiy front", callback_data="front:Janubiy"),
            ],
        ]
    )
    await message.answer(
        f"🛕 <b>SAROYLAR JANGI</b> (Toshkent vaqti: {now_uz.strftime('%H:%M')})\n"
        f"Saroyingiz: <b>{PALACES.get(u['palace'], 'Tanlanmagan')}</b>\n"
        f"🕰 Avtomatik jang hisobi: <b>01:00, 08:00, 13:00, 17:00, 21:00</b>\n\n"
        f"{board}",
        reply_markup=kb,
    )


@world_router.callback_query(F.data.startswith("war:"))
async def palace_war_action(callback: CallbackQuery):
    action = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    stats = calc_combat_stats(u)
    pid = u["palace"] or "asgard"

    with sqlite3.connect(DB_NAME) as conn:
        if action == "defend":
            conn.execute("UPDATE palace_wars SET defense_power = defense_power + ? WHERE palace_id = ?", (u["hp"], pid))
            msg = f"🛡 Joningiz (<b>{u['hp']} 💧</b>) {PALACES[pid]} himoyasiga qo'shildi!"
        else:
            conn.execute("UPDATE palace_wars SET attack_power = attack_power + ? WHERE palace_id = ?", (stats["str"], pid))
            msg = f"🪓 Kuchingiz (<b>{stats['str']} 🩸</b>) {PALACES[pid]} hujumiga qo'shildi!"
        conn.commit()

    update_user(
        callback.from_user.id,
        granite=u["granite"] + 5,
        diamonds=u["diamonds"] + 2,
        war_actions=u["war_actions"] + 1,
    )
    game_log.info(f"PALACE_WAR_ACT | user_id={u['user_id']} | palace={pid} | act={action}")
    await callback.message.edit_text(f"{msg}\n🏆 Mukofot: +5 Granit 🪨, +2 Olmos 💎")


@world_router.callback_query(F.data.startswith("front:"))
async def attack_front(callback: CallbackQuery):
    front = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    if front == "Shimoliy":
        update_user(callback.from_user.id, diamonds=u["diamonds"] + 8, war_actions=u["war_actions"] + 1)
        text = "⚔️ <b>Shimoliy front egallandi!</b> +8 Olmos 💎 yig'dingiz!"
    else:
        update_user(callback.from_user.id, crystals=u["crystals"] + 10, alloy=u["alloy"] + 1, war_actions=u["war_actions"] + 1)
        text = "⚔️ <b>Janubiy front egallandi!</b> +10 Kristall 🧊 va +1 Qotishma 🍙!"
    game_log.info(f"FRONT_ATTACK | user_id={u['user_id']} | front={front}")
    await callback.message.edit_text(text)


# ================= 2) SAHROGA CHIQISH 🏜 =================
@world_router.message(F.text == "Sahroga chiqish🏜")
async def desert_menu(message: Message):
    u = get_user(message.from_user.id)
    now = int(time.time())
    if u["prison_until"] > now:
        mins = (u["prison_until"] - now) // 60 + 1
        await message.answer(f"🚧 Siz <b>Zindon Qopqoni</b>dasiz! Ozodlikkacha <b>{mins} daqiqa</b> qoldi.")
        return

    stage = u["desert_stage"]
    title, kind, _ = DESERT_MAP.get(stage, ("Karvonsaroy ⛺️", "camp", 0))
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👣 Oldinga yurish (1 🔋)", callback_data="desert:step")],
            [InlineKeyboardButton(text="🔄 1-bosqichga qaytish", callback_data="desert:reset")],
        ]
    )
    if kind == "crossroad":
        kb = InlineKeyboardMarkup(
            inline_keyboard=[[
                InlineKeyboardButton(text="⬅️ Chapga (41)", callback_data="desert:left"),
                InlineKeyboardButton(text="➡️ O'ngga (50)", callback_data="desert:right"),
            ]]
        )

    await message.answer(
        f"🏜 <b>SAHRO ({stage}/60)</b>\n📍 Hudud: <b>{title}</b>\n"
        f"💧 Jon: {u['hp']}/{calc_combat_stats(u)['max_hp']} | 🔋 Iroda: {u['will']}/{u['max_will']}",
        reply_markup=kb,
    )


@world_router.callback_query(F.data.startswith("desert:"))
async def desert_action(callback: CallbackQuery):
    act = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    stats = calc_combat_stats(u)

    if act == "reset":
        update_user(callback.from_user.id, desert_stage=1, hp=stats["max_hp"])
        await callback.message.edit_text("⛺️ 1-bosqich Karvonsaroyga qaytdingiz. Jon to'ldi!")
        return
    if act == "left":
        update_user(callback.from_user.id, desert_stage=41)
        await callback.message.edit_text("⬅️ 41-bosqichga (Qora Sehrgari) o'tdingiz.")
        return
    if act == "right":
        update_user(callback.from_user.id, desert_stage=50)
        await callback.message.edit_text("➡️ 50-bosqichga (FORS QAL'ASI) o'tdingiz.")
        return

    if u["will"] <= 0:
        await callback.answer("🪫 Iroda tugagan!", show_alert=True)
        return

    stage = u["desert_stage"]
    title, kind, power = DESERT_MAP.get(stage, ("Karvonsaroy ⛺️", "camp", 0))
    next_stage = 1 if stage >= 60 else stage + 1
    new_will = u["will"] - 1
    steps = u["desert_steps"] + 1

    if kind == "monster":
        if stats["str"] + stats["def"] + random.randint(1, 6) >= power:
            gain_c = random.randint(3, 8)
            dmg = max(1, (power // 6) - (stats["def"] // 3))
            new_hp = max(1, u["hp"] - dmg)
            arts = u["artifacts"]
            art_note = ""
            if random.randint(1, 100) <= 35 and len(arts) < 250:
                missing_arts = [a for a in ARTIFACTS_250 if a not in arts]
                if missing_arts:
                    found_art = random.choice(missing_arts)
                    arts.append(found_art)
                    art_note = f"\n🏺 Noyob artefakt topildi: <b>{found_art}</b>!"

            update_user(
                callback.from_user.id,
                desert_stage=next_stage,
                will=new_will,
                hp=new_hp,
                crystals=u["crystals"] + gain_c,
                battles=u["battles"] + 1,
                desert_steps=steps,
                artifacts=arts,
                level=u["level"] + (1 if stage % 10 == 0 else 0),
            )
            game_log.info(f"DESERT_WIN | user_id={u['user_id']} | stage={stage} | monster={title}")
            msg = f"⚔️ <b>{title}</b> mag'lub etildi!\n💔 -{dmg} 💧 | 🎁 +{gain_c} Kristall 🧊{art_note}"
        else:
            update_user(callback.from_user.id, desert_stage=1, hp=stats["max_hp"], will=new_will, desert_steps=steps)
            game_log.info(f"DESERT_LOSE | user_id={u['user_id']} | stage={stage}")
            msg = f"💀 <b>{title}</b> sizni yengdi! 1-bosqichga qaytdingiz."
    elif kind == "prison":
        update_user(callback.from_user.id, desert_stage=next_stage, prison_until=int(time.time()) + 1200, will=new_will, desert_steps=steps)
        msg = "🚧 20 daqiqaga zindonga tushdingiz!"
    elif kind in ("hp_full", "heal"):
        update_user(callback.from_user.id, desert_stage=next_stage, hp=stats["max_hp"], will=new_will, desert_steps=steps)
        msg = f"✨ <b>{title}</b>! Jon to'liq tiklandi."
    elif kind == "will_full":
        update_user(callback.from_user.id, desert_stage=next_stage, will=u["max_will"], desert_steps=steps)
        msg = f"⚡ <b>{title}</b>! Iroda maksimal darajaga to'ldi."
    elif kind == "persia":
        update_user(callback.from_user.id, desert_stage=next_stage, title="persia", diamonds=u["diamonds"] + 50, will=new_will, desert_steps=steps)
        msg = "🏰 <b>FORS QAL'ASI!</b> Fors Hukmdori unvoni 🏅 va +50 Olmos 💎!"
    elif kind == "uranus":
        update_user(callback.from_user.id, desert_stage=1, title="uranus", diamonds=u["diamonds"] + 500, will=new_will, desert_steps=steps)
        msg = "🦅 <b>URAN CHO'QQISI ZABT ETILDI!</b> Uran Chempioni 🏅 va +500 Olmos 💎!"
    else:
        update_user(callback.from_user.id, desert_stage=next_stage, crystals=u["crystals"] + 4, will=new_will, desert_steps=steps)
        msg = f"🏕 <b>{title}</b> (+4 Kristall 🧊)."

    await callback.message.edit_text(msg)


# ================= 3) RESURSLAR, HAR XIL SARGUZASHTLAR, ARENA, PORTAL =================
@world_router.message(F.text == "Resurslar🛖")
async def resources_menu(message: Message):
    u = get_user(message.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🌾 Bug'doy", callback_data="res:wheat"), InlineKeyboardButton(text="🪵 Yog'och", callback_data="res:wood")],
            [InlineKeyboardButton(text="🗻 Tosh", callback_data="res:stone"), InlineKeyboardButton(text="🔗 Temir", callback_data="res:iron")],
            [InlineKeyboardButton(text="🍙 Qotishma eritish (3 🧊 + 15 🔗)", callback_data="res:alloy")],
        ]
    )
    await message.answer(
        f"🛖 <b>RESURSLAR</b>\n🌾 {u['wheat']} | 🪵 {u['wood']} | 🗻 {u['stone']} | 🔗 {u['iron']} | 🍙 {u['alloy']}",
        reply_markup=kb,
    )


@world_router.callback_query(F.data.startswith("res:"))
async def produce_resource(callback: CallbackQuery):
    rtype = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    b_map = {"wheat": u["b_farm"], "wood": u["b_wood"], "stone": u["b_stone"], "iron": u["b_iron"]}

    if rtype == "alloy":
        if u["crystals"] < 3 or u["iron"] < 15:
            await callback.answer("❌ 3 🧊 kristall va 15 🔗 temir kerak!", show_alert=True)
            return
        update_user(callback.from_user.id, crystals=u["crystals"] - 3, iron=u["iron"] - 15, alloy=u["alloy"] + 1, res_gathered=u["res_gathered"] + 1)
        await callback.answer("🍙 Qotishma eritildi!", show_alert=True)
    else:
        gain = 5 + u["level"] + (b_map[rtype] * 3) + (u["academy_res"] * 3)
        update_user(callback.from_user.id, **{rtype: u[rtype] + gain}, res_gathered=u["res_gathered"] + 1)
        await callback.answer(f"✅ +{gain} resurs olindi!", show_alert=True)
    await callback.message.delete()


@world_router.message(F.text == "Sarguzashtlar🏕")
async def adventures_menu(message: Message):
    u = get_user(message.from_user.id)
    buttons = [
        [InlineKeyboardButton(text=f"{z['title']} ({z['will']} 🔋)", callback_data=f"adv:{key}")]
        for key, z in ADVENTURE_ZONES.items()
    ]
    buttons.append([InlineKeyboardButton(text="🎲 Tasodifiy Sirli Safar (2 🔋)", callback_data="adv:random_quest")])
    await message.answer(
        f"🏕 <b>HAR XIL SARGUZASHTLAR OLAMI</b>\n"
        f"🔋 Iroda: <b>{u['will']}/{u['max_will']}</b> | 💧 Jon: <b>{u['hp']}/{calc_combat_stats(u)['max_hp']}</b>\n\n"
        f"Yo'nalishni tanlang (har bir hududda noyob xazina, artefakt va 240 xil sarguzasht hodisalari bor):",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
    )


@world_router.callback_query(F.data.startswith("adv:"))
async def run_adventure(callback: CallbackQuery):
    mode = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    st = calc_combat_stats(u)

    if mode == "random_quest":
        mode = random.choice(list(ADVENTURE_ZONES.keys()))
        will_cost = 2
    else:
        will_cost = ADVENTURE_ZONES[mode]["will"]

    zone = ADVENTURE_ZONES[mode]
    if u["will"] < will_cost:
        await callback.answer(f"❌ Kamida {will_cost} 🔋 Iroda kerak!", show_alert=True)
        return

    crys_gain = random.randint(*zone["crys"])
    dia_gain = random.randint(*zone["dia"])
    ev = random.choice(EVENTS_150)

    # Tasodifiy xavf va jang sinovi
    hp_loss = 0
    danger_note = ""
    if random.randint(1, 100) <= 45:
        raw_dmg = max(1, zone["risk_hp"] - (st["def"] // 4))
        hp_loss = raw_dmg
        danger_note = f"\n⚠️ Yo'lda pistirmaga uchradingiz (<b>-{hp_loss} 💧 Jon</b>), lekin g'olib chiqdingiz!"

    # Artefakt topish ehtimoli
    arts = u["artifacts"]
    art_note = ""
    if random.randint(1, 100) <= zone["art_chance"] and len(arts) < 250:
        missing = [a for a in ARTIFACTS_250 if a not in arts]
        if missing:
            found_art = random.choice(missing)
            arts.append(found_art)
            art_note = f"\n🏺 Noyob artefakt topildi: <b>{found_art}</b>!"

    new_hp = max(1, u["hp"] - hp_loss)
    res_labels = {"diamonds": "💎 Olmos", "crystals": "🧊 Kristall", "granite": "🪨 Granit", "gold": "💰 Oltin"}

    updates = {
        "will": u["will"] - will_cost,
        "hp": new_hp,
        "crystals": u["crystals"] + crys_gain,
        "diamonds": u["diamonds"] + dia_gain,
        "artifacts": arts,
        "battles": u["battles"] + (1 if hp_loss > 0 else 0),
    }
    updates[ev["field"]] = updates.get(ev["field"], u[ev["field"]]) + ev["amount"]

    update_user(callback.from_user.id, **updates)
    game_log.info(f"ADVENTURE | user_id={u['user_id']} | zone={mode} | ev={ev['id']} | +{crys_gain}crys +{dia_gain}dia")

    await callback.message.edit_text(
        f"🧭 <b>{zone['title']}</b> safari yakunlandi!\n"
        f"🎁 Asosiy o'lja: <b>+{crys_gain} 🧊 Kristall</b>, <b>+{dia_gain} 💎 Olmos</b>"
        f"{danger_note}{art_note}\n\n"
        f"{ev['text']}\n✨ Qo'shimcha mukofot: <b>+{ev['amount']} {res_labels[ev['field']]}</b>"
    )


@world_router.message(F.text == "Hujum Qilish⚔")
async def arena_attack_menu(message: Message):
    u = get_user(message.from_user.id)
    with sqlite3.connect(DB_NAME) as conn:
        targets = conn.execute(
            "SELECT user_id, name, level FROM users WHERE user_id != ? AND name IS NOT NULL ORDER BY RANDOM() LIMIT 4",
            (u["user_id"],),
        ).fetchall()
    buttons = [[InlineKeyboardButton(text=f"⚔️ {t[1]} (Lvl {t[2]})", callback_data=f"arena_hit:{t[0]}")] for t in targets]
    buttons.append([InlineKeyboardButton(text="🤖 Qo'riqchi Botga hujum", callback_data="arena_hit:0")])
    await message.answer("⚔ <b>ARENA — HUJUM QILISH</b> (1 🔋):", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


@world_router.callback_query(F.data.startswith("arena_hit:"))
async def arena_fight(callback: CallbackQuery):
    target_id = int(callback.data.split(":")[1])
    u = get_user(callback.from_user.id)
    if u["will"] <= 0:
        await callback.answer("🪫 Iroda tugagan!", show_alert=True)
        return
    my_st = calc_combat_stats(u)
    my_score = my_st["str"] + my_st["def"] + random.randint(1, 8)
    opp_name = "Qo'riqchi Bot" if target_id == 0 else get_user(target_id)["name"]
    opp_score = (u["level"] * 7 + random.randint(2, 10)) if target_id == 0 else (calc_combat_stats(get_user(target_id))["str"] + 5)

    if my_score >= opp_score:
        update_user(
            callback.from_user.id,
            will=u["will"] - 1,
            diamonds=u["diamonds"] + 6,
            gold=u["gold"] + 30,
            level=u["level"] + 1,
            battles=u["battles"] + 1,
        )
        game_log.info(f"ARENA_WIN | user_id={u['user_id']} | vs={opp_name}")
        res = f"🏆 <b>{opp_name}</b> mag'lub etildi! +1 Daraja, +6 💎, +30 💰"
    else:
        update_user(callback.from_user.id, will=u["will"] - 1, hp=max(1, u["hp"] - 3))
        game_log.info(f"ARENA_LOSE | user_id={u['user_id']} | vs={opp_name}")
        res = f"💀 <b>{opp_name}</b> g'alaba qozondi (-3 💧 Jon)."
    await callback.message.edit_text(res)


@world_router.message(F.text == "Portal ochish✡️")
async def portal_menu(message: Message):
    u = get_user(message.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🌀 Portalni ochish (3 🧘🏻‍♂ + 5 🧊)", callback_data="open_portal")]]
    )
    await message.answer(f"✡️ <b>SEHRLI PORTAL</b> (Chakra: {u['chakra']} 🧘🏻‍♂ | Kristall: {u['crystals']} 🧊):", reply_markup=kb)


@world_router.callback_query(F.data == "open_portal")
async def trigger_portal(callback: CallbackQuery):
    u = get_user(callback.from_user.id)
    if u["chakra"] < 3 or u["crystals"] < 5:
        await callback.answer("❌ 3 🧘🏻‍♂ Chakra va 5 🧊 Kristall kerak!", show_alert=True)
        return
    roll = random.randint(1, 100)
    bag = u["bag"]
    arts = u["artifacts"]
    if roll <= 35:
        gid = random.choice(list(GEAR_CATALOG.keys()))
        if gid not in bag:
            bag.append(gid)
        update_user(callback.from_user.id, chakra=u["chakra"] - 3, crystals=u["crystals"] - 5, bag=bag)
        text = f"🌟 Portaldan <b>{GEAR_CATALOG[gid]['name']}</b> chiqdi!"
    elif roll <= 70:
        art = random.choice(ARTIFACTS_250)
        if art not in arts:
            arts.append(art)
        update_user(callback.from_user.id, chakra=u["chakra"] - 3, crystals=u["crystals"] - 5, artifacts=arts, diamonds=u["diamonds"] + 15)
        text = f"🏺 Portaldan <b>{art}</b> va <b>+15 Olmos 💎</b> chiqdi!"
    else:
        update_user(callback.from_user.id, chakra=u["chakra"] - 3, crystals=u["crystals"] - 5, alloy=u["alloy"] + 2, granite=u["granite"] + 15)
        text = "📦 Portaldan <b>+2 Qotishma 🍙</b> va <b>+15 Granit 🪨</b> tushdi!"
    game_log.info(f"PORTAL_OPEN | user_id={u['user_id']} | roll={roll}")
    await callback.message.edit_text(text)


# ================= 4) AKADEMIYA, REYTING, DO'KON, XAZINAXONA =================
@world_router.message(F.text == "Akademiya🕌")
async def academy_menu(message: Message):
    u = get_user(message.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"⚔️ Harbiy taktika (Lvl {u['academy_atk']}) — 20 🌾 + 20 🪵", callback_data="acad:atk")],
            [InlineKeyboardButton(text=f"🛡 Qal'a me'morchiligi (Lvl {u['academy_def']}) — 20 🗻 + 20 🔗", callback_data="acad:def")],
            [InlineKeyboardButton(text=f"🌾 Qishloq xo'jaligi (Lvl {u['academy_res']}) — 30 🌾 + 15 💎", callback_data="acad:res")],
        ]
    )
    await message.answer("🕌 <b>AKADEMIYA</b>:", reply_markup=kb)


@world_router.callback_query(F.data.startswith("acad:"))
async def research_academy(callback: CallbackQuery):
    branch = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    if branch == "atk" and u["wheat"] >= 20 and u["wood"] >= 20:
        update_user(callback.from_user.id, wheat=u["wheat"] - 20, wood=u["wood"] - 20, academy_atk=u["academy_atk"] + 2)
    elif branch == "def" and u["stone"] >= 20 and u["iron"] >= 20:
        update_user(callback.from_user.id, stone=u["stone"] - 20, iron=u["iron"] - 20, academy_def=u["academy_def"] + 2)
    elif branch == "res" and u["wheat"] >= 30 and u["diamonds"] >= 15:
        update_user(callback.from_user.id, wheat=u["wheat"] - 30, diamonds=u["diamonds"] - 15, academy_res=u["academy_res"] + 1)
    else:
        await callback.answer("❌ Resurslar yetarli emas!", show_alert=True)
        return
    await callback.answer("🎓 Tadqiqot yakunlandi!", show_alert=True)
    await callback.message.delete()


@world_router.message(F.text == "Reytinglar🎖")
async def ratings_menu(message: Message):
    with sqlite3.connect(DB_NAME) as conn:
        top = conn.execute(
            "SELECT name, level, strength, diamonds FROM users WHERE name IS NOT NULL ORDER BY level DESC, strength DESC LIMIT 10"
        ).fetchall()
    lines = ["🎖 <b>ENG KUCHLI 10 SARKARDA:</b>\n"]
    for i, r in enumerate(top, 1):
        lines.append(f"{i}. <b>{r[0]}</b> — Lvl {r[1]} | 🩸 {r[2]} | 💎 {r[3]}")
    await message.answer("\n".join(lines))


@world_router.message(F.text == "Do'kon🏦")
async def royal_shop_menu(message: Message):
    u = get_user(message.from_user.id)
    sample_items = random.sample(list(GEAR_CATALOG.items()), k=min(8, len(GEAR_CATALOG)))
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"{item['name']} — {item['price']} 💎", callback_data=f"shop_buy:{gid}")]
            for gid, item in sample_items
        ]
    )
    await message.answer(f"🏦 <b>Qirollik Do'koni (100 xil qurol-aslaha)</b>\nOlmos: {u['diamonds']} 💎:", reply_markup=kb)


@world_router.callback_query(F.data.startswith("shop_buy:"))
async def buy_from_royal_shop(callback: CallbackQuery):
    gid = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    item = GEAR_CATALOG[gid]
    if u["diamonds"] < item["price"] or gid in u["bag"]:
        await callback.answer("❌ Sotib olish imkonsiz!", show_alert=True)
        return
    bag = u["bag"]
    bag.append(gid)
    update_user(callback.from_user.id, diamonds=u["diamonds"] - item["price"], bag=bag)
    game_log.info(f"SHOP_BUY | user_id={u['user_id']} | item={gid}")
    await callback.answer(f"✅ {item['name']} sotib olindi!", show_alert=True)


@world_router.message(F.text == "Xazinaxona🏨")
async def treasury_menu(message: Message):
    u = get_user(message.from_user.id)
    await message.answer(
        f"🏨 <b>XAZINAXONA</b>\n💎 Olmos: {u['diamonds']} | 🧊 Kristall: {u['crystals']}\n"
        f"🪨 Granit: {u['granite']} | 💰 Oltin: {u['gold']} | 🍙 Qotishma: {u['alloy']}"
    )


# ================= 5) QIROLLIK SAROYI, YER OSTI, OSHXONA, LAB =================
@world_router.message(F.text == "Qirollik Saroyi🏰")
async def royal_palace_menu(message: Message):
    u = get_user(message.from_user.id)
    cur_idx = u["royal_rank"]
    cur_rank = ROYAL_RANKS[cur_idx]
    buttons = [[InlineKeyboardButton(text=f"💰 Soliq yig'ish (+{cur_rank['tax_dia']} 💎)", callback_data="royal:tax")]]
    if cur_idx + 1 < len(ROYAL_RANKS):
        nxt = ROYAL_RANKS[cur_idx + 1]
        buttons.append([InlineKeyboardButton(text=f"⬆️ {nxt['name']} ({nxt['req_granite']} 🪨)", callback_data="royal:promote")])
    await message.answer(f"🏰 <b>QIROLLIK SAROYI</b>\nMansab darajasi: <b>{cur_rank['name']}</b>", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


@world_router.callback_query(F.data.startswith("royal:"))
async def royal_actions(callback: CallbackQuery):
    act = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    cur_rank = ROYAL_RANKS[u["royal_rank"]]
    if act == "tax":
        now = int(time.time())
        if now - u["last_tax"] < 43200:
            await callback.answer("⏳ Soliqni har 12 soatda bir olish mumkin!", show_alert=True)
            return
        update_user(callback.from_user.id, diamonds=u["diamonds"] + cur_rank["tax_dia"], last_tax=now)
        await callback.answer(f"💎 +{cur_rank['tax_dia']} Olmos yig'ildi!", show_alert=True)
    elif act == "promote" and u["royal_rank"] + 1 < len(ROYAL_RANKS):
        nxt = ROYAL_RANKS[u["royal_rank"] + 1]
        if u["granite"] < nxt["req_granite"]:
            await callback.answer("❌ Granit yetarli emas!", show_alert=True)
            return
        update_user(callback.from_user.id, granite=u["granite"] - nxt["req_granite"], royal_rank=u["royal_rank"] + 1)
        await callback.answer(f"👑 Yangi mansab: {nxt['name']}", show_alert=True)
    await callback.message.delete()


@world_router.message(F.text == "Yer osti dunyosi🌖")
async def underworld_menu(message: Message):
    u = get_user(message.from_user.id)
    floor = u["dungeon_floor"]
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"⚔️ {floor}-qavat qo'riqchisiga hujum (1 🔋)", callback_data="dungeon:fight")],
            [InlineKeyboardButton(text="🔄 1-qavatga qaytish", callback_data="dungeon:reset")],
        ]
    )
    await message.answer(f"🌖 <b>YER OSTI DUNYOSI ({floor}-qavat)</b>\nDushman kuchi: {floor * 8}", reply_markup=kb)


@world_router.callback_query(F.data.startswith("dungeon:"))
async def underworld_action(callback: CallbackQuery):
    act = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    if act == "reset":
        update_user(callback.from_user.id, dungeon_floor=1)
        await callback.message.edit_text("🔄 1-qavatga qaytdingiz.")
        return
    if u["will"] <= 0:
        await callback.answer("🪫 Iroda tugagan!", show_alert=True)
        return
    floor = u["dungeon_floor"]
    st = calc_combat_stats(u)
    if st["str"] + st["def"] + random.randint(1, 6) >= floor * 8:
        update_user(
            callback.from_user.id,
            will=u["will"] - 1,
            dungeon_floor=floor + 1,
            crystals=u["crystals"] + floor * 4,
            diamonds=u["diamonds"] + floor * 3,
            battles=u["battles"] + 1,
        )
        msg = f"🏆 <b>{floor}-qavat tozalandi!</b> +{floor * 4} 🧊, +{floor * 3} 💎"
    else:
        update_user(callback.from_user.id, will=u["will"] - 1, hp=max(1, u["hp"] - 4))
        msg = f"💀 <b>{floor}-qavat</b> qo'riqchisi yengdi (-4 💧 Jon)."
    await callback.message.edit_text(msg)


@world_router.message(F.text == "Oshxona🏪")
async def kitchen_menu(message: Message):
    u = get_user(message.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🍞 Issiq Non (+10 💧 Jon) — 10 🌾 + 5 🪵", callback_data="cook:bread")],
            [InlineKeyboardButton(text="🍖 Qirollik Ziyofati (To'liq 💧 va 🔋) — 25 🌾 + 15 🪵", callback_data="cook:feast")],
        ]
    )
    await message.answer(f"🏪 <b>OSHXONA</b>\nBug'doy: <b>{u['wheat']} 🌾</b> | Yog'och: <b>{u['wood']} 🪵</b>", reply_markup=kb)


@world_router.callback_query(F.data.startswith("cook:"))
async def cook_food(callback: CallbackQuery):
    dish = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    st = calc_combat_stats(u)
    if dish == "bread":
        if u["wheat"] < 10 or u["wood"] < 5:
            await callback.answer("❌ 10 🌾 va 5 🪵 kerak!", show_alert=True)
            return
        new_hp = min(st["max_hp"], u["hp"] + 10)
        update_user(callback.from_user.id, wheat=u["wheat"] - 10, wood=u["wood"] - 5, hp=new_hp)
        await callback.answer(f"🍞 Issiq non yedingiz! Jon: {new_hp}/{st['max_hp']} 💧", show_alert=True)
    else:
        if u["wheat"] < 25 or u["wood"] < 15:
            await callback.answer("❌ 25 🌾 va 15 🪵 kerak!", show_alert=True)
            return
        update_user(callback.from_user.id, wheat=u["wheat"] - 25, wood=u["wood"] - 15, hp=st["max_hp"], will=u["max_will"])
        await callback.answer("🍖 Qirollik ziyofati! Jon 💧 va Iroda 🔋 to'liq tiklandi!", show_alert=True)
    await callback.message.delete()


@world_router.message(F.text == "Labaratoriya💉")
async def lab_menu(message: Message):
    u = get_user(message.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🧪 Kuch Eliksiri (+2 🩸) — 15 🧊 + 1 🍙", callback_data="lab:atk")],
            [InlineKeyboardButton(text="🛡 Temir Teri Eliksiri (+2 🛡) — 15 🧊 + 1 🍙", callback_data="lab:def")],
            [InlineKeyboardButton(text="🧘🏻‍♂ Chakra Damlamasi (To'liq 🧘🏻‍♂) — 8 🧊", callback_data="lab:chakra")],
        ]
    )
    await message.answer(f"💉 <b>LABARATORIYA</b>\nKristall: <b>{u['crystals']} 🧊</b> | Qotishma: <b>{u['alloy']} 🍙</b>", reply_markup=kb)


@world_router.callback_query(F.data.startswith("lab:"))
async def brew_potion(callback: CallbackQuery):
    kind = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    if kind == "chakra" and u["crystals"] >= 8:
        update_user(callback.from_user.id, crystals=u["crystals"] - 8, chakra=u["max_chakra"])
        await callback.answer("🧘🏻‍♂ Chakra to'ldi!", show_alert=True)
    elif kind == "atk" and u["crystals"] >= 15 and u["alloy"] >= 1:
        update_user(callback.from_user.id, crystals=u["crystals"] - 15, alloy=u["alloy"] - 1, potion_atk=u["potion_atk"] + 2)
        await callback.answer("🧪 Kuch +2!", show_alert=True)
    elif kind == "def" and u["crystals"] >= 15 and u["alloy"] >= 1:
        update_user(callback.from_user.id, crystals=u["crystals"] - 15, alloy=u["alloy"] - 1, potion_def=u["potion_def"] + 2)
        await callback.answer("🛡 Himoya +2!", show_alert=True)
    else:
        await callback.answer("❌ Resurs yetarli emas!", show_alert=True)
        return
    await callback.message.delete()


# ================= 6) IPAK YO'LI, GILDIYA, BINOLAR, AMIRLIKLAR, SAYOXAT =================
@world_router.message(F.text == "Buyuk Ipak Yo'li🐫")
async def silk_road_menu(message: Message):
    u = get_user(message.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🌾 30 Bug'doy ➔ 8 💎 Olmos", callback_data="silk:wheat")],
            [InlineKeyboardButton(text="🪵 30 Yog'och ➔ 8 💎 Olmos", callback_data="silk:wood")],
            [InlineKeyboardButton(text="🔗 30 Temir ➔ 12 💎 Olmos", callback_data="silk:iron")],
        ]
    )
    await message.answer(f"🐫 <b>BUYUK IPAK YO'LI</b>\n🌾 {u['wheat']} | 🪵 {u['wood']} | 🔗 {u['iron']}", reply_markup=kb)


@world_router.callback_query(F.data.startswith("silk:"))
async def silk_road_trade(callback: CallbackQuery):
    res = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    if u[res] < 30:
        await callback.answer("❌ Kamida 30 ta kerak!", show_alert=True)
        return
    dia = 12 if res == "iron" else 8
    update_user(callback.from_user.id, **{res: u[res] - 30}, diamonds=u["diamonds"] + dia, trades=u["trades"] + 1)
    game_log.info(f"SILK_TRADE | user_id={u['user_id']} | res={res} | +{dia}dia")
    await callback.answer(f"🐫 +{dia} 💎 Olmos olindi!", show_alert=True)
    await callback.message.delete()


@world_router.message(F.text == "Gildiya🕍")
async def guild_menu(message: Message):
    u = get_user(message.from_user.id)
    with sqlite3.connect(DB_NAME) as conn:
        if u["guild_id"]:
            g = conn.execute("SELECT name, crystals FROM guilds WHERE guild_id = ?", (u["guild_id"],)).fetchone()
            members = conn.execute("SELECT name, level FROM users WHERE guild_id = ?", (u["guild_id"],)).fetchall()
            m_list = "\n".join(f"• {m[0]} (Lvl {m[1]})" for m in members)
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text="🧊 10 Kristall ehson qilish", callback_data="guild:donate")],
                    [InlineKeyboardButton(text="🚪 Gildiyadan chiqish", callback_data="guild:leave")],
                ]
            )
            await message.answer(f"🕍 <b>Gildiya: {g[0]}</b>\n🧊 Xazina: <b>{g[1]}</b>\n👥 A'zolar:\n{m_list}", reply_markup=kb)
        else:
            guilds = conn.execute("SELECT guild_id, name, crystals FROM guilds LIMIT 8").fetchall()
            btns = [[InlineKeyboardButton(text=f"➕ {g[1]} ({g[2]} 🧊)", callback_data=f"guild_join:{g[0]}")] for g in guilds]
            btns.append([InlineKeyboardButton(text="✨ Yangi gildiya ochish (50 💎)", callback_data="guild:create")])
            await message.answer("🕍 <b>GILDIYALAR:</b>", reply_markup=InlineKeyboardMarkup(inline_keyboard=btns))


@world_router.callback_query(F.data == "guild:create")
async def guild_create_start(callback: CallbackQuery, state: FSMContext):
    u = get_user(callback.from_user.id)
    if u["diamonds"] < 50:
        await callback.answer("❌ 50 💎 Olmos kerak!", show_alert=True)
        return
    await state.set_state(GuildCreateState.guild_name)
    await callback.message.answer("✍️ Yangi gildiya nomini kiriting:")
    await callback.answer()


@world_router.message(GuildCreateState.guild_name)
async def guild_create_finish(message: Message, state: FSMContext):
    gname = message.text.strip()[:25]
    u = get_user(message.from_user.id)
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO guilds (name, leader_id) VALUES (?, ?)", (gname, u["user_id"]))
            gid = cur.lastrowid
            conn.commit()
        update_user(message.from_user.id, diamonds=u["diamonds"] - 50, guild_id=gid)
        game_log.info(f"GUILD_CREATE | user_id={u['user_id']} | name={gname}")
        await message.answer(f"🎉 <b>{gname}</b> gildiyasi tashkil etildi!", reply_markup=main_menu)
    except sqlite3.IntegrityError:
        await message.answer("⚠️ Bunday nomli gildiya mavjud, boshqa nom yozing:")
        return
    await state.clear()


@world_router.callback_query(F.data.startswith("guild_join:"))
async def guild_join(callback: CallbackQuery):
    update_user(callback.from_user.id, guild_id=int(callback.data.split(":")[1]))
    await callback.answer("✅ Gildiyaga qo'shildingiz!", show_alert=True)
    await callback.message.delete()


@world_router.callback_query(F.data == "guild:donate")
async def guild_donate(callback: CallbackQuery):
    u = get_user(callback.from_user.id)
    if u["crystals"] < 10 or not u["guild_id"]:
        await callback.answer("❌ 10 🧊 Kristall kerak!", show_alert=True)
        return
    update_user(callback.from_user.id, crystals=u["crystals"] - 10)
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("UPDATE guilds SET crystals = crystals + 10 WHERE guild_id = ?", (u["guild_id"],))
        conn.commit()
    await callback.answer("🧊 +10 Kristall ehson qilindi!", show_alert=True)
    await callback.message.delete()


@world_router.callback_query(F.data == "guild:leave")
async def guild_leave(callback: CallbackQuery):
    update_user(callback.from_user.id, guild_id=None)
    await callback.answer("🚪 Gildiyadan chiqdingiz.", show_alert=True)
    await callback.message.delete()


@world_router.message(F.text == "Binolar🏘")
async def buildings_menu(message: Message):
    u = get_user(message.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"🌾 Ferma (Lvl {u['b_farm']}) — {u['b_farm']*10} 🪨 + 15 🪵", callback_data="bld:b_farm")],
            [InlineKeyboardButton(text=f"🪵 O'rmon (Lvl {u['b_wood']}) — {u['b_wood']*10} 🪨 + 15 🪵", callback_data="bld:b_wood")],
            [InlineKeyboardButton(text=f"🗻 Tosh koni (Lvl {u['b_stone']}) — {u['b_stone']*10} 🪨 + 15 🪵", callback_data="bld:b_stone")],
            [InlineKeyboardButton(text=f"🔗 Temir koni (Lvl {u['b_iron']}) — {u['b_iron']*10} 🪨 + 15 🪵", callback_data="bld:b_iron")],
        ]
    )
    await message.answer(f"🏘 <b>BINOLAR</b> (Granit: {u['granite']} 🪨 | Yog'och: {u['wood']} 🪵):", reply_markup=kb)


@world_router.callback_query(F.data.startswith("bld:"))
async def upgrade_building(callback: CallbackQuery):
    b_col = callback.data.split(":")[1]
    u = get_user(callback.from_user.id)
    req_granite = u[b_col] * 10
    if u["granite"] < req_granite or u["wood"] < 15:
        await callback.answer(f"❌ {req_granite} 🪨 va 15 🪵 kerak!", show_alert=True)
        return
    update_user(callback.from_user.id, granite=u["granite"] - req_granite, wood=u["wood"] - 15, **{b_col: u[b_col] + 1})
    await callback.answer("🏗 Bino darajasi oshirildi!", show_alert=True)
    await callback.message.delete()


@world_router.message(F.text == "Amirliklar haqida🏛")
async def emirates_info(message: Message):
    with sqlite3.connect(DB_NAME) as conn:
        wars = dict(conn.execute("SELECT palace_id, attack_power + defense_power FROM palace_wars").fetchall())
        counts = dict(conn.execute("SELECT palace, COUNT(*) FROM users WHERE palace IS NOT NULL GROUP BY palace").fetchall())

    lines = ["🏛 <b>5 BUYUK SAROY HAQIDA MA'LUMOT:</b>\n"]
    for pid, pname in PALACES.items():
        lines.append(f"• <b>{pname}</b> — 👥 {counts.get(pid, 0)} sarkarda | ⚔️ Kuch: {wars.get(pid, 0)}")
    await message.answer("\n".join(lines))


@world_router.message(F.text == "Sayoxat⛩")
async def travel_menu(message: Message):
    u = get_user(message.from_user.id)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="⛩ Sayohatga chiqish (1 🔋)", callback_data="do_travel")]]
    )
    await message.answer(f"⛩ <b>SAYOXAT</b> (Iroda: {u['will']}/{u['max_will']} 🔋):", reply_markup=kb)


@world_router.callback_query(F.data == "do_travel")
async def execute_travel(callback: CallbackQuery):
    u = get_user(callback.from_user.id)
    if u["will"] <= 0:
        await callback.answer("🪫 Iroda tugagan!", show_alert=True)
        return
    ev = random.choice(EVENTS_150)
    labels = {"diamonds": "💎 Olmos", "crystals": "🧊 Kristall", "granite": "🪨 Granit", "gold": "💰 Oltin"}
    update_user(callback.from_user.id, will=u["will"] - 1, **{ev["field"]: u[ev["field"]] + ev["amount"]})
    game_log.info(f"TRAVEL | user_id={u['user_id']} | ev={ev['id']}")
    await callback.message.edit_text(
        f"{ev['text']}\n🎁 Topildi: <b>+{ev['amount']} {labels[ev['field']]}</b>"
    )
