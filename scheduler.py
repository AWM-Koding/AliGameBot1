import asyncio
import sqlite3
from datetime import datetime
from aiogram import Bot
from config import DB_NAME, PALACES, UZB_TZ, WAR_HOURS
from logger import game_log


async def resolve_palace_war(bot: Bot, hour: int):
    with sqlite3.connect(DB_NAME) as conn:
        rows = conn.execute(
            "SELECT palace_id, attack_power, defense_power FROM palace_wars"
        ).fetchall()

        if not rows:
            return

        scores = [(atk + dfn, atk, dfn, pid) for pid, atk, dfn in rows]
        scores.sort(reverse=True)
        winner_total, _, _, winner_pid = scores[0]
        is_front_battle = hour == 21

        conn.execute("UPDATE palace_wars SET attack_power = 0, defense_power = 0")

        if winner_total == 0:
            conn.commit()
            game_log.info(f"WAR_END | Hour={hour:02d}:00 | No participants")
            report = (
                f"🕰 <b>Soat {hour:02d}:00 — SAROYLAR JANGI YAKUNI</b>\n\n"
                "Bu raundda hech bir saroy jangga qo'shin kiritmadi. Keyingi jangga tayyorlaning!"
            )
        else:
            dia_reward = 35 if is_front_battle else 15
            granite_reward = 40 if is_front_battle else 20

            if is_front_battle:
                conn.execute(
                    "UPDATE users SET diamonds = diamonds + ?, granite = granite + ?, title = 'uranus' WHERE palace = ?",
                    (dia_reward, granite_reward, winner_pid),
                )
            else:
                conn.execute(
                    "UPDATE users SET diamonds = diamonds + ?, granite = granite + ? WHERE palace = ?",
                    (dia_reward, granite_reward, winner_pid),
                )
            conn.commit()
            game_log.info(f"WAR_END | Hour={hour:02d}:00 | Winner={winner_pid} | Score={winner_total}")

            ranking_lines = "\n".join(
                f"{idx}. {PALACES[pid]} — <b>{tot} ball</b> (🪓 {atk} | 🛡 {dfn})"
                for idx, (tot, atk, dfn, pid) in enumerate(scores, start=1)
            )
            front_note = (
                "\n👑 <b>SOAT 21:00 FRONT JANGI!</b> G'olib saroy a'zolariga <b>Uran Chempioni 🏅</b> unvoni ham berildi!"
                if is_front_battle
                else ""
            )
            report = (
                f"🎺 <b>SOAT {hour:02d}:00 — SAROYLAR JANGI NATIJASI!</b>\n\n"
                f"🏆 G'olib saroy: <b>{PALACES[winner_pid]}</b>\n"
                f"🎁 G'olib saroy a'zolari mukofoti: <b>+{dia_reward} 💎 Olmos</b>, <b>+{granite_reward} 🪨 Granit</b>"
                f"{front_note}\n\n"
                f"📊 <b>Umumiy jadval:</b>\n{ranking_lines}\n\n"
                "🔄 Yangi raund boshlandi! Saroylar Jangi🛕 bo'limida qo'shin kiriting."
            )

        users = conn.execute("SELECT user_id FROM users WHERE name IS NOT NULL").fetchall()

    for (uid,) in users:
        try:
            await bot.send_message(uid, report)
            await asyncio.sleep(0.05)
        except Exception as e:
            game_log.warning(f"WAR_NOTIFY_FAIL | user={uid} | err={e}")


def regen_hourly_energy():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            UPDATE users
            SET will = MIN(max_will, will + 1),
                chakra = MIN(max_chakra, chakra + 1)
            WHERE name IS NOT NULL
        """)
        conn.commit()
    game_log.info("ENERGY_REGEN | Hourly +1 Will and +1 Chakra restored for all users")


async def palace_war_scheduler(bot: Bot):
    last_triggered_slot = None
    last_regen_slot = None
    game_log.info("SCHEDULER_START | Palace War & Hourly Energy Scheduler active")
    while True:
        try:
            now_uz = datetime.now(UZB_TZ)
            current_slot = (now_uz.date(), now_uz.hour)

            if now_uz.minute == 0 and last_regen_slot != current_slot:
                last_regen_slot = current_slot
                regen_hourly_energy()

            if now_uz.hour in WAR_HOURS and now_uz.minute == 0 and last_triggered_slot != current_slot:
                last_triggered_slot = current_slot
                await resolve_palace_war(bot, now_uz.hour)
        except Exception as e:
            game_log.error(f"SCHEDULER_ERROR | {e}")

        await asyncio.sleep(20)
