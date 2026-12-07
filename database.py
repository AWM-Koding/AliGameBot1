import json
import sqlite3
from config import DB_NAME, PALACES
from content_1000 import GEAR_CATALOG


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT DEFAULT NULL,
                palace TEXT DEFAULT NULL,
                gender TEXT DEFAULT NULL,
                avatar TEXT DEFAULT 'golden_sword',
                title TEXT DEFAULT 'none',
                level INTEGER DEFAULT 1,
                strength INTEGER DEFAULT 5,
                hp INTEGER DEFAULT 10,
                max_hp INTEGER DEFAULT 10,
                chakra INTEGER DEFAULT 9,
                max_chakra INTEGER DEFAULT 9,
                will INTEGER DEFAULT 6,
                max_will INTEGER DEFAULT 6,
                diamonds INTEGER DEFAULT 35,
                crystals INTEGER DEFAULT 15,
                granite INTEGER DEFAULT 15,
                gold INTEGER DEFAULT 100,
                wheat INTEGER DEFAULT 20,
                wood INTEGER DEFAULT 20,
                stone INTEGER DEFAULT 20,
                iron INTEGER DEFAULT 20,
                alloy INTEGER DEFAULT 0,
                desert_stage INTEGER DEFAULT 1,
                dungeon_floor INTEGER DEFAULT 1,
                royal_rank INTEGER DEFAULT 0,
                academy_atk INTEGER DEFAULT 0,
                academy_def INTEGER DEFAULT 0,
                academy_res INTEGER DEFAULT 0,
                potion_atk INTEGER DEFAULT 0,
                potion_def INTEGER DEFAULT 0,
                b_farm INTEGER DEFAULT 1,
                b_wood INTEGER DEFAULT 1,
                b_stone INTEGER DEFAULT 1,
                b_iron INTEGER DEFAULT 1,
                guild_id INTEGER DEFAULT NULL,
                prison_until INTEGER DEFAULT 0,
                last_bonus INTEGER DEFAULT 0,
                last_tax INTEGER DEFAULT 0,
                battles INTEGER DEFAULT 0,
                desert_steps INTEGER DEFAULT 0,
                res_gathered INTEGER DEFAULT 0,
                war_actions INTEGER DEFAULT 0,
                trades INTEGER DEFAULT 0,
                claimed_quests TEXT DEFAULT '[]',
                artifacts TEXT DEFAULT '[]',
                skills TEXT DEFAULT '{"strike":0,"endurance":0,"agility":0,"sense":0,"find":0,"tough":0,"heal":0,"mastery":0}',
                types TEXT DEFAULT '{"attack":0,"defense":0,"spell":1,"search":1,"bloodlust":1,"patience":1}',
                equipped TEXT DEFAULT '{"weapon":"wood_sword","shield":null,"helmet":null,"armor":"leather_armor","boots":null,"ring":null,"amulet":null}',
                bag TEXT DEFAULT '["wood_sword","leather_armor"]'
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS palace_wars (
                palace_id TEXT PRIMARY KEY,
                attack_power INTEGER DEFAULT 0,
                defense_power INTEGER DEFAULT 0
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS guilds (
                guild_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                leader_id INTEGER,
                crystals INTEGER DEFAULT 0
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS promocodes (
                code TEXT PRIMARY KEY,
                diamonds INTEGER DEFAULT 20,
                uses_left INTEGER DEFAULT 10,
                used_by TEXT DEFAULT '[]'
            )
        """)
        for pid in PALACES:
            conn.execute("INSERT OR IGNORE INTO palace_wars (palace_id) VALUES (?)", (pid,))


def get_user(user_id: int) -> dict:
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        if not row:
            conn.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
            conn.commit()
            return get_user(user_id)
        u = dict(row)
        for col in ("skills", "types", "equipped", "bag", "claimed_quests", "artifacts"):
            u[col] = json.loads(u[col])
        return u


def update_user(user_id: int, **kwargs):
    for col in ("skills", "types", "equipped", "bag", "claimed_quests", "artifacts"):
        if col in kwargs and not isinstance(kwargs[col], str):
            kwargs[col] = json.dumps(kwargs[col])
    with sqlite3.connect(DB_NAME) as conn:
        cols = ", ".join(f"{k} = ?" for k in kwargs)
        vals = list(kwargs.values()) + [user_id]
        conn.execute(f"UPDATE users SET {cols} WHERE user_id = ?", vals)
        conn.commit()


def calc_combat_stats(u: dict) -> dict:
    sk = u["skills"]
    tp = u["types"]
    eq = u["equipped"]

    bonus_atk = sum(GEAR_CATALOG[g]["atk"] for g in eq.values() if g in GEAR_CATALOG)
    bonus_hp = sum(GEAR_CATALOG[g]["hp"] for g in eq.values() if g in GEAR_CATALOG)
    bonus_def = sum(GEAR_CATALOG[g]["def"] for g in eq.values() if g in GEAR_CATALOG)
    art_bonus = len(u.get("artifacts", [])) // 5

    total_str = u["strength"] + sk["strike"] + tp["attack"] + u["academy_atk"] + u["potion_atk"] + bonus_atk + art_bonus
    total_max_hp = u["max_hp"] + sk["endurance"] + bonus_hp + art_bonus
    total_def = bonus_def + tp["defense"] + sk["tough"] + u["academy_def"] + u["potion_def"] + (art_bonus // 2)
    return {
        "str": total_str,
        "max_hp": total_max_hp,
        "def": total_def,
        "dodge": sk["agility"] * 2,
        "crit": sk["sense"] * 2,
        "mastery": sk["mastery"],
        "heal": sk["heal"] * 2,
        "find": sk["find"] * 3,
    }
